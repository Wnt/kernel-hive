#import "art.h"
#import "kit.h"
#import "faces.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NOTE "%%HiveWordArt: "
#define WIDEST 468. /* between the margins of a Letter page */
#define TALLEST 620.

@implementation WordArt

- init
{
    [super init];
    text = [@"Your Text Here" retain];
    size = 48;
    [self takeStyle:0];
    return self;
}

- (void)dealloc
{
    [text release];
    [super dealloc];
}

- (void)setText:(NSString *)t
{
    [text autorelease];
    text = [t length] ? [t copy] : [@" " retain];
}

- (void)takeStyle:(int)i
{
    const Style *s = art_styles + i;
    face = faceNamed([NSString stringWithCString:s->face]);
    bold = s->bold;
    italic = s->italic;
    art = s->art;
}

- (void)draw:(Drawing *)d
{
    Shape line;
    float slant, x0, y0, x1, y1;
    Font *f = faceFont(face, bold, italic, &slant);
    shape_init(&line);
    faceLine(f, slant, text, size, 0, 0, 0, &line);
    shape_bounds(&line, &x0, &y0, &x1, &y1);
    if (x1 <= x0) /* only spaces */
        shape_rect(&line, 0, 0, size / 2, 1);
    drawing_make(d, &line, &art);
    shape_free(&line);
}

- (NSData *)eps
{
    NSMutableString *note = [NSMutableString stringWithCString:NOTE];
    NSMutableString *name = [NSMutableString stringWithString:[faceNames() objectAtIndex:face]];
    NSData *data;
    Drawing d;
    char *s;
    int i, n = [text length];
    for (i = 0; i < (int)[name length]; i++)
        if ([name characterAtIndex:i] == ' ')
            [name replaceCharactersInRange:NSMakeRange(i, 1) withString:@"_"];
    [note appendFormat:@"%@ %d %d %d %d %d %d %d %d %d %d %d %d %d %d ", name, bold, italic, (int)size, art.shape, art.bend,
                       art.fill, art.c1, art.c2, art.edge, art.edge_colour, art.shadow, art.shadow_colour, art.depth, art.side];
    for (i = 0; i < n; i++)
        [note appendFormat:@"%04x", [text characterAtIndex:i]];
    [self draw:&d];
    s = drawing_eps(&d, &art, [note cString]);
    data = [NSData dataWithBytes:s length:strlen(s)];
    free(s);
    drawing_free(&d);
    return data;
}

- (BOOL)readFrom:(NSData *)eps
{
    char head[2048], name[64], letters[1024], *s;
    int n = [eps length], b, i, points, k;
    unichar u[256];
    unsigned one;
    NSString *t;
    n = n < (int)sizeof head ? n : (int)sizeof head - 1;
    [eps getBytes:head length:n];
    head[n] = 0;
    if (strncmp(head, "%!PS", 4) || !(s = strstr(head, NOTE)))
        return NO;
    if (sscanf(s + strlen(NOTE), "%63s %d %d %d %d %d %d %d %d %d %d %d %d %d %d %1023s", name, &b, &i, &points, &art.shape,
               &art.bend, &art.fill, &art.c1, &art.c2, &art.edge, &art.edge_colour, &art.shadow, &art.shadow_colour,
               &art.depth, &art.side, letters) != 16)
        return NO;
    for (k = 0; name[k]; k++)
        if (name[k] == '_')
            name[k] = ' ';
    face = faceNamed([NSString stringWithCString:name]);
    bold = b != 0;
    italic = i != 0;
    size = points < 8 ? 8 : points > 400 ? 400 : points;
    if (art.edge < 0 || art.edge > 80) art.edge = 0;
    if (art.depth < 0 || art.depth > 60) art.depth = 0;
    if (art.bend < 0 || art.bend > 150) art.bend = 100;
    for (k = 0; k < 255 && strlen(letters) >= (unsigned)(4 * k + 4); k++) {
        char four[5];
        strncpy(four, letters + 4 * k, 4);
        four[4] = 0;
        if (sscanf(four, "%x", &one) != 1)
            break;
        u[k] = one;
    }
    t = [NSString stringWithCharacters:u length:k];
    [self setText:t];
    return YES;
}

- (NSBitmapImageRep *)pictureWithin:(NSSize)most size:(NSSize *)points
{
    Drawing d;
    NSBitmapImageRep *r;
    float k = 1;
    int w, h;
    [self draw:&d];
    if (points)
        *points = NSMakeSize(d.w, d.h);
    if (d.w > most.width)
        k = most.width / d.w;
    if (d.h * k > most.height)
        k = most.height / d.h;
    w = d.w * k < 1 ? 1 : d.w * k;
    h = d.h * k < 1 ? 1 : d.h * k;
    r = newPicture(w, h);
    memset([r bitmapData], 255, [r bytesPerRow] * h);
    drawing_paint(&d, &art, [r bitmapData], w, h, [r bytesPerRow]);
    drawing_free(&d);
    return [r autorelease];
}

@end

/* ---- in the text ---- */

static float scaleIn(NSString *name)
{
    NSRange r = [name rangeOfString:@"@" options:NSBackwardsSearch];
    int percent = r.length ? [[name substringFromIndex:r.location + 1] intValue] : 0;
    return percent < 5 || percent > 800 ? 1 : percent / 100.;
}

static NSString *nameOf(NSTextAttachment *a)
{
    NSFileWrapper *f = [a fileWrapper];
    return [f preferredFilename] ? [f preferredFilename] : [f filename] ? [f filename] : @"";
}

@implementation Piece

+ (Piece *)pieceFor:(NSTextAttachment *)a
{
    Piece *p;
    NSFileWrapper *f = [a fileWrapper];
    NSData *d;
    float k;
    if ([[a attachmentCell] isKindOfClass:self])
        return [a attachmentCell];
    if (![f isRegularFile] || !(d = [f regularFileContents]) || ![d length])
        return nil;
    p = [[[self alloc] init] autorelease];
    p->word = [[WordArt alloc] init];
    if ([p->word readFrom:d]) {
        p->onScreen = [[p->word pictureWithin:NSMakeSize(WIDEST, TALLEST) size:&p->size] retain];
        p->rep = [[NSEPSImageRep imageRepWithData:d] retain];
        k = 1;
    } else {
        Class c = [NSImageRep imageRepClassForData:d];
        [p->word release];
        p->word = nil;
        p->rep = [[c imageRepWithData:d] retain];
        if (!p->rep)
            return nil;
        p->size = [p->rep size];
        k = scaleIn(nameOf(a));
    }
    p->size.width *= k;
    p->size.height *= k;
    k = 1;
    if (p->size.width > WIDEST)
        k = WIDEST / p->size.width;
    if (p->size.height * k > TALLEST)
        k = TALLEST / p->size.height;
    p->size.width = floor(p->size.width * k);
    p->size.height = floor(p->size.height * k);
    [a setAttachmentCell:p];
    return p;
}

- (void)dealloc
{
    [word release];
    [rep release];
    [onScreen release];
    [super dealloc];
}

- (NSSize)cellSize
{
    return size;
}

- (NSPoint)cellBaselineOffset
{
    return NSMakePoint(0, 0);
}

- (void)drawWithFrame:(NSRect)r inView:(NSView *)v
{
    NSImageRep *i = onScreen && [[NSGraphicsContext currentContext] isDrawingToScreen] ? (NSImageRep *)onScreen : rep;
    PSgsave();
    if ([v isFlipped]) {
        PStranslate(r.origin.x, r.origin.y + size.height);
        PSscale(1, -1);
    } else
        PStranslate(r.origin.x, r.origin.y);
    [i drawInRect:NSMakeRect(0, 0, size.width, size.height)];
    PSgrestore();
}

- (void)highlight:(BOOL)on withFrame:(NSRect)r inView:(NSView *)v
{
    [self drawWithFrame:r inView:v];
    if (on) {
        [rgb(0x3050c0) set];
        NSFrameRectWithWidth(NSMakeRect(r.origin.x, r.origin.y, size.width, size.height), 2);
    }
}

- (BOOL)wantsToTrackMouse
{
    return YES;
}

@end

NSAttributedString *attached(NSData *contents, NSString *name)
{
    NSFileWrapper *f = [[[NSFileWrapper alloc] initRegularFileWithContents:contents] autorelease];
    NSTextAttachment *a;
    [f setPreferredFilename:name];
    a = [[[NSTextAttachment alloc] initWithFileWrapper:f] autorelease];
    [Piece pieceFor:a];
    return [NSAttributedString attributedStringWithAttachment:a];
}

NSAttributedString *resized(NSTextAttachment *a, float by)
{
    Piece *p = [Piece pieceFor:a];
    NSString *name = nameOf(a), *kind = [name pathExtension];
    NSRange r;
    int percent;
    if (!p)
        return nil;
    if (p->word) {
        WordArt *w = [[[WordArt alloc] init] autorelease];
        [w readFrom:[[a fileWrapper] regularFileContents]];
        w->size = floor(w->size * by + .5);
        w->size = w->size < 8 ? 8 : w->size > 400 ? 400 : w->size;
        return attached([w eps], name);
    }
    percent = p->size.width / [p->rep size].width * by * 100 + .5;
    percent = percent < 5 ? 5 : percent > 800 ? 800 : percent;
    name = [name stringByDeletingPathExtension];
    r = [name rangeOfString:@"@" options:NSBackwardsSearch];
    if (r.length)
        name = [name substringToIndex:r.location];
    return attached([[a fileWrapper] regularFileContents], [NSString stringWithFormat:@"%@@%d.%@", name, percent, kind]);
}
