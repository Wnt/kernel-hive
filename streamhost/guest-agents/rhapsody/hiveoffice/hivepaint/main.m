/* HivePaint, a paint program for Rhapsody DR2. The window, the menus and the files. */
#import "canvas.h"
#import <math.h>
#import <stdlib.h>
#import <string.h>

#define COLOURS 36
static const int colours[COLOURS] = {
    0x000000, 0x404040, 0x7f7f7f, 0x7a1a1a, 0xe02020, 0xf07818, 0xf8c010, 0xfff030, 0x208838, 0x18a8a0, 0x1868d0, 0x203090,
    0x682898, 0xb02890, 0x7a4a20, 0x506030, 0x104858, 0x602030, 0xffffff, 0xe0e0e0, 0xb8b8b8, 0xc08080, 0xff9090, 0xffc090,
    0xffe090, 0xffffb0, 0x90e070, 0x90e8e0, 0x90c8ff, 0x90a0f0, 0xc8a0f0, 0xf8a8e0, 0xd8b088, 0xb8c890, 0xa0c0d0, 0xf0d0d0};

static NSString *const hints[TOOLS] = {
    @"Select: drag a rectangle, then move it or pull its handles. Option-drag leaves a copy.",
    @"Free-form select: draw around what you want to move.", @"Eraser: rubs out to the background colour.",
    @"Fill: click inside an area to fill it.", @"Pick colour: click a colour in the picture.",
    @"Magnifier: click to see larger. With Shift, smaller.", @"Pencil: a line one pixel wide.",
    @"Brush: smooth strokes in five widths.", @"Airbrush: hold the button for more paint.",
    @"Text: drag a frame, then type. Click outside the frame when it is ready.",
    @"Line: drag. Shift keeps it level, upright or slanting.",
    @"Curve: drag a line, then pull it twice to bend it.", @"Rectangle: Shift makes a square.", @"Rounded rectangle",
    @"Ellipse: Shift makes a circle.", @"Triangle", @"Diamond", @"Star", @"Arrow", @"Heart", @"Speech bubble",
    @"Polygon: drag the first side, click the corners, double-click the last one."};

@class Palette, Options;

@interface App : NSObject
{
@public
    NSWindow *window;
    Canvas *canvas;
    NSButton *tools[TOOLS], *boldButton, *italicButton;
    NSTextField *hint, *place, *extent;
    NSPopUpButton *facePop, *sizePop;
    Palette *palette;
    Options *options;
    NSString *path;
    NSPrintInfo *paper;
    BOOL editsBack;
}
- (void)build;
- (void)openFile:(NSString *)file;
- (void)chooseTool:(id)sender;
- (void)blank;
- (void)save:(id)sender;
@end

static App *app;

/* ---- the colours ---- */

@interface Palette : NSView
@end

@implementation Palette

- (BOOL)acceptsFirstMouse:(NSEvent *)e
{
    return YES;
}

- (void)well:(int)colour at:(NSRect)r
{
    fill(EDGE, r.origin.x, r.origin.y, r.size.width, r.size.height);
    r = NSInsetRect(r, 1, 1);
    fill(0xffffff, r.origin.x, r.origin.y, r.size.width, r.size.height);
    r = NSInsetRect(r, 2, 2);
    fill(colour, r.origin.x, r.origin.y, r.size.width, r.size.height);
}

- (void)drawRect:(NSRect)r
{
    int i;
    [self well:app->canvas->back at:NSMakeRect(18, 2, 28, 28)];
    [self well:app->canvas->fore at:NSMakeRect(4, 14, 28, 28)];
    for (i = 0; i < COLOURS; i++) {
        NSRect c = NSMakeRect(58 + i % (COLOURS / 2) * 23, i < COLOURS / 2 ? 23 : 1, 21, 20);
        fill(EDGE, c.origin.x, c.origin.y, c.size.width, c.size.height);
        c = NSInsetRect(c, 1, 1);
        fill(colours[i], c.origin.x, c.origin.y, c.size.width, c.size.height);
    }
}

- (void)press:(NSEvent *)e back:(BOOL)back
{
    NSPoint p = [self convertPoint:[e locationInWindow] fromView:nil];
    int i = (int)((p.x - 58) / 23) + (p.y < 22 ? COLOURS / 2 : 0);
    if (p.x < 50) { /* the two wells: change places */
        int was = app->canvas->fore;
        app->canvas->fore = app->canvas->back;
        app->canvas->back = was;
    } else if (p.x >= 58 && (p.x - 58) / 23 < COLOURS / 2) {
        if (back)
            app->canvas->back = colours[i];
        else
            app->canvas->fore = colours[i];
        if ([e clickCount] > 1)
            [app performSelector:@selector(editColour:) withObject:self];
    }
    [self setNeedsDisplay:YES];
    [app->canvas lookChanged];
}

- (void)mouseDown:(NSEvent *)e
{
    [self press:e back:([e modifierFlags] & NSControlKeyMask) != 0];
}

- (void)rightMouseDown:(NSEvent *)e
{
    [self press:e back:YES];
}

@end

/* ---- the choices under the tools ---- */

@interface Options : NSView
@end

@implementation Options

- (BOOL)isFlipped
{
    return YES;
}

/* What the tool lets one choose: 1 a width, 2 a width and a style, 3 see-through or not, 4 enlargement, 0 nothing. */
- (int)kind
{
    Tool t = app->canvas->tool;
    return t == SELECT || t == LASSO ? 3 : t == MAGNIFIER ? 4 : t >= FIRST_FIGURE ? 2
         : t == ERASER || t == BRUSH || t == SPRAY || t == LINE || t == CURVE ? 1 : 0;
}

- (void)drawRect:(NSRect)r
{
    Canvas *c = app->canvas;
    int kind = [self kind], i, w = (int)[self bounds].size.width;
    fill(0xe4e6ec, 0, 0, w, [self bounds].size.height);
    bevel([self bounds], 0x7c8294, 0xffffff);
    for (i = 0; i < SIZES + 3; i++) {
        BOOL on = NO;
        NSRect row = NSMakeRect(2, 2 + i * 20, w - 4, 20);
        int ink;
        if (kind == 0 || (kind == 1 && i >= SIZES) || (kind == 3 && i > 1) || (kind == 4 && i > 3))
            break;
        on = kind == 3 ? c->seeThrough == i : kind == 4 ? c->zoom == 1 << i : i < SIZES ? c->size == i : (int)c->style == i - SIZES;
        if (on)
            fill(HEADING, row.origin.x, row.origin.y, row.size.width, row.size.height);
        ink = on ? 0xffffff : INK;
        if (kind == 3 || kind == 4) {
            NSString *s = kind == 3 ? i ? @"Clear" : @"Solid" : [NSString stringWithFormat:@"%d x", 1 << i];
            [s drawAtPoint:NSMakePoint(5, row.origin.y + 3) withAttributes:look(ink, 10)];
        } else if (i < SIZES) {
            int h = lineWidth(LINE, i);
            fill(ink, 8, row.origin.y + 10 - h / 2, w - 16, h);
        } else {
            NSRect b = NSMakeRect(12, row.origin.y + 4, w - 24, 12);
            fill(ink, b.origin.x, b.origin.y, b.size.width, b.size.height);
            b = NSInsetRect(b, 2, 2);
            if (i - SIZES != FILL)
                fill(i - SIZES == OUTLINE ? on ? HEADING : 0xe4e6ec : 0xa0a6b8, b.origin.x, b.origin.y, b.size.width,
                     b.size.height);
        }
    }
}

- (void)mouseDown:(NSEvent *)e
{
    Canvas *c = app->canvas;
    int i = (int)(([self convertPoint:[e locationInWindow] fromView:nil].y - 2) / 20), kind = [self kind];
    if (i < 0)
        return;
    if (kind == 3 && i < 2)
        c->seeThrough = i;
    else if (kind == 4 && i < 4)
        [c setZoom:1 << i];
    else if ((kind == 1 || kind == 2) && i < SIZES)
        c->size = i;
    else if (kind == 2 && i < SIZES + 3)
        c->style = (Style)(i - SIZES);
    [self setNeedsDisplay:YES];
    [c lookChanged];
}

@end

/* ---- printing: the picture as large as the page allows ---- */

@interface Sheet : NSView
{
@public
    NSBitmapImageRep *rep;
}
@end

@implementation Sheet

- (BOOL)knowsPageRange:(NSRangePointer)r
{
    *r = NSMakeRange(1, 1);
    return YES;
}

- (NSRect)rectForPage:(int)n
{
    return [self bounds];
}

- (void)drawRect:(NSRect)r
{
    [rep drawInRect:[self bounds]];
}

@end

/* ---- pictures and files ---- */

static NSBitmapImageRep *repOf(const Pic *p)
{
    NSBitmapImageRep *r = newPicture(p->w, p->h);
    memcpy([r bitmapData], p->p, 3 * p->w * p->h);
    return [r autorelease];
}

static Pic *picOf(NSImageRep *r)
{
    NSBitmapImageRep *b = (NSBitmapImageRep *)r, *own = nil;
    int w = [r pixelsWide], h = [r pixelsHigh], x, y, k, spp, step;
    Pic *p;
    if (w <= 0 || h <= 0) { /* a drawing, such as EPS: one point is one pixel */
        w = (int)ceil([r size].width);
        h = (int)ceil([r size].height);
    }
    if (w <= 0 || h <= 0 || w > LARGEST || h > LARGEST)
        return 0;
    if (![r isKindOfClass:[NSBitmapImageRep class]] || [b bitsPerSample] != 8 || [b isPlanar] ||
        [b samplesPerPixel] < 3 || [[b colorSpaceName] isEqual:NSDeviceCMYKColorSpace]) {
        NSWindow *back = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, w, h) styleMask:NSBorderlessWindowMask
                                                      backing:NSBackingStoreBuffered defer:NO];
        [[back contentView] lockFocus];
        fill(0xffffff, 0, 0, w, h);
        [r drawInRect:NSMakeRect(0, 0, w, h)];
        own = b = [[NSBitmapImageRep alloc] initWithFocusedViewRect:NSMakeRect(0, 0, w, h)];
        [[back contentView] unlockFocus];
        [back release];
        if (!b || [b bitsPerSample] != 8 || [b samplesPerPixel] < 3 || [b isPlanar]) {
            [own release];
            return 0;
        }
    }
    spp = [b samplesPerPixel];
    step = [b bitsPerPixel] / 8;
    p = pic_new(w, h, 0xffffff);
    for (y = 0; y < h && y < [b pixelsHigh]; y++) {
        const unsigned char *s = [b bitmapData] + y * [b bytesPerRow];
        unsigned char *d = p->p + 3 * y * w;
        for (x = 0; x < w && x < [b pixelsWide]; x++, s += step, d += 3)
            for (k = 0; k < 3; k++) {
                int v = s[k] + (spp > 3 ? 255 - s[3] : 0); /* the clear parts become white */
                d[k] = v > 255 ? 255 : v;
            }
    }
    [own release];
    return p;
}

@implementation App

- (void)buildMenus
{
    NSMenu *bar = [[NSMenu alloc] initWithTitle:@"HivePaint"], *m = submenu(bar, @"");
    item(m, @"About HivePaint", @selector(about:), @"", self);
    [NSApp setAppleMenu:m];
    m = submenu(bar, @"File");
    item(m, @"New", @selector(newPicture:), @"n", self);
    item(m, @"Open...", @selector(open:), @"o", self);
    item(m, @"Save", @selector(save:), @"s", self);
    item(m, @"Save As...", @selector(saveAs:), @"S", self);
    item(m, @"Page Setup...", @selector(pageSetup:), @"P", self);
    item(m, @"Print...", @selector(print:), @"p", self);
    item(m, @"Quit HivePaint", @selector(terminate:), @"q", nil);
    m = submenu(bar, @"Edit");
    item(m, @"Undo", @selector(undo:), @"z", self);
    item(m, @"Redo", @selector(redo:), @"Z", self);
    item(m, @"Cut", @selector(cut:), @"x", self);
    item(m, @"Copy", @selector(copy:), @"c", self);
    item(m, @"Paste", @selector(paste:), @"v", self);
    item(m, @"Erase Selection", @selector(erase:), @"", self);
    item(m, @"Select All", @selector(selectAll:), @"a", self);
    m = submenu(bar, @"View");
    item(m, @"Zoom In", @selector(zoomIn:), @"+", self);
    item(m, @"Zoom Out", @selector(zoomOut:), @"-", self);
    item(m, @"Normal Size", @selector(zoomNormal:), @"0", self);
    item(m, @"Show or Hide Grid", @selector(toggleGrid:), @"g", self);
    item(m, @"Smooth or Sharp Edges", @selector(toggleSoft:), @"", self);
    m = submenu(bar, @"Image");
    item(m, @"Size...", @selector(resize:), @"e", self);
    item(m, @"Crop to Selection", @selector(crop:), @"k", self);
    item(m, @"Rotate Right", @selector(turnRight:), @"r", self);
    item(m, @"Rotate Left", @selector(turnLeft:), @"R", self);
    item(m, @"Mirror", @selector(mirror:), @"", self);
    item(m, @"Upside Down", @selector(flip:), @"", self);
    [item(m, @"Opposite Colours", @selector(effect:), @"i", self) setTag:INVERT];
    [item(m, @"Greys", @selector(effect:), @"", self) setTag:GREY];
    [item(m, @"Soften", @selector(effect:), @"", self) setTag:SOFTEN];
    [item(m, @"Sharpen", @selector(effect:), @"", self) setTag:SHARPEN];
    [item(m, @"Lighter", @selector(effect:), @"", self) setTag:LIGHTER];
    [item(m, @"Darker", @selector(effect:), @"", self) setTag:DARKER];
    item(m, @"Clear Everything", @selector(clearAll:), @"", self);
    item(m, @"Edit Colour...", @selector(editColour:), @"", self);
    [NSApp setMainMenu:bar];
}

- (void)build
{
    NSView *all, *bar, *side, *foot;
    NSScrollView *scroll;
    NSSize screen = [[NSScreen mainScreen] frame].size;
    float w = screen.width >= 1400 ? 1060 : screen.width - 40, h = screen.height >= 1100 ? 880 : screen.height - 90;
    int i, x;
    [self buildMenus];
    window = [[NSWindow alloc] initWithContentRect:NSMakeRect((screen.width - w) / 2, (screen.height - h) / 2, w, h)
                                         styleMask:NSTitledWindowMask | NSClosableWindowMask | NSMiniaturizableWindowMask |
                                                   NSResizableWindowMask
                                           backing:NSBackingStoreBuffered defer:NO];
    [window setReleasedWhenClosed:NO];
    [window setMinSize:NSMakeSize(700, 560)];
    [window setDelegate:self];
    [window setAcceptsMouseMovedEvents:YES];
    all = [window contentView];

    bar = plate(NSMakeRect(0, h - 38, w, 38), PANEL, YES, all);
    [bar setAutoresizingMask:NSViewWidthSizable | NSViewMinYMargin];
    {
        SEL actions[11];
        static NSString *const tips[11] = {@"New picture", @"Open a picture", @"Save", @"Print", @"Undo", @"Redo", @"Cut",
                                           @"Copy", @"Paste", @"See smaller", @"See larger"};
        actions[0] = @selector(newPicture:), actions[1] = @selector(open:), actions[2] = @selector(save:);
        actions[3] = @selector(print:), actions[4] = @selector(undo:), actions[5] = @selector(redo:);
        actions[6] = @selector(cut:), actions[7] = @selector(copy:), actions[8] = @selector(paste:);
        actions[9] = @selector(zoomOut:), actions[10] = @selector(zoomIn:);
        for (i = 0, x = 8; i < 11; i++, x += 28) {
            if (i == 4 || i == 6 || i == 9)
                x += 8;
            toolButton(@"Bar", 18, i, tips[i], NSMakeRect(x, 6, 27, 26), self, actions[i], bar);
        }
        x += 14;
    }
    label(@"Text:", NSMakeRect(x, 9, 32, 16), bar);
    facePop = popup(faceNames(), NSMakeRect(x + 34, 8, 128, 22), self, @selector(textLook:), bar);
    sizePop = popup([NSArray arrayWithObjects:@"12", @"16", @"20", @"24", @"32", @"48", @"64", @"96", @"144", nil],
                    NSMakeRect(x + 168, 8, 62, 22), self, @selector(textLook:), bar);
    [sizePop selectItemWithTitle:@"48"];
    boldButton = toolButton(@"Bar", 18, 11, @"Bold", NSMakeRect(x + 238, 6, 27, 26), self, @selector(textLook:), bar);
    italicButton = toolButton(@"Bar", 18, 12, @"Italic", NSMakeRect(x + 266, 6, 27, 26), self, @selector(textLook:), bar);
    [boldButton setButtonType:NSPushOnPushOffButton];
    [italicButton setButtonType:NSPushOnPushOffButton];

    side = plate(NSMakeRect(0, 76, 76, h - 114), PANEL, YES, all);
    [side setAutoresizingMask:NSViewHeightSizable];
    for (i = 0; i < TOOLS; i++) {
        tools[i] = toolButton(@"Tools", 22, i, hints[i],
                              NSMakeRect(7 + i % 2 * 31, h - 114 - 38 - i / 2 * 31, 30, 30), self, @selector(chooseTool:), side);
        [tools[i] setButtonType:NSPushOnPushOffButton];
        [tools[i] setAutoresizingMask:NSViewMinYMargin];
    }
    options = [[Options alloc] initWithFrame:NSMakeRect(7, h - 114 - 38 - 10 * 31 - 176, 62, 166)];
    [options setAutoresizingMask:NSViewMinYMargin];
    [side addSubview:options];

    foot = plate(NSMakeRect(0, 0, w, 76), PANEL, YES, all);
    [foot setAutoresizingMask:NSViewWidthSizable];
    palette = [[Palette alloc] initWithFrame:NSMakeRect(8, 26, 480, 44)];
    [foot addSubview:palette];
    pushButton(@"Edit Colour...", NSMakeRect(496, 36, 110, 24), self, @selector(editColour:), foot);
    hint = label(@"", NSMakeRect(10, 5, w - 300, 16), foot);
    [hint setAutoresizingMask:NSViewWidthSizable];
    place = label(@"", NSMakeRect(w - 280, 5, 90, 16), foot);
    extent = label(@"", NSMakeRect(w - 185, 5, 175, 16), foot);
    [place setAutoresizingMask:NSViewMinXMargin];
    [extent setAutoresizingMask:NSViewMinXMargin];

    scroll = [[NSScrollView alloc] initWithFrame:NSMakeRect(76, 76, w - 76, h - 114)];
    [scroll setAutoresizingMask:NSViewWidthSizable | NSViewHeightSizable];
    [scroll setHasVerticalScroller:YES];
    [scroll setHasHorizontalScroller:YES];
    [scroll setBackgroundColor:rgb(DESK)];
    canvas = [[Canvas alloc] initWithFrame:NSMakeRect(0, 0, 10, 10)];
    canvas->owner = self;
    [scroll setDocumentView:canvas];
    [all addSubview:scroll];
    paper = [[NSPrintInfo sharedPrintInfo] copy];
    [self blank];
    [self chooseTool:tools[BRUSH]];
}

/* ---- news from the canvas ---- */

- (void)canvasChanged:(Canvas *)c
{
    int w, h;
    [c selectionSize:&w by:&h];
    [extent setStringValue:[NSString stringWithFormat:@"%@ %d x %d   %d%%", [c hasSelection] ? @"Selected" : @"Picture", w, h,
                                                      c->zoom * 100]];
    [window setDocumentEdited:c->edited];
    [options setNeedsDisplay:YES];
}

- (void)canvas:(Canvas *)c pointsAt:(int)x and:(int)y size:(int)w by:(int)h
{
    [place setStringValue:[NSString stringWithFormat:@"%d, %d", x, y]];
    if (w)
        [extent setStringValue:[NSString stringWithFormat:@"%d x %d", w, h]];
}

- (void)canvas:(Canvas *)c picked:(int)colour back:(BOOL)b
{
    if (b)
        c->back = colour;
    else
        c->fore = colour;
    [palette setNeedsDisplay:YES];
    [palette displayIfNeeded];
}

- (void)canvasChoseTool:(Canvas *)c
{
    int i;
    for (i = 0; i < TOOLS; i++)
        [tools[i] setState:i == (int)c->tool];
    [hint setStringValue:hints[c->tool]];
    [options setNeedsDisplay:YES];
}

- (void)chooseTool:(id)sender
{
    [canvas setTool:(Tool)[sender tag]];
    [self canvasChoseTool:canvas];
    [window makeFirstResponder:canvas];
}

- (void)textLook:(id)sender
{
    canvas->face = [facePop indexOfSelectedItem];
    canvas->points = [[sizePop titleOfSelectedItem] intValue];
    canvas->bold = [boldButton state];
    canvas->italic = [italicButton state];
    [canvas lookChanged];
    [window makeFirstResponder:canvas];
}

/* ---- files ---- */

- (void)nameWindow
{
    [window setTitle:[NSString stringWithFormat:@"%@ - HivePaint", path ? [path lastPathComponent] : @"Untitled"]];
}

- (void)blank
{
    [canvas setPicture:pic_new(900, 640, 0xffffff)];
    [path release];
    path = nil;
    [self nameWindow];
}

- (BOOL)mayDiscard
{
    [canvas settle];
    if (!canvas->edited)
        return YES;
    switch (NSRunAlertPanel(@"HivePaint", @"Save the changes to this picture first?", @"Save", @"Don't Save", @"Cancel")) {
    case NSAlertDefaultReturn:
        [self save:self];
        return !canvas->edited;
    case NSAlertAlternateReturn: return YES;
    default: return NO;
    }
}

- (void)newPicture:(id)sender
{
    if ([self mayDiscard])
        [self blank];
}

- (void)openFile:(NSString *)file
{
    NSImageRep *r = [NSImageRep imageRepWithContentsOfFile:file];
    Pic *p = r ? picOf(r) : 0;
    if (!p) {
        NSRunAlertPanel(@"HivePaint", @"%@ is not a picture that HivePaint can open.", @"OK", nil, nil,
                        [file lastPathComponent]);
        return;
    }
    [canvas setPicture:p];
    [path autorelease];
    path = [file copy];
    [self nameWindow];
}

- (void)open:(id)sender
{
    NSOpenPanel *p = [NSOpenPanel openPanel];
    if ([self mayDiscard] && [p runModalForDirectory:NSHomeDirectory() file:nil types:[NSImage imageFileTypes]])
        [self openFile:[p filename]];
}

- (BOOL)write:(NSString *)file
{
    NSString *kind = [[file pathExtension] lowercaseString];
    NSBitmapImageRep *r;
    NSData *d;
    [canvas settle];
    r = repOf(canvas->pic);
    if ([kind isEqual:@"png"])
        d = [r representationUsingType:NSPNGFileType properties:nil];
    else if ([kind isEqual:@"gif"])
        d = [r representationUsingType:NSGIFFileType properties:nil];
    else if ([kind isEqual:@"jpg"] || [kind isEqual:@"jpeg"])
        d = [r representationUsingType:NSJPEGFileType properties:nil];
    else
        d = [r TIFFRepresentationUsingCompression:NSTIFFCompressionLZW factor:0];
    if (![d writeToFile:file atomically:YES]) {
        NSRunAlertPanel(@"HivePaint", @"The picture could not be saved there.", @"OK", nil, nil);
        return NO;
    }
    canvas->edited = NO;
    [window setDocumentEdited:NO];
    return YES;
}

- (void)saveAs:(id)sender
{
    NSSavePanel *p = [NSSavePanel savePanel];
    NSView *v = [[[NSView alloc] initWithFrame:NSMakeRect(0, 0, 240, 34)] autorelease];
    NSArray *kinds = [NSArray arrayWithObjects:@"tiff", @"png", @"jpg", @"gif", nil];
    NSPopUpButton *kind;
    NSString *file;
    [canvas settle];
    label(@"Format:", NSMakeRect(10, 8, 50, 16), v);
    kind = popup([NSArray arrayWithObjects:@"TIFF", @"PNG", @"JPEG", @"GIF", nil], NSMakeRect(64, 6, 100, 22), nil, NULL, v);
    [p setTitle:@"Save Picture"];
    [p setRequiredFileType:@""];
    [p setAccessoryView:v];
    if ([p runModalForDirectory:NSHomeDirectory() file:path ? [[path lastPathComponent] stringByDeletingPathExtension]
                                                            : @"My Picture"]) {
        file = [p filename];
        if (![[file pathExtension] length])
            file = [file stringByAppendingPathExtension:[kinds objectAtIndex:[kind indexOfSelectedItem]]];
        if ([self write:file]) {
            [path autorelease];
            path = [file copy];
            [self nameWindow];
        }
    }
    [p setAccessoryView:nil];
}

- (void)save:(id)sender
{
    NSString *kind = [[path pathExtension] lowercaseString];
    if (path && [[NSArray arrayWithObjects:@"tiff", @"tif", @"png", @"gif", @"jpg", @"jpeg", nil] containsObject:kind])
        [self write:path];
    else
        [self saveAs:sender];
}

- (void)pageSetup:(id)sender
{
    [[NSPageLayout pageLayout] runModalWithPrintInfo:paper];
}

- (void)print:(id)sender
{
    Sheet *s;
    NSPrintInfo *i;
    NSPrintOperation *o;
    NSWindow *desk; /* a view draws only in a window, on paper too */
    float w, h, k;
    Pic *p;
    [canvas settle];
    p = canvas->pic;
    i = [[paper copy] autorelease];
    if (p->w > p->h)
        [i setOrientation:NSLandscapeOrientation];
    [i setLeftMargin:36];
    [i setRightMargin:36];
    [i setTopMargin:36];
    [i setBottomMargin:36];
    [i setHorizontallyCentered:YES];
    [i setVerticallyCentered:YES];
    w = [i paperSize].width - 74;
    h = [i paperSize].height - 74;
    if ((p->w > p->h) != (w > h)) {
        k = w;
        w = h;
        h = k;
    }
    k = w / p->w < h / p->h ? w / p->w : h / p->h;
    s = [[Sheet alloc] initWithFrame:NSMakeRect(0, 0, floor(p->w * k), floor(p->h * k))];
    s->rep = [repOf(p) retain];
    desk = [[NSWindow alloc] initWithContentRect:[s frame] styleMask:NSBorderlessWindowMask
        backing:NSBackingStoreBuffered defer:YES];
    [desk setReleasedWhenClosed:NO];
    [[desk contentView] addSubview:s];
    o = [NSPrintOperation printOperationWithView:s printInfo:i];
    [o runOperation];
    [s->rep release];
    [s release];
    [desk release];
    [window makeKeyAndOrderFront:self];
}

/* ---- Edit ---- */

- (void)undo:(id)sender
{
    [canvas undo];
}

- (void)redo:(id)sender
{
    [canvas redo];
}

- (void)copy:(id)sender
{
    Pic *p = [canvas copyOfSelection];
    NSPasteboard *b = [NSPasteboard generalPasteboard];
    [b declareTypes:[NSArray arrayWithObject:NSTIFFPboardType] owner:nil];
    [b setData:[repOf(p) TIFFRepresentation] forType:NSTIFFPboardType];
    pic_free(p);
}

- (void)cut:(id)sender
{
    if ([canvas hasSelection]) {
        [self copy:sender];
        [canvas erase];
    }
}

- (void)paste:(id)sender
{
    NSPasteboard *b = [NSPasteboard generalPasteboard];
    if ([canvas isWriting] && [b stringForType:NSStringPboardType])
        [canvas insertText:[b stringForType:NSStringPboardType]];
    else {
        NSImageRep *r = [[[[NSImage alloc] initWithPasteboard:b] autorelease] bestRepresentationForDevice:nil];
        Pic *p = r ? picOf(r) : 0;
        if (p)
            [canvas pastePicture:p];
        else
            NSBeep();
    }
}

- (void)erase:(id)sender
{
    [canvas erase];
}

- (void)selectAll:(id)sender
{
    [canvas selectEverything];
}

/* ---- View and Image ---- */

- (void)zoomIn:(id)sender
{
    [canvas setZoom:canvas->zoom * 2];
}

- (void)zoomOut:(id)sender
{
    [canvas setZoom:canvas->zoom / 2];
}

- (void)zoomNormal:(id)sender
{
    [canvas setZoom:1];
}

- (void)toggleGrid:(id)sender
{
    canvas->grid = !canvas->grid;
    if (canvas->grid && canvas->zoom < 4)
        [canvas setZoom:4];
    [canvas setNeedsDisplay:YES];
}

- (void)toggleSoft:(id)sender
{
    canvas->soft = !canvas->soft;
    [hint setStringValue:canvas->soft ? @"Edges are smooth." : @"Edges are sharp: every pixel is either painted or not."];
    [canvas lookChanged];
}

- (void)endModal:(id)sender
{
    [NSApp stopModalWithCode:[sender tag]];
}

- (void)resize:(id)sender
{
    NSPanel *p = [[NSPanel alloc] initWithContentRect:NSMakeRect(0, 0, 300, 130) styleMask:NSTitledWindowMask
                                              backing:NSBackingStoreBuffered defer:NO];
    NSView *v = [p contentView];
    NSTextField *a, *b;
    NSButton *stretch, *ok;
    int w, h;
    [canvas selectionSize:&w by:&h];
    [p setTitle:[canvas hasSelection] ? @"Size of the Selection" : @"Size of the Picture"];
    label(@"Width:", NSMakeRect(16, 94, 45, 16), v);
    a = field([NSString stringWithFormat:@"%d", w], NSMakeRect(64, 92, 64, 22), nil, NULL, v);
    label(@"Height:", NSMakeRect(150, 94, 45, 16), v);
    b = field([NSString stringWithFormat:@"%d", h], NSMakeRect(200, 92, 64, 22), nil, NULL, v);
    stretch = pushButton(@"Stretch what is there", NSMakeRect(16, 60, 220, 20), nil, NULL, v);
    [stretch setButtonType:NSSwitchButton];
    [stretch setBordered:NO];
    [stretch setState:[canvas hasSelection]];
    [stretch setEnabled:![canvas hasSelection]];
    [pushButton(@"Cancel", NSMakeRect(110, 14, 80, 26), self, @selector(endModal:), v) setTag:0];
    ok = pushButton(@"OK", NSMakeRect(204, 14, 80, 26), self, @selector(endModal:), v);
    [ok setTag:1];
    [ok setKeyEquivalent:@"\r"];
    [a setNextText:b];
    [p center];
    [p makeFirstResponder:a];
    if ([NSApp runModalForWindow:p] == 1) {
        if ([stretch state])
            [canvas stretchTo:[a intValue] by:[b intValue]];
        else
            [canvas resizeTo:[a intValue] by:[b intValue]];
    }
    [p close];
}

- (void)crop:(id)sender
{
    [canvas crop];
}

- (void)turnRight:(id)sender
{
    [canvas turn:90];
}

- (void)turnLeft:(id)sender
{
    [canvas turn:270];
}

- (void)mirror:(id)sender
{
    [canvas mirror:NO];
}

- (void)flip:(id)sender
{
    [canvas mirror:YES];
}

- (void)effect:(id)sender
{
    [canvas effect:(Effect)[sender tag]];
}

- (void)clearAll:(id)sender
{
    [canvas clear];
}

- (void)editColour:(id)sender
{
    NSColorPanel *p = [NSColorPanel sharedColorPanel];
    [p setTarget:nil];
    [p setColor:rgb(canvas->fore)];
    [p setTarget:self];
    [p setAction:@selector(newColour:)];
    [p setContinuous:YES];
    [p orderFront:self];
}

- (void)newColour:(id)sender
{
    canvas->fore = hexOf([sender color]);
    [palette setNeedsDisplay:YES];
    [canvas lookChanged];
}

- (void)about:(id)sender
{
    NSRunAlertPanel(@"HivePaint", @"A paint program for Rhapsody, made for the Kernel Hive museum. Its source is a "
                                  @"ProjectBuilder project: change it and build your own.", @"OK", nil, nil);
}

/* ---- the application ---- */

- (BOOL)validateMenuItem:(NSMenuItem *)i
{
    SEL a = [i action];
    if (a == @selector(undo:))
        return [canvas canUndo];
    if (a == @selector(redo:))
        return [canvas canRedo];
    if (a == @selector(cut:) || a == @selector(erase:) || a == @selector(crop:))
        return [canvas hasSelection];
    return YES;
}

- (BOOL)windowShouldClose:(id)sender
{
    [NSApp terminate:self];
    return NO;
}

- (void)applicationDidFinishLaunching:(NSNotification *)n
{
    [window makeKeyAndOrderFront:self];
    [window makeFirstResponder:canvas];
    [NSApp activateIgnoringOtherApps:YES];
}

- (BOOL)applicationShouldTerminate:(id)sender
{
    return [self mayDiscard];
}

- (BOOL)application:(NSApplication *)a openFile:(NSString *)file
{
    if ([self mayDiscard])
        [self openFile:file];
    return YES;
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
