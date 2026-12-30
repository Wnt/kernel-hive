/* The monitor, the clip library, and the pictures they share with the timeline. */
#import "app.h"
#import <stdlib.h>
#import <string.h>

NSString *timecode(int f)
{
    return [NSString stringWithFormat:@"%02d:%02d:%02d:%02d", f / FPS / 3600, f / FPS / 60 % 60, f / FPS % 60, f % FPS];
}

static NSBitmapImageRep *newRep(int w, int h)
{
    return [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:w pixelsHigh:h bitsPerSample:8
                                              samplesPerPixel:3 hasAlpha:NO isPlanar:NO
                                               colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:w * 3
                                                 bitsPerPixel:24];
}

/* A small picture of the source, cut to fill w*h. Kept: the timeline asks for the same ones again. */
NSBitmapImageRep *thumbnail(int m, int frame, int w, int h)
{
    static struct {
        int m, frame, w, h;
        NSBitmapImageRep *rep;
    } cache[512];
    unsigned int k = ((unsigned int)m * 7919u + (unsigned int)frame * 31u + (unsigned int)w) % 512;
    if (!cache[k].rep || cache[k].m != m || cache[k].frame != frame || cache[k].w != w || cache[k].h != h) {
        const unsigned char *src = media_picture(m, frame);
        Movie *mv;
        unsigned char *d;
        int x, y, sw, sh, ox, oy;
        if (!src)
            return nil;
        mv = media[m].movie;
        sw = mv->w;
        sh = sw * h / w;
        if (sh > mv->h) {
            sh = mv->h;
            sw = sh * w / h;
        }
        ox = (mv->w - sw) / 2;
        oy = (mv->h - sh) / 2;
        [cache[k].rep release];
        cache[k].rep = newRep(w, h);
        cache[k].m = m;
        cache[k].frame = frame;
        cache[k].w = w;
        cache[k].h = h;
        d = [cache[k].rep bitmapData];
        for (y = 0; y < h; y++)
            for (x = 0; x < w; x++, d += 3) { /* mean of four, or the edges crawl */
                const unsigned char *a = src + ((oy + y * sh / h) * mv->w + ox + x * sw / w) * 3;
                const unsigned char *b = src + ((oy + (2 * y + 1) * sh / h / 2) * mv->w + ox + (2 * x + 1) * sw / w / 2) * 3;
                d[0] = (a[0] + b[0]) / 2;
                d[1] = (a[1] + b[1]) / 2;
                d[2] = (a[2] + b[2]) / 2;
            }
    }
    return cache[k].rep;
}

/* A picture in a view whose y runs down. */
void paintFlipped(NSBitmapImageRep *rep, float x, float y)
{
    PSgsave();
    PStranslate(x, y + [rep pixelsHigh]);
    PSscale(1, -1);
    [rep drawAtPoint:NSMakePoint(0, 0)];
    PSgrestore();
}

/* Text drawn white on black in a window that is never shown; its brightness is the coverage. */
const unsigned char *title_mask(const Clip *c)
{
    static struct {
        char text[80];
        int layout;
        unsigned char *mask;
        int used;
    } cache[6];
    static NSWindow *paper;
    static int clock;
    int i, old = 0, x, y;
    NSBitmapImageRep *rep;
    NSString *s;
    NSFont *font;
    NSDictionary *look;
    NSSize size;
    float points;
    for (i = 0; i < 6; i++) {
        if (cache[i].mask && cache[i].layout == c->layout && !strcmp(cache[i].text, c->text)) {
            cache[i].used = ++clock;
            return cache[i].mask;
        }
        if (cache[i].used < cache[old].used)
            old = i;
    }
    if (!paper) {
        paper = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, CW, CH) styleMask:NSBorderlessWindowMask
                                              backing:NSBackingStoreRetained defer:NO];
        [paper setDepthLimit:NSBestDepth(NSCalibratedRGBColorSpace, 8, 24, NO, NULL)];
    }
    if (!cache[old].mask)
        cache[old].mask = (unsigned char *)malloc(CW * CH);
    strcpy(cache[old].text, c->text);
    cache[old].layout = c->layout;
    cache[old].used = ++clock;
    s = [NSString stringWithCString:c->text];
    points = c->layout == FULL ? 44 : 26;
    do {
        font = [NSFont fontWithName:@"Helvetica-Bold" size:points];
        look = [NSDictionary dictionaryWithObjectsAndKeys:font, NSFontAttributeName, [NSColor whiteColor],
                                                          NSForegroundColorAttributeName, nil];
        size = [s sizeWithAttributes:look];
        points -= 2;
    } while (size.width > CW - 40 && points > 10);
    memset(cache[old].mask, 0, CW * CH);
    for (i = 0; i < 2; i++) { /* a new window has 2-bit pixels until something needs more: draw again then */
        [[paper contentView] lockFocus];
        [[NSColor blackColor] set];
        NSRectFill(NSMakeRect(0, 0, CW, CH));
        [s drawAtPoint:c->layout == FULL ? NSMakePoint((CW - size.width) / 2, (CH - size.height) / 2)
                                         : NSMakePoint(28, 26)
            withAttributes:look];
        rep = [[NSBitmapImageRep alloc] initWithFocusedViewRect:NSMakeRect(0, 0, CW, CH)];
        [[paper contentView] unlockFocus];
        if (!rep || [rep bitsPerSample] >= 8 || i)
            break;
        [rep release];
    }
    if (rep && [rep pixelsWide] >= CW && [rep pixelsHigh] >= CH) {
        /* The first sample of a pixel is enough: the text is white. */
        int bps = [rep bitsPerSample], bpp = [rep bitsPerPixel], row = [rep bytesPerRow];
        const unsigned char *d = [rep bitmapData];
        if ([rep isPlanar])
            bpp = bps;
        for (y = 0; y < CH; y++)
            for (x = 0; x < CW; x++) {
                int at = x * bpp, v = d[y * row + at / 8];
                if (bps < 8)
                    v = (v >> (8 - bps - at % 8) & ((1 << bps) - 1)) * 255 / ((1 << bps) - 1);
                cache[old].mask[y * CW + x] = (unsigned char)(v < 12 ? 0 : v);
            }
    }
    [rep release];
    return cache[old].mask;
}

/* ---- monitor ---- */

@implementation Monitor

- (id)initWithFrame:(NSRect)r
{
    [super initWithFrame:r];
    small = (unsigned char *)malloc(CW * CH * 3);
    return self;
}

- (BOOL)isOpaque
{
    return YES;
}

- (BOOL)acceptsFirstMouse:(NSEvent *)e
{
    return YES;
}

/* Everything that depends on the view's size. */
- (void)fit
{
    int x;
    NSSize s = [self bounds].size;
    if (rep && w == (int)s.width && h == (int)s.height)
        return;
    w = (int)s.width;
    h = (int)s.height;
    [rep release];
    rep = newRep(w, h);
    column = (int *)realloc(column, w * sizeof(int));
    for (x = 0; x < w; x++)
        column[x] = w == CW ? x << 8 : x * ((CW - 1) << 8) / (w - 1);
    line[0] = (unsigned char *)realloc(line[0], w * 3);
    line[1] = (unsigned char *)realloc(line[1], w * 3);
}

- (void)widen:(int)y into:(unsigned char *)d
{
    const unsigned char *row = small + y * CW * 3;
    const int *c = column, *end = column + w;
    for (; c < end; c++, d += 3) {
        const unsigned char *s = row + (*c >> 8) * 3;
        int part = *c & 255;
        if (part) {
            d[0] = (unsigned char)(s[0] + ((s[3] - s[0]) * part >> 8));
            d[1] = (unsigned char)(s[1] + ((s[4] - s[1]) * part >> 8));
            d[2] = (unsigned char)(s[2] + ((s[5] - s[2]) * part >> 8));
        } else {
            d[0] = s[0];
            d[1] = s[1];
            d[2] = s[2];
        }
    }
}

- (void)render
{
    int y, x, have = -1, row;
    unsigned char *d;
    [self fit];
    d = [rep bitmapData];
    row = w * 3;
    if (w == CW && h == CH) {
        edit_picture(app->shown, [app frame], d);
        return;
    }
    edit_picture(app->shown, [app frame], small);
    for (y = 0; y < h; y++, d += row) {
        int at = h == CH ? y << 8 : y * ((CH - 1) << 8) / (h - 1), part = at & 255, top = at >> 8;
        const unsigned char *a, *b;
        if (top != have) { /* line[0] is source row top, line[1] the one below it */
            unsigned char *t = line[0];
            line[0] = line[1];
            line[1] = t;
            if (top != have + 1 || have < 0)
                [self widen:top into:line[0]];
            if (top < CH - 1)
                [self widen:top + 1 into:line[1]];
            have = top;
        }
        a = line[0];
        b = line[1];
        if (part < 32)
            memcpy(d, a, row);
        else if (part >= 224)
            memcpy(d, b, row);
        else if (part >= 96 && part < 160)
            for (x = 0; x < row; x++)
                d[x] = (unsigned char)((a[x] + b[x]) >> 1);
        else
            for (x = 0; x < row; x++)
                d[x] = (unsigned char)(a[x] + ((b[x] - a[x]) * part >> 8));
    }
}

- (void)drawRect:(NSRect)r
{
    [self render];
    [rep drawAtPoint:NSMakePoint(0, 0)];
}

- (void)show
{
    [self lockFocus];
    [self drawRect:[self bounds]];
    [self unlockFocus];
    [[self window] flushWindow];
}

- (void)mouseDown:(NSEvent *)e
{
    [app togglePlay:self];
}

@end

/* ---- library ---- */

#define CELLW 114
#define CELLH 84

@implementation Library

- (id)initWithFrame:(NSRect)r
{
    [super initWithFrame:r];
    selected = -1;
    return self;
}

- (BOOL)isFlipped
{
    return YES;
}

- (BOOL)isOpaque
{
    return YES;
}

- (BOOL)acceptsFirstMouse:(NSEvent *)e
{
    return YES;
}

- (int)columns
{
    int n = (int)([self bounds].size.width - 6) / CELLW;
    return n < 1 ? 1 : n;
}

- (NSRect)cell:(int)i
{
    int n = [self columns];
    return NSMakeRect(6 + i % n * CELLW, 6 + i / n * CELLH, CELLW - 6, CELLH - 6);
}

- (void)resize
{
    NSSize s = [[self superview] bounds].size;
    float need = 12 + (app->itemCount + [self columns] - 1) / [self columns] * CELLH;
    [self setFrameSize:NSMakeSize(s.width, need > s.height ? need : s.height)];
    [self setNeedsDisplay:YES];
}

- (void)drawRect:(NSRect)r
{
    int i;
    NSFont *f = [NSFont systemFontOfSize:9];
    NSDictionary *dark = [NSDictionary dictionaryWithObjectsAndKeys:f, NSFontAttributeName, [NSColor blackColor],
                                                                    NSForegroundColorAttributeName, nil];
    NSDictionary *light = [NSDictionary dictionaryWithObjectsAndKeys:f, NSFontAttributeName, [NSColor whiteColor],
                                                                     NSForegroundColorAttributeName, nil];
    [[NSColor colorWithDeviceWhite:0.93 alpha:1] set];
    NSRectFill(r);
    for (i = 0; i < app->itemCount; i++) {
        NSRect c = [self cell:i];
        Item *it = &app->items[i];
        NSBitmapImageRep *t;
        NSString *s = [NSString stringWithCString:it->name];
        if (!NSIntersectsRect(c, r))
            continue;
        if (i == selected) {
            [[NSColor colorWithDeviceRed:0.2 green:0.2 blue:0.6 alpha:1] set];
            NSRectFill(c);
        }
        [[NSColor blackColor] set];
        NSRectFill(NSMakeRect(c.origin.x + 5, c.origin.y + 3, 98, 56));
        t = thumbnail(it->media, it->in + it->len / 3, 96, 54);
        if (t)
            paintFlipped(t, c.origin.x + 6, c.origin.y + 4);
        else { /* sound alone: its shape */
            const unsigned char *peaks = media_peaks(it->media);
            int x;
            [[NSColor colorWithDeviceRed:0.5 green:0.83 blue:0.63 alpha:1] set];
            for (x = 0; peaks && x < 96; x += 2) {
                int h = peaks[it->in + it->len * x / 96] * 50 / 255 + 1;
                NSRectFill(NSMakeRect(c.origin.x + 6 + x, c.origin.y + 31 - h / 2, 1, h));
            }
        }
        [s drawInRect:NSMakeRect(c.origin.x + 4, c.origin.y + 61, c.size.width - 36, 14)
            withAttributes:i == selected ? light : dark];
        s = [NSString stringWithFormat:@"%d:%02d", it->len / FPS / 60, it->len / FPS % 60];
        [s drawAtPoint:NSMakePoint(NSMaxX(c) - 5 - [s sizeWithAttributes:dark].width, c.origin.y + 61)
            withAttributes:i == selected ? light : dark];
    }
}

- (void)mouseDown:(NSEvent *)e
{
    NSPoint p = [self convertPoint:[e locationInWindow] fromView:nil], q = [e locationInWindow];
    Timeline *tl = app->timeline;
    NSWindow *flying = nil;
    int i;
    for (i = 0; i < app->itemCount && !NSPointInRect(p, [self cell:i]); i++)
        ;
    selected = i < app->itemCount ? i : -1;
    [self setNeedsDisplay:YES];
    [self displayIfNeeded];
    if (selected < 0)
        return;
    if ([e clickCount] == 2) {
        [app appendItem:i];
        return;
    }
    for (;;) {
        NSPoint w, t, s;
        e = [[self window] nextEventMatchingMask:NSLeftMouseUpMask | NSLeftMouseDraggedMask];
        w = [e locationInWindow];
        if (!flying && fabs(w.x - q.x) + fabs(w.y - q.y) > 5) {
            NSBitmapImageRep *pic = thumbnail(app->items[i].media, app->items[i].in + app->items[i].len / 3, 96, 54);
            flying = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, 96, 54) styleMask:NSBorderlessWindowMask
                                                   backing:NSBackingStoreBuffered defer:NO];
            [flying setLevel:NSPopUpMenuWindowLevel];
            [[flying contentView] lockFocus];
            [[NSColor blackColor] set];
            NSRectFill(NSMakeRect(0, 0, 96, 54));
            [pic drawAtPoint:NSMakePoint(0, 0)];
            [[flying contentView] unlockFocus];
        }
        s = [[self window] convertBaseToScreen:w];
        t = [tl convertPoint:w fromView:nil];
        if (flying) {
            [flying setFrameOrigin:NSMakePoint(s.x - 20, s.y - 60)];
            [flying orderFront:nil];
        }
        tl->ghostLen = 0;
        if (flying && NSPointInRect(t, [tl visibleRect]) && [tl trackAt:t.y] >= 0) {
            tl->ghostTrack = [tl trackAt:t.y];
            tl->ghostLen = app->items[i].len;
            tl->ghostStart = [app snapped:[tl frameAt:t.x] except:-1];
        }
        if ([e type] == NSLeftMouseUp)
            break;
        if (flying)
            [tl display];
    }
    [flying close];
    if (tl->ghostLen) {
        tl->ghostLen = 0;
        [app insertItem:i at:tl->ghostStart track:tl->ghostTrack];
    } else {
        [tl setNeedsDisplay:YES];
        if (!flying)
            [app showItem:i];
    }
}

@end
