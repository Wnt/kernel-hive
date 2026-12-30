/* HiveWrite, a word processor: the window, the pages, the menus, files and printing. */
#import <AppKit/AppKit.h>
#import "kit.h"
#import "art.h"
#import "panel.h"
#import "find.h"
#include <ctype.h>
#include <math.h>
#include <string.h>

#define MARGIN 72  /* around the text on a page: 72 points are an inch */
#define GAP 14     /* between two pages on the screen */
#define FACE @"Times-Roman"
#define POINTS 14

/* The Style menu: name, typeface, size, colour, and the space below. */
typedef struct {
    NSString *name, *font;
    float size;
    int colour;
    float below;
} Look;
static const Look looks[] = {
    {@"Body text", FACE, POINTS, 0x000000, 6},
    {@"Title", @"Helvetica-Bold", 30, 0x1f3a78, 12},
    {@"Heading 1", @"Helvetica-Bold", 20, 0x1f3a78, 6},
    {@"Heading 2", @"Helvetica-Bold", 16, 0x3c6e9e, 4},
    {@"Quotation", @"Times-Italic", 13, 0x505868, 8},
    {@"Typewriter", @"Courier", 12, 0x000000, 0}};
#define LOOKS ((int)(sizeof looks / sizeof *looks))

@interface App : NSObject
{
@public
    NSWindow *window;
    NSView *desk;
    NSTextStorage *storage;
    NSLayoutManager *layout;
    NSPrintInfo *paper;
    NSPopUpButton *stylePop, *facePop, *sizePop;
    NSButton *bold, *italic, *under, *sides[4];
    NSTextField *place;
    NSString *path;
    ArtPanel *artPanel;
    FindPanel *findPanel;
    BOOL edited, closing;
}
- (void)print:(id)sender;
- (void)save:(id)sender;
- (NSDictionary *)lookHere;
- (NSFontTraitMask)fontTraits;
- (void)showLook;
- (void)countWords;
- (void)arrange;
- (void)paginate;
- (void)textChanged;
- (void)selectionChanged;
- (void)text:(NSTextView *)v willReplace:(NSRange)r with:(NSString *)s;
- (void)editArtAt:(int)i;
- (void)bullets:(id)sender;
@end

static App *app;

/* ---- the pages ---- */

@interface Desk : NSView
- (int)pages;
- (NSRect)page:(int)i; /* where it is */
@end

@implementation Desk

- (BOOL)isFlipped
{
    return YES;
}

- (int)pages
{
    return [[app->layout textContainers] count];
}

- (NSRect)page:(int)i
{
    NSSize p = [app->paper paperSize];
    return NSMakeRect(floor(([self bounds].size.width - p.width) / 2), GAP + i * (p.height + GAP), p.width, p.height);
}

- (void)drawRect:(NSRect)r
{
    int i, n = [self pages];
    if (![[NSGraphicsContext currentContext] isDrawingToScreen])
        return;
    fill(DESK, r.origin.x, r.origin.y, r.size.width, r.size.height);
    for (i = 0; i < n; i++) {
        NSRect p = [self page:i];
        if (!NSIntersectsRect(NSInsetRect(p, -4, -4), r))
            continue;
        fill(0x60646f, p.origin.x + 3, p.origin.y + 3, p.size.width, p.size.height);
        fill(0xffffff, p.origin.x, p.origin.y, p.size.width, p.size.height);
        [rgb(EDGE) set];
        NSFrameRect(NSInsetRect(p, -1, -1));
    }
}

- (void)mouseDown:(NSEvent *)e /* beside the text: at the end of it */
{
    NSTextView *v = [[[app->layout textContainers] lastObject] textView];
    [[self window] makeFirstResponder:v];
    [v setSelectedRange:NSMakeRange([app->storage length], 0)];
}

- (void)resizeWithOldSuperviewSize:(NSSize)old
{
    [app arrange];
}

- (BOOL)knowsPageRange:(NSRangePointer)r
{
    *r = NSMakeRange(1, [self pages]);
    return YES;
}

- (NSRect)rectForPage:(int)n
{
    return [self page:n - 1];
}

@end

/* ---- lists ---- */

/* A paragraph of a list begins with a bullet and a tab, as in any RTF file. */
static NSString *bullet(void)
{
    unichar c[2] = {0x2022, '\t'};
    return [NSString stringWithCharacters:c length:2];
}

static BOOL bulletAt(NSString *s, int i)
{
    return i + 2 <= (int)[s length] && [[s substringWithRange:NSMakeRange(i, 2)] isEqual:bullet()];
}

static void listIndent(NSMutableParagraphStyle *p, BOOL on)
{
    [p setFirstLineHeadIndent:on ? 18 : 0];
    [p setHeadIndent:on ? 36 : 0];
    [p setTabStops:on ? [NSArray arrayWithObject:[[[NSTextTab alloc] initWithType:NSLeftTabStopType location:36] autorelease]]
                      : [[NSParagraphStyle defaultParagraphStyle] tabStops]];
}

/* ---- the text of one page ---- */

/* It tells of changes itself. A text view that goes away takes its delegate off every notification, also those of the
   window and of the other pages; so the App is not the delegate, a Clerk is. */
@interface PageText : NSTextView
@end

@implementation PageText

- (void)didChangeText
{
    [super didChangeText];
    [app textChanged];
}

- (void)setSelectedRange:(NSRange)r affinity:(NSSelectionAffinity)a stillSelecting:(BOOL)on
{
    [super setSelectedRange:r affinity:a stillSelecting:on];
    if (!on)
        [app selectionChanged];
}

- (void)insertNewline:(id)sender /* in a list: the next bullet, or the end of the list when there is nothing after this one */
{
    NSString *s = [self string];
    NSRange now = [self selectedRange], line = [s lineRangeForRange:NSMakeRange(now.location, 0)];
    if (!bulletAt(s, line.location) || now.location < line.location + 2)
        [super insertNewline:sender];
    else if (now.length || now.location > line.location + 2)
        [self insertText:[@"\n" stringByAppendingString:bullet()]];
    else
        [app bullets:self];
}

- (void)deleteBackward:(id)sender /* right after a bullet: the bullet goes */
{
    NSString *s = [self string];
    NSRange now = [self selectedRange], line = [s lineRangeForRange:NSMakeRange(now.location, 0)];
    if (!now.length && now.location == line.location + 2 && bulletAt(s, line.location))
        [app bullets:self];
    else
        [super deleteBackward:sender];
}

@end

@interface Clerk : NSObject
@end

@implementation Clerk

- (BOOL)textView:(NSTextView *)v shouldChangeTextInRange:(NSRange)r replacementString:(NSString *)s
{
    [app text:v willReplace:r with:s];
    return YES;
}

- (void)textView:(NSTextView *)v doubleClickedOnCell:(id)cell inRect:(NSRect)r atIndex:(unsigned)i
{
    [app editArtAt:i];
}

- (void)textView:(NSTextView *)v clickedOnCell:(id)cell inRect:(NSRect)r atIndex:(unsigned)i
{
    [v setSelectedRange:NSMakeRange(i, 1)];
}

@end

/* ---- new pages in files ---- */

/* AppKit writes a new page as a new line, and does not read RTF's own \page. So a word stands for it on the way. */
#define BREAK "HiveWriteNewPage"

static NSData *swapped(NSData *d, const char *from, const char *to)
{
    NSMutableData *out = [NSMutableData data];
    const char *s = [d bytes];
    int n = [d length], k = strlen(from), i, last = 0;
    for (i = 0; i + k <= n; i++)
        if (s[i] == *from && !strncmp(s + i, from, k)) {
            if (*from == '\\' && ((i + k < n && isalpha((unsigned char)s[i + k])) || (i && s[i - 1] == '\\')))
                continue; /* another word, such as \pagebb, or a backslash in the text */
            [out appendBytes:s + last length:i - last];
            [out appendBytes:to length:strlen(to)];
            i += k - (*from == '\\' && i + k < n && s[i + k] == ' ' ? 0 : 1); /* the space that ends the word */
            last = i + 1;
        }
    [out appendBytes:s + last length:n - last];
    return out;
}

static NSAttributedString *swappedText(NSAttributedString *t, NSString *from, NSString *to)
{
    NSMutableAttributedString *m = [[t mutableCopy] autorelease];
    NSRange r;
    while ((r = [[m string] rangeOfString:from]).length)
        [m replaceCharactersInRange:r withString:to];
    return m;
}

static void swapIn(NSFileWrapper *w, const char *from, const char *to) /* a document with pictures is a folder */
{
    NSFileWrapper *t = [w isDirectory] ? [[w fileWrappers] objectForKey:@"TXT.rtf"] : nil;
    NSData *d = [t regularFileContents];
    if (!d)
        return;
    d = swapped(d, from, to);
    [w removeFileWrapper:t];
    [w addRegularFileWithContents:d preferredFilename:@"TXT.rtf"];
}

static NSString *formFeed(void)
{
    return [NSString stringWithFormat:@"%c", NSFormFeedCharacter];
}

/* ---- the program ---- */

@implementation App

- (NSTextView *)view /* where the insertion point is */
{
    id v = [window firstResponder];
    if (![v isKindOfClass:[NSTextView class]] || [v layoutManager] != layout)
        v = [[[layout textContainers] objectAtIndex:0] textView];
    return v;
}

- (NSSize)textSize
{
    NSSize s = [paper paperSize];
    return NSMakeSize(s.width - 2 * MARGIN, s.height - 2 * MARGIN);
}

- (void)makeRoomFor:(int)pages
{
    NSSize p = [paper paperSize], seen, room = NSMakeSize(p.width + 40, pages * (p.height + GAP) + GAP);
    if (![desk enclosingScrollView])
        return;
    seen = [[desk enclosingScrollView] contentSize];
    if (room.width < seen.width)
        room.width = seen.width;
    if (room.height < seen.height)
        room.height = seen.height;
    if (!NSEqualSizes(room, [desk frame].size))
        [desk setFrameSize:room];
}

- (void)arrange /* every page and its text where it belongs */
{
    NSArray *all = [layout textContainers];
    int i, n = [all count];
    [self makeRoomFor:n];
    for (i = 0; i < n; i++) {
        NSRect r = NSInsetRect([(Desk *)desk page:i], MARGIN, MARGIN);
        NSTextView *v = [[all objectAtIndex:i] textView];
        if (!NSEqualRects(r, [v frame]))
            [v setFrame:r];
    }
    [desk setNeedsDisplay:YES];
}

- (void)addPage
{
    NSSize s = [self textSize];
    NSTextContainer *c = [[[NSTextContainer alloc] initWithContainerSize:s] autorelease];
    NSTextView *v;
    int n = [[layout textContainers] count];
    [self makeRoomFor:n + 1];
    v = [[[PageText alloc] initWithFrame:NSInsetRect([(Desk *)desk page:n], MARGIN, MARGIN) textContainer:c] autorelease];
    [c setLineFragmentPadding:0];
    [c setWidthTracksTextView:NO];
    [c setHeightTracksTextView:NO];
    [v setTextContainerInset:NSMakeSize(0, 0)];
    [v setHorizontallyResizable:NO];
    [v setVerticallyResizable:NO];
    [desk addSubview:v];
    /* Rhapsody DR2 fails here ("index beyond array bounds") when a part of the text has no page yet. So none of it has. */
    [layout invalidateLayoutForCharacterRange:NSMakeRange(0, [storage length]) isSoft:NO actualCharacterRange:NULL];
    [layout addTextContainer:c];
    if (!n) {
        [v setRichText:YES];
        [v setImportsGraphics:YES];
        [v setAllowsUndo:YES];
        [v setUsesFontPanel:YES];
        [v setUsesRuler:YES];
        [v setSelectable:YES];
        [v setEditable:YES];
        [v setDelegate:[[Clerk alloc] init]];
    }
}

/* As many pages as the text needs. AppKit can also ask for more of them in the middle of its own layout, but see addPage:
   the pages are counted here, after each change. */
- (void)paginate
{
    int n = [[layout textContainers] count], before = n;
    if (closing)
        return;
    for (;;) {
        NSArray *all = [layout textContainers];
        NSTextContainer *last = [all lastObject];
        NSRange r = [layout glyphRangeForTextContainer:last];
        NSString *s = [storage string];
        int length = [s length];
        unichar c = length ? [s characterAtIndex:length - 1] : 0;
        BOOL newLine = c == '\n' || c == NSFormFeedCharacter; /* the insertion point is on a line after the text */
        n = [all count];
        if (r.length && (NSMaxRange(r) < [layout numberOfGlyphs] || (newLine && ![layout extraLineFragmentTextContainer])))
            [self addPage];
        else if (n > 1 && !r.length && !(newLine && [layout extraLineFragmentTextContainer] == last)) {
            NSTextView *v = [last textView];
            if ([window firstResponder] == v)
                [window makeFirstResponder:[[all objectAtIndex:n - 2] textView]];
            [v removeFromSuperview];
            [layout removeTextContainerAtIndex:n - 1];
            r = [layout glyphRangeForTextContainer:[[layout textContainers] lastObject]];
            if (NSMaxRange(r) < [layout numberOfGlyphs]) /* something does not fit on any page */
                break;
        } else
            break;
    }
    [self arrange];
    if (n > before) {
        NSTextView *v = [self view];
        NSRange r = [v selectedRange];
        [v setSelectedRange:r];
        [v scrollRangeToVisible:r];
    }
}

/* ---- the document ---- */

- (NSDictionary *)plain
{
    NSMutableParagraphStyle *p = [[[NSParagraphStyle defaultParagraphStyle] mutableCopy] autorelease];
    [p setParagraphSpacing:looks[0].below];
    return [NSDictionary dictionaryWithObjectsAndKeys:[NSFont fontWithName:FACE size:POINTS], NSFontAttributeName, p,
                                                      NSParagraphStyleAttributeName, nil];
}

- (void)setEdited:(BOOL)on
{
    edited = on;
    [window setDocumentEdited:on];
}

- (void)setDocument:(NSAttributedString *)s from:(NSString *)file
{
    NSTextView *v = [[[layout textContainers] objectAtIndex:0] textView];
    [window makeFirstResponder:v];
    [v setSelectedRange:NSMakeRange(0, 0)];
    [storage beginEditing];
    if (s)
        [storage setAttributedString:s];
    else
        [storage deleteCharactersInRange:NSMakeRange(0, [storage length])];
    [storage endEditing];
    [self paginate];
    if (![storage length])
        [v setTypingAttributes:[self plain]];
    [[v undoManager] removeAllActions];
    [path autorelease];
    path = [file copy];
    [window setTitle:[NSString stringWithFormat:@"%@ - HiveWrite", path ? [path lastPathComponent] : @"Untitled"]];
    [self setEdited:NO];
    [v scrollRangeToVisible:NSMakeRange(0, 0)];
    [self showLook];
    [self countWords];
}

- (void)textStorageWillProcessEditing:(NSNotification *)n /* pictures from a file or the pasteboard get their place */
{
    NSRange r = [storage editedRange], at;
    int i = r.location;
    while (i < (int)NSMaxRange(r)) {
        id a = [storage attribute:NSAttachmentAttributeName atIndex:i effectiveRange:&at];
        if (a)
            [Piece pieceFor:a];
        i = NSMaxRange(at);
    }
}

- (void)text:(NSTextView *)v willReplace:(NSRange)r with:(NSString *)s
{
    int i = [stylePop indexOfSelectedItem];
    if ([s isEqual:@"\n"] && i >= 1 && i <= 3 && NSMaxRange(r) == [storage length]) /* after a heading comes text */
        [self performSelector:@selector(typePlain) withObject:nil afterDelay:0];
}

- (void)typePlain
{
    [[self view] setTypingAttributes:[self plain]];
    [self showLook];
}

- (void)textChanged
{
    [self setEdited:YES];
    [self paginate];
    [self countWords];
}

- (void)selectionChanged
{
    if (!closing && [[layout textContainers] count])
        [self showLook];
}

- (void)countWords
{
    NSString *s = [storage string];
    int i, n = [s length], words = 0, pages = [[layout textContainers] count];
    BOOL in = NO;
    unichar c[512];
    for (i = 0; i < n; i++) {
        BOOL letter;
        if (i % 512 == 0)
            [s getCharacters:c range:NSMakeRange(i, n - i < 512 ? n - i : 512)];
        letter = c[i % 512] > ' ' && c[i % 512] != 0xa0 && c[i % 512] != 0x2022 && c[i % 512] != NSAttachmentCharacter;
        words += letter && !in;
        in = letter;
    }
    [place setStringValue:[NSString stringWithFormat:@"%d page%@     %d word%@", pages, pages == 1 ? @"" : @"s", words,
                                                     words == 1 ? @"" : @"s"]];
}

- (BOOL)mayDiscard
{
    if (!edited)
        return YES;
    switch (NSRunAlertPanel(@"HiveWrite", @"Save the changes to this document first?", @"Save", @"Don't Save", @"Cancel")) {
    case NSAlertDefaultReturn:
        [self save:self];
        return !edited;
    case NSAlertAlternateReturn: return YES;
    default: return NO;
    }
}

- (void)newDocument:(id)sender
{
    if ([self mayDiscard])
        [self setDocument:nil from:nil];
}

- (void)openFile:(NSString *)file
{
    NSString *kind = [[file pathExtension] lowercaseString];
    NSAttributedString *s = nil;
    if ([kind isEqual:@"rtfd"]) {
        NSFileWrapper *w = [[[NSFileWrapper alloc] initWithPath:file] autorelease];
        swapIn(w, "\\page", BREAK);
        if (w)
            s = [[NSAttributedString alloc] initWithRTFDFileWrapper:w documentAttributes:NULL];
    } else if ([kind isEqual:@"rtf"]) {
        NSData *d = [NSData dataWithContentsOfFile:file];
        if (d)
            s = [[NSAttributedString alloc] initWithRTF:swapped(d, "\\page", BREAK) documentAttributes:NULL];
    } else {
        NSString *t = [NSString stringWithContentsOfFile:file];
        if (t)
            s = [[NSAttributedString alloc] initWithString:t attributes:[self plain]];
    }
    if (s)
        [self setDocument:swappedText([s autorelease], @"HiveWriteNewPage", formFeed()) from:file];
    else
        NSRunAlertPanel(@"HiveWrite", @"%@ is not a document that HiveWrite can open.", @"OK", nil, nil,
                        [file lastPathComponent]);
}

- (void)open:(id)sender
{
    NSOpenPanel *p = [NSOpenPanel openPanel];
    if ([self mayDiscard] &&
        [p runModalForDirectory:NSHomeDirectory() file:nil types:[NSArray arrayWithObjects:@"rtfd", @"rtf", @"txt", nil]])
        [self openFile:[p filename]];
}

- (BOOL)hasPictures
{
    int i = 0, n = [storage length];
    NSRange at;
    for (; i < n; i = NSMaxRange(at))
        if ([storage attribute:NSAttachmentAttributeName atIndex:i effectiveRange:&at])
            return YES;
    return NO;
}

- (void)write:(NSString *)file
{
    NSAttributedString *t = swappedText(storage, formFeed(), @"HiveWriteNewPage");
    NSRange all = NSMakeRange(0, [t length]);
    BOOL ok;
    if ([[[file pathExtension] lowercaseString] isEqual:@"rtf"])
        ok = [swapped([t RTFFromRange:all documentAttributes:nil], BREAK, "\\page ") writeToFile:file atomically:YES];
    else {
        NSFileWrapper *w = [t RTFDFileWrapperFromRange:all documentAttributes:nil];
        swapIn(w, BREAK, "\\page ");
        ok = [w writeToFile:file atomically:YES updateFilenames:NO];
    }
    if (!ok) {
        NSRunAlertPanel(@"HiveWrite", @"The document could not be saved there.", @"OK", nil, nil);
        return;
    }
    [path autorelease];
    path = [file copy];
    [window setTitle:[NSString stringWithFormat:@"%@ - HiveWrite", [path lastPathComponent]]];
    [self setEdited:NO];
}

- (void)saveAs:(id)sender
{
    NSSavePanel *p = [NSSavePanel savePanel];
    [p setTitle:@"Save Document"];
    [p setRequiredFileType:@"rtfd"];
    if ([p runModalForDirectory:NSHomeDirectory()
                           file:path ? [[path lastPathComponent] stringByDeletingPathExtension] : @"My Document"])
        [self write:[p filename]];
}

- (void)save:(id)sender
{
    NSString *kind = [[path pathExtension] lowercaseString];
    if ([kind isEqual:@"rtfd"] || ([kind isEqual:@"rtf"] && ![self hasPictures]))
        [self write:path];
    else
        [self saveAs:sender];
}

/* ---- printing ---- */

- (void)pageSetup:(id)sender
{
    NSArray *all;
    int i;
    if ([[NSPageLayout pageLayout] runModalWithPrintInfo:paper] != NSOKButton)
        return;
    all = [layout textContainers];
    for (i = [all count] - 1; i >= 0; i--)
        [[all objectAtIndex:i] setContainerSize:[self textSize]];
    [self paginate];
    [self countWords];
}

- (void)print:(id)sender
{
    NSPrintInfo *i = [[paper copy] autorelease];
    /* The page on the screen has its margins already. */
    [i setLeftMargin:0];
    [i setRightMargin:0];
    [i setTopMargin:0];
    [i setBottomMargin:0];
    [i setHorizontallyCentered:NO];
    [i setVerticallyCentered:NO];
    [self paginate];
    [[NSPrintOperation printOperationWithView:desk printInfo:i] runOperation];
    [window makeKeyAndOrderFront:self];
}

/* ---- the look of the text ---- */

/* Calls the change for every run of the selection, or for what is typed next. */
- (void)change:(NSString *)key with:(id (*)(id old, void *how))f how:(void *)how
{
    NSTextView *v = [self view];
    NSRange r = [v selectedRange], at;
    if (!r.length) {
        NSMutableDictionary *d = [[[v typingAttributes] mutableCopy] autorelease];
        id now = f([d objectForKey:key], how);
        if (now)
            [d setObject:now forKey:key];
        [v setTypingAttributes:d];
    } else if ([v shouldChangeTextInRange:r replacementString:nil]) {
        int i = r.location, end = NSMaxRange(r);
        [storage beginEditing];
        while (i < end) {
            id now = f([storage attribute:key atIndex:i effectiveRange:&at], how);
            int next = (int)NSMaxRange(at) < end ? (int)NSMaxRange(at) : end;
            if (now)
                [storage addAttribute:key value:now range:NSMakeRange(i, next - i)];
            i = next;
        }
        [storage endEditing];
        [v didChangeText];
    }
    [window makeFirstResponder:v];
    [self showLook];
}

static NSFont *orPlain(id f)
{
    return f ? f : [NSFont fontWithName:FACE size:POINTS];
}

static id toFamily(id f, void *family)
{
    return [[NSFontManager sharedFontManager] convertFont:orPlain(f) toFamily:(NSString *)family];
}

static id toSize(id f, void *size)
{
    return [[NSFontManager sharedFontManager] convertFont:orPlain(f) toSize:*(float *)size];
}

static id toTrait(id f, void *trait)
{
    int t = *(int *)trait;
    NSFontManager *m = [NSFontManager sharedFontManager];
    return t > 0 ? [m convertFont:orPlain(f) toHaveTrait:t] : [m convertFont:orPlain(f) toNotHaveTrait:-t];
}

static id toUnderline(id old, void *on)
{
    return [NSNumber numberWithInt:*(int *)on];
}

- (void)chooseFace:(id)sender
{
    [self change:NSFontAttributeName with:toFamily how:[facePop titleOfSelectedItem]];
}

- (void)chooseSize:(id)sender
{
    float s = [[sizePop titleOfSelectedItem] floatValue];
    [self change:NSFontAttributeName with:toSize how:&s];
}

- (void)makeBold:(id)sender
{
    int t = [self fontTraits] & NSBoldFontMask ? -(int)NSBoldFontMask : (int)NSBoldFontMask;
    [self change:NSFontAttributeName with:toTrait how:&t];
}

- (void)makeItalic:(id)sender
{
    int t = [self fontTraits] & NSItalicFontMask ? -(int)NSItalicFontMask : (int)NSItalicFontMask;
    [self change:NSFontAttributeName with:toTrait how:&t];
}

- (void)makeUnder:(id)sender
{
    int on = ![[[self lookHere] objectForKey:NSUnderlineStyleAttributeName] intValue];
    [self change:NSUnderlineStyleAttributeName with:toUnderline how:&on];
}

- (void)align:(id)sender
{
    NSTextView *v = [self view];
    switch ([sender tag]) {
    case 0: [v alignLeft:self]; break;
    case 1: [v alignCenter:self]; break;
    case 2: [v alignRight:self]; break;
    default: [v alignJustified:self];
    }
    [window makeFirstResponder:v];
    [self showLook];
}

- (void)chooseStyle:(id)sender /* whole paragraphs */
{
    const Look *l = looks + [stylePop indexOfSelectedItem];
    NSTextView *v = [self view];
    NSRange r = [[storage string] lineRangeForRange:[v selectedRange]];
    NSFont *f = [NSFont fontWithName:l->font size:l->size];
    NSMutableParagraphStyle *p = [[[NSParagraphStyle defaultParagraphStyle] mutableCopy] autorelease];
    NSMutableDictionary *d = [[[v typingAttributes] mutableCopy] autorelease];
    if (!f)
        f = [NSFont fontWithName:FACE size:l->size];
    if ([d objectForKey:NSParagraphStyleAttributeName])
        [p setAlignment:[[d objectForKey:NSParagraphStyleAttributeName] alignment]];
    [p setParagraphSpacing:l->below];
    if (l == looks + 4) {
        [p setFirstLineHeadIndent:36];
        [p setHeadIndent:36];
        [p setTailIndent:-36];
    }
    if (bulletAt([storage string], r.location))
        listIndent(p, YES);
    [d setObject:f forKey:NSFontAttributeName];
    [d setObject:p forKey:NSParagraphStyleAttributeName];
    [d setObject:rgb(l->colour) forKey:NSForegroundColorAttributeName];
    if (r.length && [v shouldChangeTextInRange:r replacementString:nil]) {
        [storage addAttributes:[NSDictionary dictionaryWithObjectsAndKeys:f, NSFontAttributeName, p,
                                                                          NSParagraphStyleAttributeName, rgb(l->colour),
                                                                          NSForegroundColorAttributeName, nil]
                         range:r];
        [v didChangeText];
    }
    [v setTypingAttributes:d];
    [window makeFirstResponder:v];
    [self showLook];
}

- (void)bullets:(id)sender /* the selected paragraphs become a list; a list becomes plain paragraphs */
{
    NSTextView *v = [self view];
    NSRange was = [v selectedRange], r = [[storage string] lineRangeForRange:was], line;
    NSMutableAttributedString *m = [[[storage attributedSubstringFromRange:r] mutableCopy] autorelease];
    NSMutableDictionary *d = [[[v typingAttributes] mutableCopy] autorelease];
    BOOL on = NO;
    int i = 0, first = 0;
    do {
        line = [[m string] lineRangeForRange:NSMakeRange(i, 0)];
        on = on || !bulletAt([m string], i);
        i = NSMaxRange(line);
    } while (i < (int)[m length]);
    i = 0;
    do {
        NSDictionary *a = i < (int)[m length] ? [m attributesAtIndex:i effectiveRange:NULL] : d;
        NSParagraphStyle *old = [a objectForKey:NSParagraphStyleAttributeName];
        NSMutableParagraphStyle *p = [[(old ? old : [NSParagraphStyle defaultParagraphStyle]) mutableCopy] autorelease];
        BOOL has = bulletAt([m string], i);
        listIndent(p, on);
        if (on && !has)
            [m insertAttributedString:[[[NSAttributedString alloc] initWithString:bullet() attributes:a] autorelease] atIndex:i];
        else if (!on)
            [m deleteCharactersInRange:NSMakeRange(i, 2)];
        if (!i)
            first = on == has ? 0 : on ? 2 : -2;
        line = [[m string] lineRangeForRange:NSMakeRange(i, 0)];
        [m addAttribute:NSParagraphStyleAttributeName value:p range:line];
        [d setObject:p forKey:NSParagraphStyleAttributeName];
        i = NSMaxRange(line);
    } while (i < (int)[m length]);
    if (![v shouldChangeTextInRange:r replacementString:[m string]])
        return;
    [storage replaceCharactersInRange:r withAttributedString:m];
    [v didChangeText];
    i = (int)was.location + first;
    if (i < (int)r.location)
        i = r.location;
    [v setSelectedRange:was.length ? NSMakeRange(r.location, [m length]) : NSMakeRange(i, 0)];
    [v setTypingAttributes:d];
    [window makeFirstResponder:v];
    [self showLook];
}

- (void)chooseColour:(id)sender
{
    [window makeFirstResponder:[self view]];
    [NSApp orderFrontColorPanel:self];
}

- (NSDictionary *)lookHere
{
    NSTextView *v = [self view];
    NSRange r = [v selectedRange];
    return r.length && NSMaxRange(r) <= [storage length] ? [storage attributesAtIndex:r.location effectiveRange:NULL]
                                                          : [v typingAttributes];
}

- (NSFontTraitMask)fontTraits
{
    return [[NSFontManager sharedFontManager] traitsOfFont:orPlain([[self lookHere] objectForKey:NSFontAttributeName])];
}

static void choose(NSPopUpButton *p, NSString *title)
{
    if (!title || [title isEqual:[p titleOfSelectedItem]])
        return;
    if ([p indexOfItemWithTitle:title] < 0)
        [p addItemWithTitle:title];
    [p selectItemWithTitle:title];
}

- (void)showLook /* the toolbar tells how the text at the insertion point looks */
{
    NSDictionary *d = [self lookHere];
    NSFont *f = orPlain([d objectForKey:NSFontAttributeName]);
    NSParagraphStyle *p = [d objectForKey:NSParagraphStyleAttributeName];
    int t = [self fontTraits], i, a = p ? [p alignment] : NSLeftTextAlignment;
    NSColor *c = [d objectForKey:NSForegroundColorAttributeName];
    int hex = c ? hexOf(c) : 0;
    choose(facePop, [f familyName]);
    choose(sizePop, [NSString stringWithFormat:@"%g", [f pointSize]]);
    [bold setState:(t & NSBoldFontMask) != 0];
    [italic setState:(t & NSItalicFontMask) != 0];
    [under setState:[[d objectForKey:NSUnderlineStyleAttributeName] intValue] != 0];
    a = a == NSCenterTextAlignment ? 1 : a == NSRightTextAlignment ? 2 : a == NSJustifiedTextAlignment ? 3 : 0;
    for (i = 0; i < 4; i++)
        [sides[i] setState:i == a];
    for (i = LOOKS - 1; i > 0; i--)
        if ([f pointSize] == looks[i].size && [[f fontName] isEqual:looks[i].font] && hex == looks[i].colour)
            break;
    if ([stylePop indexOfSelectedItem] != i)
        [stylePop selectItemAtIndex:i];
}

/* ---- pictures, WordArt, pages ---- */

- (void)insert:(NSAttributedString *)s
{
    NSTextView *v = [self view];
    NSRange r = [v selectedRange];
    NSMutableAttributedString *m = [[s mutableCopy] autorelease];
    if (!s || ![v shouldChangeTextInRange:r replacementString:[s string]])
        return;
    [m addAttributes:[v typingAttributes] range:NSMakeRange(0, [m length])];
    [storage replaceCharactersInRange:r withAttributedString:m];
    [v didChangeText];
    [v setSelectedRange:NSMakeRange(r.location + [m length], 0)];
    [v scrollRangeToVisible:NSMakeRange(r.location, [m length])];
    [window makeFirstResponder:v];
}

- (NSTextAttachment *)chosen:(NSRange *)where /* the picture that is selected or beside the insertion point */
{
    NSRange r = [[self view] selectedRange];
    int n = [storage length], i;
    for (i = r.location; i >= (int)r.location - 1 && i >= 0; i--)
        if (i < n) {
            id a = [storage attribute:NSAttachmentAttributeName atIndex:i effectiveRange:NULL];
            if (a) {
                *where = NSMakeRange(i, 1);
                return a;
            }
        }
    return nil;
}

- (void)insertPicture:(id)sender
{
    NSOpenPanel *p = [NSOpenPanel openPanel];
    NSData *d;
    NSAttributedString *s;
    NSRange r;
    if (![p runModalForDirectory:NSHomeDirectory() file:nil types:[NSImage imageFileTypes]])
        return;
    d = [NSData dataWithContentsOfFile:[p filename]];
    s = d ? attached(d, [[p filename] lastPathComponent]) : nil;
    if (!s || ![[[s attribute:NSAttachmentAttributeName atIndex:0 effectiveRange:&r] attachmentCell]
                  isKindOfClass:[Piece class]]) {
        NSRunAlertPanel(@"HiveWrite", @"That is not a picture that HiveWrite can open.", @"OK", nil, nil);
        return;
    }
    [self insert:s];
}

- (void)editArtAt:(int)i
{
    NSTextAttachment *a = [storage attribute:NSAttachmentAttributeName atIndex:i effectiveRange:NULL];
    Piece *p = a ? [Piece pieceFor:a] : nil;
    WordArt *w;
    if (!p || !p->word)
        return;
    w = [[[WordArt alloc] init] autorelease];
    [w readFrom:[[a fileWrapper] regularFileContents]];
    if (!artPanel)
        artPanel = [[ArtPanel alloc] init];
    if ([artPanel edit:w]) {
        [[self view] setSelectedRange:NSMakeRange(i, 1)];
        [self insert:attached([w eps], @"WordArt.eps")];
    }
    [window makeKeyAndOrderFront:self];
}

- (void)insertArt:(id)sender
{
    WordArt *w = [[[WordArt alloc] init] autorelease];
    NSTextView *v = [self view];
    NSRange r = [v selectedRange], where;
    NSTextAttachment *a = [self chosen:&where];
    if (r.length == 1 && a && [Piece pieceFor:a]->word) {
        [self editArtAt:where.location];
        return;
    }
    if (r.length && r.length < 60) { /* the selected words become the art */
        NSMutableString *s = [[[[storage string] substringWithRange:r] mutableCopy] autorelease];
        int i;
        for (i = [s length] - 1; i >= 0; i--)
            if ([s characterAtIndex:i] < ' ' || [s characterAtIndex:i] == NSAttachmentCharacter)
                [s replaceCharactersInRange:NSMakeRange(i, 1) withString:i == (int)[s length] - 1 ? @"" : @" "];
        [w setText:s];
    }
    if (!artPanel)
        artPanel = [[ArtPanel alloc] init];
    if ([artPanel edit:w])
        [self insert:attached([w eps], @"WordArt.eps")];
    [window makeKeyAndOrderFront:self];
}

- (void)scalePicture:(id)sender
{
    NSRange where;
    NSTextAttachment *a = [self chosen:&where];
    if (!a) {
        NSRunAlertPanel(@"HiveWrite", @"Click a picture or a WordArt first.", @"OK", nil, nil);
        return;
    }
    [[self view] setSelectedRange:where];
    [self insert:resized(a, [sender tag] > 0 ? 1.25 : .8)];
    [[self view] setSelectedRange:where];
}

- (void)newPage:(id)sender
{
    [[self view] insertText:formFeed()];
}

/* ---- Edit ---- */

- (void)undo:(id)sender
{
    [[[self view] undoManager] undo];
    [self paginate];
    [self countWords];
    [self setEdited:YES];
}

- (void)redo:(id)sender
{
    [[[self view] undoManager] redo];
    [self paginate];
    [self countWords];
    [self setEdited:YES];
}

- (void)cut:(id)sender
{
    [[self view] cut:sender];
}

- (void)copy:(id)sender
{
    [[self view] copy:sender];
}

- (void)paste:(id)sender
{
    [[self view] paste:sender];
}

- (NSTextView *)writing
{
    return [self view];
}

- (void)reveal:(NSRange)r
{
    NSTextView *v = [self view];
    NSRange g = [layout glyphRangeForCharacterRange:r actualCharacterRange:NULL];
    [v setSelectedRange:r];
    if (g.location < [layout numberOfGlyphs])
        v = [[layout textContainerForGlyphAtIndex:g.location effectiveRange:NULL] textView];
    [v scrollRangeToVisible:r];
}

- (void)find:(id)sender
{
    if (!findPanel)
        findPanel = [[FindPanel alloc] init];
    [findPanel show];
}

- (void)findNext:(id)sender
{
    if (findPanel)
        [findPanel next:sender];
    else
        [self find:sender];
}

/* ---- the window ---- */

- (void)buildMenus
{
    NSMenu *bar = [[NSMenu alloc] initWithTitle:@"HiveWrite"], *m = submenu(bar, @"");
    static NSString *const names[4] = {@"Left", @"Centre", @"Right", @"Both Sides"};
    int i;
    item(m, @"About HiveWrite", @selector(about:), @"", self);
    [NSApp setAppleMenu:m];
    m = submenu(bar, @"File");
    item(m, @"New", @selector(newDocument:), @"n", self);
    item(m, @"Open...", @selector(open:), @"o", self);
    item(m, @"Save", @selector(save:), @"s", self);
    item(m, @"Save As...", @selector(saveAs:), @"S", self);
    item(m, @"Page Setup...", @selector(pageSetup:), @"P", self);
    item(m, @"Print...", @selector(print:), @"p", self);
    item(m, @"Quit HiveWrite", @selector(terminate:), @"q", nil);
    m = submenu(bar, @"Edit");
    item(m, @"Undo", @selector(undo:), @"z", self);
    item(m, @"Redo", @selector(redo:), @"Z", self);
    item(m, @"Cut", @selector(cut:), @"x", nil);
    item(m, @"Copy", @selector(copy:), @"c", nil);
    item(m, @"Paste", @selector(paste:), @"v", nil);
    item(m, @"Select All", @selector(selectAll:), @"a", nil);
    item(m, @"Find and Replace...", @selector(find:), @"f", self);
    item(m, @"Find Next", @selector(findNext:), @"g", self);
    item(m, @"Check Spelling", @selector(checkSpelling:), @";", nil);
    m = submenu(bar, @"Insert");
    item(m, @"Picture...", @selector(insertPicture:), @"", self);
    item(m, @"WordArt...", @selector(insertArt:), @"w", self);
    item(m, @"New Page", @selector(newPage:), @"", self);
    m = submenu(bar, @"Format");
    item(m, @"Bold", @selector(makeBold:), @"b", self);
    item(m, @"Italic", @selector(makeItalic:), @"i", self);
    item(m, @"Underline", @selector(makeUnder:), @"u", self);
    item(m, @"Colour...", @selector(chooseColour:), @"C", self);
    for (i = 0; i < 4; i++)
        [item(m, names[i], @selector(align:), @"", self) setTag:i];
    item(m, @"Bullets", @selector(bullets:), @"l", self);
    [item(m, @"Larger Picture", @selector(scalePicture:), @"+", self) setTag:1];
    [item(m, @"Smaller Picture", @selector(scalePicture:), @"-", self) setTag:-1];
    [NSApp setMainMenu:bar];
}

- (void)build
{
    NSView *all, *bar, *foot;
    NSScrollView *scroll;
    NSMutableArray *names = [NSMutableArray array];
    NSSize screen = [[NSScreen mainScreen] frame].size;
    float w = screen.width >= 1000 ? 900 : screen.width - 40, h = screen.height >= 1100 ? 980 : screen.height - 90;
    int i, x;
    static NSString *const tips[22] = {
        @"New document", @"Open a document", @"Save", @"Print", @"Undo", @"Redo", @"Cut", @"Copy", @"Paste", @"", @"", @"Bold",
        @"Italic", @"Underline", @"Left", @"Centre", @"Right", @"Both sides", @"", @"Insert a picture", @"Insert WordArt",
        @"Begin a new page"};
    SEL actions[9];
    paper = [[NSPrintInfo sharedPrintInfo] copy];
    [self buildMenus];
    window = [[NSWindow alloc] initWithContentRect:NSMakeRect((screen.width - w) / 2, (screen.height - h) / 2 - 8, w, h)
                                         styleMask:NSTitledWindowMask | NSClosableWindowMask | NSMiniaturizableWindowMask |
                                                   NSResizableWindowMask
                                           backing:NSBackingStoreBuffered defer:NO];
    [window setReleasedWhenClosed:NO];
    [window setMinSize:NSMakeSize(710, 400)];
    [window setDelegate:self];
    all = [window contentView];

    bar = plate(NSMakeRect(0, h - 70, w, 70), PANEL, YES, all);
    [bar setAutoresizingMask:NSViewWidthSizable | NSViewMinYMargin];
    actions[0] = @selector(newDocument:), actions[1] = @selector(open:), actions[2] = @selector(save:);
    actions[3] = @selector(print:), actions[4] = @selector(undo:), actions[5] = @selector(redo:);
    actions[6] = @selector(cut:), actions[7] = @selector(copy:), actions[8] = @selector(paste:);
    for (i = 0, x = 8; i < 9; i++, x += 28) {
        if (i == 4 || i == 6)
            x += 8;
        toolButton(@"Bar", 18, i, tips[i], NSMakeRect(x, 38, 27, 26), self, actions[i], bar);
    }
    x += 12;
    pushButton(@"WordArt...", NSMakeRect(x, 38, 92, 26), self, @selector(insertArt:), bar);
    pushButton(@"Picture...", NSMakeRect(x + 98, 38, 84, 26), self, @selector(insertPicture:), bar);
    pushButton(@"New Page", NSMakeRect(x + 188, 38, 84, 26), self, @selector(newPage:), bar);

    for (i = 0; i < LOOKS; i++)
        [names addObject:looks[i].name];
    stylePop = popup(names, NSMakeRect(8, 8, 106, 22), self, @selector(chooseStyle:), bar);
    facePop = popup([[[NSFontManager sharedFontManager] availableFontFamilies] sortedArrayUsingSelector:@selector(compare:)],
                    NSMakeRect(120, 8, 140, 22), self, @selector(chooseFace:), bar);
    sizePop = popup([NSArray arrayWithObjects:@"9", @"10", @"12", @"13", @"14", @"16", @"18", @"20", @"24", @"30", @"36",
                                              @"48", @"72", nil],
                    NSMakeRect(266, 8, 56, 22), self, @selector(chooseSize:), bar);
    x = 332;
    bold = toolButton(@"Bar", 18, 11, tips[11], NSMakeRect(x, 6, 27, 26), self, @selector(makeBold:), bar);
    italic = toolButton(@"Bar", 18, 12, tips[12], NSMakeRect(x + 28, 6, 27, 26), self, @selector(makeItalic:), bar);
    under = toolButton(@"Bar", 18, 13, tips[13], NSMakeRect(x + 56, 6, 27, 26), self, @selector(makeUnder:), bar);
    [bold setButtonType:NSPushOnPushOffButton];
    [italic setButtonType:NSPushOnPushOffButton];
    [under setButtonType:NSPushOnPushOffButton];
    x += 92;
    for (i = 0; i < 4; i++) {
        sides[i] = toolButton(@"Bar", 18, 14 + i, tips[14 + i], NSMakeRect(x + 28 * i, 6, 27, 26), self, @selector(align:), bar);
        [sides[i] setButtonType:NSPushOnPushOffButton];
        [sides[i] setTag:i];
    }
    pushButton(@"Colour...", NSMakeRect(x + 122, 6, 80, 26), self, @selector(chooseColour:), bar);
    pushButton(@"Bullets", NSMakeRect(x + 208, 6, 66, 26), self, @selector(bullets:), bar);

    foot = plate(NSMakeRect(0, 0, w, 24), PANEL, YES, all);
    [foot setAutoresizingMask:NSViewWidthSizable];
    place = label(@"", NSMakeRect(10, 4, w - 20, 16), foot);

    scroll = [[NSScrollView alloc] initWithFrame:NSMakeRect(0, 24, w, h - 94)];
    [scroll setAutoresizingMask:NSViewWidthSizable | NSViewHeightSizable];
    [scroll setHasVerticalScroller:YES];
    [scroll setHasHorizontalScroller:YES];
    [scroll setBackgroundColor:rgb(DESK)];
    desk = [[Desk alloc] initWithFrame:NSMakeRect(0, 0, w - 20, h - 120)];
    [desk setAutoresizingMask:NSViewWidthSizable];
    [desk setAutoresizesSubviews:NO];
    [scroll setDocumentView:desk];
    [all addSubview:scroll];

    storage = [[NSTextStorage alloc] init];
    [storage setDelegate:self];
    layout = [[NSLayoutManager alloc] init];
    [storage addLayoutManager:layout];
    [layout setBackgroundLayoutEnabled:NO];
    [self addPage];
    [self setDocument:nil from:nil];
}

- (void)windowDidResize:(NSNotification *)n
{
    [self arrange];
}

- (BOOL)windowShouldClose:(id)sender
{
    [NSApp terminate:self];
    return NO;
}

- (void)applicationDidFinishLaunching:(NSNotification *)n
{
    [window makeKeyAndOrderFront:self];
    [window makeFirstResponder:[self view]];
    [NSApp activateIgnoringOtherApps:YES];
}

- (BOOL)applicationShouldTerminate:(id)sender
{
    return closing = [self mayDiscard];
}

- (BOOL)application:(NSApplication *)a openFile:(NSString *)file
{
    if ([self mayDiscard])
        [self openFile:file];
    return YES;
}

- (void)about:(id)sender
{
    NSRunAlertPanel(@"HiveWrite", @"A word processor for Rhapsody, made for the Kernel Hive museum. Its source is a "
                                  @"ProjectBuilder project: change it and build your own.", @"OK", nil, nil);
}

@end

int main(int argc, const char *argv[])
{
    NSAutoreleasePool *pool = [[NSAutoreleasePool alloc] init];
    [NSApplication sharedApplication];
    app = [[App alloc] init];
    [app build];
    [NSApp setDelegate:app];
    [pool release];
    [NSApp run];
    return 0;
}
