/* The canvas: the picture on the screen, the tools, the selection and the text being written. */
#import "canvas.h"
#import <math.h>
#import <stdlib.h>
#import <string.h>

#define EDGE_ROOM 4 /* around the picture, on the left and above */
#define HANDLE 7    /* the squares that the picture's or the selection's size is pulled from */
#define DESK_GREY 0x939393

int lineWidth(Tool t, int size)
{
    static const int line[SIZES] = {1, 2, 4, 8, 14}, brush[SIZES] = {3, 6, 12, 22, 40}, eraser[SIZES] = {6, 12, 20, 36, 60};
    return t == PENCIL ? 1 : t == ERASER ? eraser[size] : t == BRUSH || t == SPRAY ? brush[size] : line[size];
}

@interface Canvas (Inside)
- (void)dropEverything;
- (void)endText;
- (void)textChanged;
- (void)joinFrom:(Pt)p to:(Pt)q width:(int)width;
@end

@implementation Canvas

- (id)initWithFrame:(NSRect)r
{
    [super initWithFrame:r];
    zoom = 1;
    fore = 0;
    back = 0xffffff;
    size = 1;
    tool = lastTool = PENCIL;
    soft = YES;
    points = 48;
    return self;
}

- (BOOL)isFlipped
{
    return YES;
}

- (BOOL)acceptsFirstResponder
{
    return YES;
}

- (BOOL)isOpaque
{
    return YES;
}

/* ---- the picture's place in the view ---- */

- (void)fitFrame
{
    [self setFrameSize:NSMakeSize(pic->w * zoom + EDGE_ROOM + 40, pic->h * zoom + EDGE_ROOM + 40)];
    [self setNeedsDisplay:YES];
}

- (NSRect)rectOf:(Box)b
{
    return NSMakeRect(EDGE_ROOM + b.x0 * zoom, EDGE_ROOM + b.y0 * zoom, (b.x1 - b.x0) * zoom, (b.y1 - b.y0) * zoom);
}

- (void)refresh:(Box)b
{
    if (b.x1 > b.x0)
        [self setNeedsDisplayInRect:NSInsetRect([self rectOf:b], -HANDLE, -HANDLE)];
}

- (void)refreshPainted
{
    [self refresh:paint.fresh];
    box_clear(&paint.fresh);
}

- (Box)selectionBox
{
    Box b;
    b.x0 = left;
    b.y0 = top;
    b.x1 = left + wide;
    b.y1 = top + high;
    return b;
}

- (void)setPicture:(Pic *)p
{
    Pic *old = pic;
    [self dropEverything];
    pic = p;
    pic_free(old);
    while (undos)
        pic_free(undo[--undos].pic);
    while (redos)
        pic_free(redo[--redos].pic);
    edited = NO;
    [self fitFrame];
    [self scrollPoint:NSMakePoint(0, 0)];
    [owner canvasChanged:self];
}

/* ---- Undo ---- */

static void push(Step *list, int *n, Step s)
{
    int i, bytes = s.pic->w * s.pic->h * 3, first;
    for (i = *n - 1; i >= 0; i--) {
        bytes += list[i].pic->w * list[i].pic->h * 3;
        if (bytes > STEP_BYTES || *n - i >= STEPS)
            break;
    }
    first = i + 1; /* the ones before it are forgotten */
    for (i = 0; i < first; i++)
        pic_free(list[i].pic);
    memmove(list, list + first, (*n - first) * sizeof(Step));
    *n -= first;
    list[(*n)++] = s;
}

- (void)remember:(Pic *)old box:(Box)b
{
    Step s;
    while (redos)
        pic_free(redo[--redos].pic);
    s.whole = old->w != pic->w || old->h != pic->h;
    if (s.whole) {
        s.x = s.y = 0;
        s.pic = pic_part(old, 0, 0, old->w, old->h, 0);
    } else {
        box_clip(&b, pic->w, pic->h);
        if (b.x1 <= b.x0 || b.y1 <= b.y0)
            return;
        s.x = b.x0;
        s.y = b.y0;
        s.pic = pic_part(old, b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0, 0);
    }
    push(undo, &undos, s);
    edited = YES;
    [owner canvasChanged:self];
}

- (void)go:(Step *)from count:(int *)n to:(Step *)to count:(int *)m
{
    Step s, r;
    if (!*n)
        return;
    s = from[--*n];
    r = s;
    if (s.whole) {
        r.pic = pic;
        pic = s.pic;
        push(to, m, r);
        [self fitFrame];
    } else {
        Box b;
        r.pic = pic_part(pic, s.x, s.y, s.pic->w, s.pic->h, 0);
        pic_put(pic, s.pic, s.x, s.y);
        b.x0 = s.x;
        b.y0 = s.y;
        b.x1 = s.x + s.pic->w;
        b.y1 = s.y + s.pic->h;
        pic_free(s.pic);
        push(to, m, r);
        [self refresh:b];
    }
    edited = YES;
    [owner canvasChanged:self];
}

- (BOOL)canUndo
{
    return undos || floating || painting || text;
}

- (BOOL)canRedo
{
    return redos && !floating && !painting && !text;
}

- (void)undo
{
    if (painting || text || floating)
        [self dropEverything]; /* the unfinished thing goes first */
    else {
        [self dropEverything];
        [self go:undo count:&undos to:redo count:&redos];
    }
}

- (void)redo
{
    if (![self canRedo])
        return;
    [self dropEverything];
    [self go:redo count:&redos to:undo count:&undos];
}

/* ---- the selection ---- */

- (void)forgetSelection
{
    if (selected)
        [self refresh:[self selectionBox]];
    if (piece != whole)
        pic_free(whole);
    if (mask != wholeMask)
        free(wholeMask);
    pic_free(piece);
    free(mask);
    pic_free(before);
    piece = whole = before = 0;
    mask = wholeMask = 0;
    selected = floating = NO;
}

/* Forgets what is unfinished, as if it had not been begun. */
- (void)dropEverything
{
    if (painting) {
        paint_back(&paint);
        [self refreshPainted];
        paint_end(&paint);
        painting = NO;
    }
    if (text) {
        [self endText];
        [self setNeedsDisplay:YES];
    }
    if (floating) {
        pic_put(pic, before, 0, 0);
        [self setNeedsDisplay:YES];
    }
    if (selected) {
        [self forgetSelection];
        [owner canvasChanged:self];
    }
}

- (void)putDown /* the loose selection becomes a part of the picture where it is */
{
    if (floating) {
        Box b = [self selectionBox];
        Pic *old = before;
        int x, y;
        pic_lay(pic, piece, mask, left, top, seeThrough ? back : -1);
        /* what changed: the place it came from and the place it is in */
        box_clip(&b, pic->w, pic->h);
        for (y = 0; y < pic->h; y++) {
            int w3 = pic->w * 3;
            if (!memcmp(pic->p + y * w3, old->p + y * w3, w3))
                continue;
            for (x = 0; !memcmp(pic->p + y * w3 + 3 * x, old->p + y * w3 + 3 * x, 3); x++)
                ;
            box_add(&b, x, y, x + 1, y + 1);
            for (x = pic->w - 1; !memcmp(pic->p + y * w3 + 3 * x, old->p + y * w3 + 3 * x, 3); x--)
                ;
            box_add(&b, x, y, x + 1, y + 1);
        }
        before = 0;
        [self remember:old box:b];
        pic_free(old);
    }
    if (selected) {
        [self forgetSelection];
        [owner canvasChanged:self];
    }
}

- (void)select:(Box)b mask:(unsigned char *)m /* takes the mask */
{
    selected = YES;
    floating = NO;
    left = b.x0;
    top = b.y0;
    wide = b.x1 - b.x0;
    high = b.y1 - b.y0;
    piece = whole = pic_part(pic, left, top, wide, high, back);
    mask = wholeMask = m;
    [self refresh:b];
    [owner canvasChanged:self];
}

/* Takes the selected pixels out of the picture; the background colour comes in their place. */
- (void)lift:(BOOL)leaveCopy
{
    Pic *hole;
    if (floating) {
        if (leaveCopy)
            pic_lay(pic, piece, mask, left, top, seeThrough ? back : -1);
        return;
    }
    before = pic_part(pic, 0, 0, pic->w, pic->h, 0);
    floating = YES;
    if (leaveCopy)
        return;
    hole = pic_new(wide, high, back);
    pic_lay(pic, hole, mask, left, top, -1);
    pic_free(hole);
}

- (void)setPiece:(Pic *)p mask:(unsigned char *)m
{
    [self refresh:[self selectionBox]];
    if (piece != whole)
        pic_free(piece);
    if (mask != wholeMask)
        free(mask);
    piece = p;
    mask = m;
    wide = p->w;
    high = p->h;
    [self refresh:[self selectionBox]];
}

- (void)setWhole:(Pic *)p mask:(unsigned char *)m
{
    [self refresh:[self selectionBox]];
    if (piece != whole)
        pic_free(whole);
    if (mask != wholeMask)
        free(wholeMask);
    pic_free(piece);
    free(mask);
    piece = whole = p;
    mask = wholeMask = m;
    wide = p->w;
    high = p->h;
    [self refresh:[self selectionBox]];
}

/* Handle 0 to 7: left to right, top to bottom, without the middle. */
static void handleAt(int i, float *u, float *v)
{
    int k = i < 4 ? i : i + 1;
    *u = k % 3 * .5;
    *v = k / 3 * .5;
}

- (NSRect)handle:(int)i of:(NSRect)r
{
    float u, v;
    handleAt(i, &u, &v);
    return NSMakeRect(floor(r.origin.x + r.size.width * u - HANDLE / 2.0 + .5),
                      floor(r.origin.y + r.size.height * v - HANDLE / 2.0 + .5), HANDLE, HANDLE);
}

- (void)selectEverything
{
    Box b;
    [self settle];
    b.x0 = b.y0 = 0;
    b.x1 = pic->w;
    b.y1 = pic->h;
    if (tool != SELECT && tool != LASSO) {
        [self setTool:SELECT];
        [owner canvasChoseTool:self];
    }
    [self select:b mask:0];
}

- (BOOL)hasSelection
{
    return selected;
}

- (void)selectionSize:(int *)w by:(int *)h
{
    *w = selected ? wide : pic->w;
    *h = selected ? high : pic->h;
}

- (void)erase
{
    if (!selected)
        return;
    if (!floating)
        [self lift:NO];
    /* nothing is laid down: only the hole stays */
    {
        Pic *old = before;
        Box all;
        before = 0;
        all.x0 = all.y0 = 0;
        all.x1 = pic->w;
        all.y1 = pic->h;
        [self forgetSelection];
        [self remember:old box:all];
        pic_free(old);
    }
    [self setNeedsDisplay:YES];
}

- (void)pastePicture:(Pic *)p
{
    NSRect v = [self visibleRect];
    [self settle];
    if (p->w > pic->w || p->h > pic->h)
        [self resizeTo:p->w > pic->w ? p->w : pic->w by:p->h > pic->h ? p->h : pic->h];
    [self setTool:SELECT];
    [owner canvasChoseTool:self];
    before = pic_part(pic, 0, 0, pic->w, pic->h, 0);
    selected = floating = YES;
    piece = whole = p;
    wide = p->w;
    high = p->h;
    left = v.origin.x > EDGE_ROOM ? (int)(v.origin.x / zoom) : 0;
    top = v.origin.y > EDGE_ROOM ? (int)(v.origin.y / zoom) : 0;
    if (left + wide > pic->w)
        left = pic->w - wide;
    if (top + high > pic->h)
        top = pic->h - high;
    [self refresh:[self selectionBox]];
    [owner canvasChanged:self];
}

- (Pic *)copyOfSelection
{
    Pic *o;
    if (!selected) {
        [self settle];
        return pic_part(pic, 0, 0, pic->w, pic->h, 0);
    }
    o = pic_new(wide, high, back);
    pic_lay(o, piece, mask, 0, 0, -1);
    return o;
}

/* ---- the whole picture or the selection ---- */

- (void)replaceBy:(Pic *)p
{
    Pic *old = pic;
    Box all;
    pic = p;
    all.x0 = all.y0 = 0;
    all.x1 = p->w;
    all.y1 = p->h;
    [self remember:old box:all];
    pic_free(old);
    [self fitFrame];
}

- (void)turn:(int)degrees
{
    if (selected) {
        int x = left + wide / 2, y = top + high / 2;
        [self lift:NO];
        [self setWhole:pic_turned(piece, degrees) mask:mask_changed(mask, wide, high, degrees, 0, 0)];
        [self refresh:[self selectionBox]];
        left = x - wide / 2;
        top = y - high / 2;
        [self refresh:[self selectionBox]];
    } else {
        [self settle];
        [self replaceBy:pic_turned(pic, degrees)];
    }
}

- (void)mirror:(BOOL)upsideDown
{
    if (selected) {
        [self lift:NO];
        [self setWhole:pic_mirrored(piece, upsideDown) mask:mask_changed(mask, wide, high, 0, !upsideDown, upsideDown)];
    } else {
        [self settle];
        [self replaceBy:pic_mirrored(pic, upsideDown)];
    }
}

- (void)stretchTo:(int)w by:(int)h
{
    w = w < 1 ? 1 : w > LARGEST ? LARGEST : w;
    h = h < 1 ? 1 : h > LARGEST ? LARGEST : h;
    if (selected) {
        [self lift:NO];
        [self setPiece:pic_sized(whole, w, h, soft) mask:mask_sized(wholeMask, whole->w, whole->h, w, h)];
    } else {
        [self settle];
        [self replaceBy:pic_sized(pic, w, h, soft)];
    }
}

- (void)resizeTo:(int)w by:(int)h
{
    [self settle];
    w = w < 1 ? 1 : w > LARGEST ? LARGEST : w;
    h = h < 1 ? 1 : h > LARGEST ? LARGEST : h;
    if (w != pic->w || h != pic->h)
        [self replaceBy:pic_part(pic, 0, 0, w, h, back)];
}

- (void)crop
{
    if (selected) {
        Pic *p = [self copyOfSelection];
        [self putDown];
        [self replaceBy:p];
    }
}

- (void)effect:(Effect)e
{
    if (selected) {
        Pic *p = pic_part(piece, 0, 0, wide, high, 0);
        unsigned char *m = mask_sized(mask, wide, high, wide, high);
        [self lift:NO];
        pic_effect(p, e);
        [self setWhole:p mask:m];
    } else {
        Pic *p;
        [self settle];
        p = pic_part(pic, 0, 0, pic->w, pic->h, 0);
        pic_effect(p, e);
        [self replaceBy:p];
    }
}

- (void)clear
{
    [self settle];
    [self replaceBy:pic_new(pic->w, pic->h, back)];
}

/* ---- text ---- */

#define LINES 100

typedef struct {
    int from, len;
    float width;
} Row;

- (float)lineHeight
{
    float slant;
    Font *f = faceFont(face, bold, italic, &slant);
    return f ? ceil((font_ascent(f) + font_descent(f)) * points * 1.05) : points;
}

/* Breaks the text at spaces so that it fits the frame. */
- (int)rows:(Row *)row
{
    float slant, room = frame.x1 - frame.x0;
    Font *f = faceFont(face, bold, italic, &slant);
    int n = [text length], i = 0, rows = 0;
    while (rows < LINES) {
        int from = i, space = -1;
        float w = 0, at_space = 0;
        for (; i < n; i++) {
            int c = [text characterAtIndex:i];
            if (c == '\n')
                break;
            if (c == ' ') {
                space = i;
                at_space = w;
            }
            w += font_letter(f, c, points, 0, 0, 0);
            if (i + 1 < n)
                w += font_kern(f, c, [text characterAtIndex:i + 1], points);
            if (w > room && i > from && c != ' ')
                break;
        }
        row[rows].from = from;
        if (i < n && [text characterAtIndex:i] != '\n') {
            if (space >= 0) {
                i = space + 1;
                w = at_space;
            }
            row[rows].len = i - from;
        } else
            row[rows].len = i++ - from;
        row[rows++].width = w;
        if (i > n)
            break;
    }
    return rows;
}

- (void)shapeText:(Shape *)s
{
    Row row[LINES];
    float slant, high1 = [self lineHeight];
    Font *f = faceFont(face, bold, italic, &slant);
    int i, n = [self rows:row];
    if (!f)
        return;
    for (i = 0; i < n; i++)
        faceLine(f, slant, [text substringWithRange:NSMakeRange(row[i].from, row[i].len)], points, 0, frame.x0,
                 frame.y0 + i * high1 + font_ascent(f) * points * 1.02, s);
}

/* Row and x of a place in the text. */
- (int)rowOf:(int)c x:(float *)x
{
    Row row[LINES];
    float slant;
    Font *f = faceFont(face, bold, italic, &slant);
    int i, n = [self rows:row];
    for (i = 0; i < n - 1 && c >= row[i + 1].from; i++)
        ;
    *x = faceLine(f, 0, [text substringWithRange:NSMakeRange(row[i].from, c - row[i].from)], points, 0, 0, 0, 0);
    return i;
}

- (int)placeInRow:(int)r x:(float)x
{
    Row row[LINES];
    float slant, last = 0;
    Font *f = faceFont(face, bold, italic, &slant);
    int i, n = [self rows:row];
    if (r < 0)
        return 0;
    if (r >= n)
        return [text length];
    for (i = 1; i <= row[r].len; i++) {
        float w = faceLine(f, 0, [text substringWithRange:NSMakeRange(row[r].from, i)], points, 0, 0, 0, 0);
        if (x < (last + w) / 2)
            break;
        last = w;
    }
    i += row[r].from - 1;
    if (r < n - 1 && i == row[r + 1].from) /* the space at the end of a broken row belongs to it */
        i--;
    return i;
}

- (Box)textBox /* with room for letters that reach out of the frame */
{
    Box b = frame;
    b.x0 -= points / 2;
    b.x1 += points / 2;
    b.y0 -= points / 3;
    b.y1 += points / 2;
    return b;
}

- (void)textChanged
{
    Row row[LINES];
    int need;
    [self refresh:[self textBox]];
    need = frame.y0 + (int)([self rows:row] * [self lineHeight]);
    if (frame.y1 < need)
        frame.y1 = need;
    blink = YES;
    [self refresh:[self textBox]];
}

- (void)blinkCaret:(NSTimer *)t
{
    if ([[self window] isKeyWindow] || !blink) {
        blink = !blink;
        [self refresh:frame];
    }
}

- (void)beginText:(Box)b
{
    float h = [self lineHeight];
    if (b.x1 - b.x0 < 24) /* only a click: room to the right edge */
        b.x1 = pic->w - b.x0 > 60 ? pic->w - 4 : b.x0 + 60;
    if (b.y1 - b.y0 < h)
        b.y1 = b.y0 + (int)h;
    frame = b;
    text = [[NSMutableString alloc] init];
    caret = 0;
    blink = YES;
    timer = [[NSTimer scheduledTimerWithTimeInterval:.5 target:self selector:@selector(blinkCaret:) userInfo:nil
                                             repeats:YES] retain];
    [self refresh:[self textBox]];
    [owner canvasChanged:self];
}

- (void)endText
{
    [timer invalidate];
    [timer release];
    timer = nil;
    [text release];
    text = nil;
}

- (void)finishText
{
    if ([text length]) {
        Shape s;
        shape_init(&s);
        [self shapeText:&s];
        paint_begin(&paint, pic);
        paint_shape(&paint, &s, 0, fore, soft);
        shape_free(&s);
        [self refresh:[self textBox]];
        [self endText];
        [self remember:paint.before box:paint.touched];
        paint_end(&paint);
    } else {
        [self refresh:[self textBox]];
        [self endText];
        [owner canvasChanged:self];
    }
}

- (BOOL)isWriting
{
    return text != nil;
}

- (void)insertText:(NSString *)s
{
    if (!text)
        return;
    [text insertString:s atIndex:caret];
    caret += [s length];
    [self textChanged];
}

- (void)textKey:(int)c event:(NSEvent *)e
{
    float x;
    int r, n = [text length];
    switch (c) {
    case 0x7f:
    case 8:
        if (caret) {
            [text deleteCharactersInRange:NSMakeRange(--caret, 1)];
            [self textChanged];
        }
        return;
    case NSDeleteFunctionKey:
        if (caret < n) {
            [text deleteCharactersInRange:NSMakeRange(caret, 1)];
            [self textChanged];
        }
        return;
    case '\r':
    case 3:
        [self insertText:@"\n"];
        return;
    case 27:
        [self finishText];
        return;
    case NSLeftArrowFunctionKey: caret -= caret > 0; break;
    case NSRightArrowFunctionKey: caret += caret < n; break;
    case NSHomeFunctionKey: caret = 0; break;
    case NSEndFunctionKey: caret = n; break;
    case NSUpArrowFunctionKey:
    case NSDownArrowFunctionKey:
        r = [self rowOf:caret x:&x];
        caret = [self placeInRow:r + (c == NSUpArrowFunctionKey ? -1 : 1) x:x];
        break;
    default:
        if (c >= 32 && (c < 0xf700 || c > 0xf8ff))
            [self insertText:[e characters]];
        return;
    }
    [self textChanged];
}

/* ---- drawing ---- */

- (void)drawMarquee:(NSRect)r handles:(BOOL)on
{
    int i, k, n = (int)r.size.width, m = (int)r.size.height;
    NSRect dash[2][4096];
    int count2[2] = {0, 0};
    /* black and white dashes, four pixels each */
    for (i = 0; i < n; i += 4)
        for (k = 0; k < 2; k++) {
            int c = (i / 4 + k) & 1;
            if (count2[c] < 4096)
                dash[c][count2[c]++] = NSMakeRect(r.origin.x + i, k ? NSMaxY(r) - 1 : r.origin.y, n - i < 4 ? n - i : 4, 1);
        }
    for (i = 0; i < m; i += 4)
        for (k = 0; k < 2; k++) {
            int c = (i / 4 + k) & 1;
            if (count2[c] < 4096)
                dash[c][count2[c]++] = NSMakeRect(k ? NSMaxX(r) - 1 : r.origin.x, r.origin.y + i, 1, m - i < 4 ? m - i : 4);
        }
    [[NSColor blackColor] set];
    NSRectFillList(dash[0], count2[0]);
    [[NSColor whiteColor] set];
    NSRectFillList(dash[1], count2[1]);
    for (i = 0; on && i < 8; i++) {
        NSRect h = [self handle:i of:r];
        fill(0x2040a0, h.origin.x, h.origin.y, h.size.width, h.size.height);
        h = NSInsetRect(h, 1, 1);
        fill(0xffffff, h.origin.x, h.origin.y, h.size.width, h.size.height);
    }
}

- (void)drawRect:(NSRect)r
{
    NSRect paper = NSMakeRect(EDGE_ROOM, EDGE_ROOM, pic->w * zoom, pic->h * zoom);
    NSRect in = NSIntersectionRect(r, paper);
    int i;
    if (!NSContainsRect(paper, r)) {
        [rgb(DESK) set];
        NSRectFill(r);
        fill(0x5c606e, NSMaxX(paper), paper.origin.y + 3, 3, paper.size.height);
        fill(0x5c606e, paper.origin.x + 3, NSMaxY(paper), paper.size.width, 3);
    }
    if (!NSIsEmptyRect(in)) {
        int x = (int)floor(in.origin.x) - EDGE_ROOM, y = (int)floor(in.origin.y) - EDGE_ROOM;
        int w = (int)ceil(NSMaxX(in)) - EDGE_ROOM - x, h = (int)ceil(NSMaxY(in)) - EDGE_ROOM - y;
        int sx = x / zoom, sy = y / zoom, sw = (x + w - 1) / zoom - sx + 1, sh = (y + h - 1) / zoom - sy + 1;
        Pic *part = pic_part(pic, sx, sy, sw, sh, DESK_GREY);
        NSBitmapImageRep *rep = newPicture(w, h);
        if (floating)
            pic_lay(part, piece, mask, left - sx, top - sy, seeThrough ? back : -1);
        if (text) {
            Shape s;
            Paint t;
            shape_init(&s);
            [self shapeText:&s];
            for (i = 0; i < s.n; i++) {
                s.p[i].x -= sx;
                s.p[i].y -= sy;
            }
            paint_begin(&t, part);
            paint_shape(&t, &s, 0, fore, soft);
            paint_end(&t);
            shape_free(&s);
        }
        pic_view(part, zoom, x - sx * zoom, y - sy * zoom, w, h, grid, [rep bitmapData]);
        paintFlipped(rep, x + EDGE_ROOM, y + EDGE_ROOM);
        [rep release];
        pic_free(part);
    }
    if (selected)
        [self drawMarquee:[self rectOf:[self selectionBox]] handles:YES];
    if (text) {
        [self drawMarquee:NSInsetRect([self rectOf:frame], -3, -3) handles:NO];
        if (blink) {
            float cx, h = [self lineHeight];
            int row1 = [self rowOf:caret x:&cx];
            fill(0x000000, floor(EDGE_ROOM + (frame.x0 + cx) * zoom), floor(EDGE_ROOM + (frame.y0 + row1 * h) * zoom),
                 zoom > 1 ? 2 : 1, floor(h * zoom));
        }
    }
    if (!selected)
        for (i = 4; i < 8; i++) { /* the picture's own handles: right, below, corner */
            NSRect h = [self handle:i of:NSInsetRect(paper, -HANDLE / 2.0 - 1, -HANDLE / 2.0 - 1)];
            if (i == 5)
                continue;
            fill(0x20283c, h.origin.x, h.origin.y, h.size.width, h.size.height);
            h = NSInsetRect(h, 1, 1);
            fill(0xe8eaf0, h.origin.x, h.origin.y, h.size.width, h.size.height);
        }
}

/* ---- the mouse ---- */

- (Pt)pointOf:(NSEvent *)e
{
    NSPoint p = [self convertPoint:[e locationInWindow] fromView:nil];
    Pt o;
    o.x = (p.x - EDGE_ROOM) / zoom;
    o.y = (p.y - EDGE_ROOM) / zoom;
    return o;
}

/* The next move of the pressed button. NO when the button came up. `wait`: seconds, then *came is NO. */
- (BOOL)follow:(Pt *)p event:(NSEvent **)ev wait:(double)wait came:(BOOL *)came
{
    unsigned m = right ? NSRightMouseUpMask | NSRightMouseDraggedMask : NSLeftMouseUpMask | NSLeftMouseDraggedMask;
    NSEvent *e = [NSApp nextEventMatchingMask:m
                                    untilDate:wait ? [NSDate dateWithTimeIntervalSinceNow:wait] : [NSDate distantFuture]
                                       inMode:NSEventTrackingRunLoopMode dequeue:YES];
    if (came)
        *came = e != nil;
    if (!e)
        return YES;
    if (ev)
        *ev = e;
    *p = [self pointOf:e];
    [owner canvas:self pointsAt:(int)floor(p->x) and:(int)floor(p->y) size:0 by:0];
    return [e type] != NSLeftMouseUp && [e type] != NSRightMouseUp;
}

- (int)colour
{
    return right ? back : fore;
}

/* A line's points are in the middle of pixels when the line is an odd number of pixels wide. */
static Pt centred(Pt p, int width)
{
    p.x = floor(p.x) + (width & 1 ? .5 : 0);
    p.y = floor(p.y) + (width & 1 ? .5 : 0);
    return p;
}

- (void)finishStep
{
    [self refreshPainted];
    [self remember:paint.before box:paint.touched];
    paint_end(&paint);
    painting = NO;
}

- (void)freehand:(Pt)p
{
    int width = lineWidth(tool, size), more = YES;
    paint_begin(&paint, pic);
    do {
        Pt q = p;
        Shape s;
        BOOL waiting;
        shape_init(&s);
        do { /* everything that has happened since the last drawing */
            Pt line[2];
            if (tool == ERASER) {
                int steps = (int)(fabs(q.x - p.x) + fabs(q.y - p.y)) + 1, i;
                for (i = 0; i <= steps; i++)
                    shape_rect(&s, floor(p.x + (q.x - p.x) * i / steps - width / 2),
                               floor(p.y + (q.y - p.y) * i / steps - width / 2), width, width);
            } else if (tool == PENCIL) {
                int steps = (int)(fabs(floor(q.x) - floor(p.x)) > fabs(floor(q.y) - floor(p.y))
                                      ? fabs(floor(q.x) - floor(p.x)) : fabs(floor(q.y) - floor(p.y))), i;
                for (i = 0; i <= steps; i++) {
                    float k = steps ? (float)i / steps : 0;
                    shape_rect(&s, floor(floor(p.x) + (floor(q.x) - floor(p.x)) * k + .5),
                               floor(floor(p.y) + (floor(q.y) - floor(p.y)) * k + .5), 1, 1);
                }
            } else {
                line[0] = p;
                line[1] = q;
                shape_stroke(&s, line, 2, 0, width);
            }
            p = q;
            waiting = more && [NSApp nextEventMatchingMask:NSAnyEventMask untilDate:nil inMode:NSEventTrackingRunLoopMode
                                                   dequeue:NO] != nil;
            if (waiting)
                more = [self follow:&q event:0 wait:.001 came:0];
        } while (waiting);
        paint_shape(&paint, &s, 0, tool == ERASER ? right ? fore : back : [self colour], soft && tool == BRUSH);
        shape_free(&s);
        [self refreshPainted];
        [self displayIfNeeded];
        if (more) {
            more = [self follow:&q event:0 wait:0 came:0];
            if (q.x != p.x || q.y != p.y) {
                /* the loop above starts from the last point */
                Shape t;
                Pt line[2];
                line[0] = p;
                line[1] = q;
                if (tool == BRUSH) {
                    shape_init(&t);
                    shape_stroke(&t, line, 2, 0, width);
                    paint_shape(&paint, &t, 0, [self colour], soft);
                    shape_free(&t);
                    p = q;
                } else
                    [self joinFrom:p to:q width:width];
                p = q;
            }
        }
    } while (more);
    [self finishStep];
}

- (void)joinFrom:(Pt)p to:(Pt)q width:(int)width
{
    float ax = floor(p.x), ay = floor(p.y), bx = floor(q.x), by = floor(q.y);
    int steps = (int)(fabs(bx - ax) > fabs(by - ay) ? fabs(bx - ax) : fabs(by - ay)), i, half = tool == PENCIL ? 0 : width / 2;
    Shape s;
    shape_init(&s);
    for (i = 0; i <= steps; i++) {
        float k = steps ? (float)i / steps : 0;
        shape_rect(&s, floor(ax + (bx - ax) * k + .5) - half, floor(ay + (by - ay) * k + .5) - half, width, width);
    }
    paint_shape(&paint, &s, 0, tool == ERASER ? right ? fore : back : [self colour], 0);
    shape_free(&s);
}

- (void)spray:(Pt)p
{
    int width = lineWidth(tool, size);
    BOOL more = YES;
    paint_begin(&paint, pic);
    while (more) {
        paint_spray(&paint, p.x, p.y, width, 6 + width, [self colour]);
        [self refreshPainted];
        [self displayIfNeeded];
        more = [self follow:&p event:0 wait:.02 came:0];
    }
    [self finishStep];
}

/* Draws the lines and the inside of a closed or open shape in the chosen style. */
- (void)drawOutline:(Shape *)f closed:(BOOL)closed
{
    int width = lineWidth(tool, size), i;
    if (closed && style != OUTLINE)
        paint_shape(&paint, f, tool == POLYGON, style == FILL ? [self colour] : right ? fore : back, soft);
    if (!closed || style != FILL)
        for (i = 0; i < f->contours; i++) {
            int end = i + 1 < f->contours ? f->start[i + 1] : f->n;
            Shape s;
            shape_init(&s);
            shape_stroke(&s, f->p + f->start[i], end - f->start[i], closed, width);
            if (closed && style == OUTLINE_AND_FILL)
                memset(paint.cover, 0, pic->w * pic->h); /* the line goes over the inside */
            if (closed && style == OUTLINE_AND_FILL)
                memcpy(paint.before->p, pic->p, 3 * pic->w * pic->h);
            paint_shape(&paint, &s, 0, [self colour], soft);
            shape_free(&s);
        }
}

- (void)figure:(Pt)p
{
    int width = lineWidth(tool, size);
    Pt a = centred(p, style == FILL ? 2 : width), q = p;
    NSEvent *e = nil;
    BOOL more = YES;
    Pic *clean;
    paint_begin(&paint, pic);
    clean = pic_part(pic, 0, 0, pic->w, pic->h, 0);
    while (more) {
        Pt b;
        Shape s;
        more = [self follow:&q event:&e wait:0 came:0];
        while (more && [NSApp nextEventMatchingMask:NSAnyEventMask untilDate:nil inMode:NSEventTrackingRunLoopMode
                                            dequeue:NO])
            more = [self follow:&q event:&e wait:.001 came:0];
        b = centred(q, style == FILL ? 2 : width);
        if ([e modifierFlags] & NSShiftKeyMask) {
            float dx = b.x - a.x, dy = b.y - a.y, d = fabs(dx) > fabs(dy) ? fabs(dx) : fabs(dy);
            if (tool == LINE || tool == CURVE) {
                if (fabs(dx) > 2 * fabs(dy))
                    b.y = a.y;
                else if (fabs(dy) > 2 * fabs(dx))
                    b.x = a.x;
                else {
                    b.x = a.x + (dx < 0 ? -d : d);
                    b.y = a.y + (dy < 0 ? -d : d);
                }
            } else {
                b.x = a.x + (dx < 0 ? -d : d);
                b.y = a.y + (dy < 0 ? -d : d);
            }
        }
        memcpy(paint.before->p, clean->p, 3 * pic->w * pic->h);
        paint_back(&paint);
        shape_init(&s);
        if (tool == LINE || tool == CURVE) {
            shape_move(&s, a.x, a.y);
            shape_line(&s, b.x, b.y);
        } else if (b.x != a.x && b.y != a.y)
            figure(&s, (Figure)(tool - FIRST_FIGURE), a.x, a.y, b.x, b.y);
        [self drawOutline:&s closed:tool != LINE && tool != CURVE];
        shape_free(&s);
        [self refreshPainted];
        [self displayIfNeeded];
        [owner canvas:self pointsAt:(int)floor(q.x) and:(int)floor(q.y) size:abs((int)(b.x - a.x)) by:abs((int)(b.y - a.y))];
        point[0] = a;
        point[1] = point[2] = b;
        point[3] = b;
    }
    memcpy(paint.before->p, clean->p, 3 * pic->w * pic->h);
    pic_free(clean);
    if (tool == CURVE) { /* two more pulls bend it */
        painting = YES;
        count = 0;
        point[1] = a;
        point[2] = point[3];
        return;
    }
    [self finishStep];
}

- (void)drawCurve
{
    Shape s;
    paint_back(&paint);
    shape_init(&s);
    shape_move(&s, point[0].x, point[0].y);
    shape_curve(&s, point[1], point[2], point[3], .1);
    [self drawOutline:&s closed:NO];
    shape_free(&s);
    [self refreshPainted];
    [self displayIfNeeded];
}

- (void)bend:(Pt)p
{
    BOOL more = YES;
    while (more) {
        if (!count)
            point[1] = point[2] = p; /* the first pull bends the whole line */
        else
            point[2] = p; /* the second its latter half */
        [self drawCurve];
        more = [self follow:&p event:0 wait:0 came:0];
    }
    if (++count == 2)
        [self finishStep];
}

- (void)drawPolygon:(BOOL)closed
{
    Shape s;
    int i;
    Pic *clean = pic_part(paint.before, 0, 0, pic->w, pic->h, 0);
    paint_back(&paint);
    shape_init(&s);
    for (i = 0; i < count; i++)
        if (i)
            shape_line(&s, point[i].x, point[i].y);
        else
            shape_move(&s, point[i].x, point[i].y);
    [self drawOutline:&s closed:closed];
    shape_free(&s);
    memcpy(paint.before->p, clean->p, 3 * pic->w * pic->h);
    pic_free(clean);
    [self refreshPainted];
    [self displayIfNeeded];
}

- (void)polygon:(Pt)p clicks:(int)clicks
{
    int width = lineWidth(tool, size);
    BOOL more = YES;
    p = centred(p, width);
    if (!painting) {
        paint_begin(&paint, pic);
        painting = YES;
        count = 1;
        point[0] = p;
    } else if (clicks > 1 || count == POINTS ||
               (count > 2 && fabs(p.x - point[0].x) * zoom < 6 && fabs(p.y - point[0].y) * zoom < 6)) {
        [self drawPolygon:YES];
        [self finishStep];
        [self follow:&p event:0 wait:0 came:0];
        return;
    }
    count++;
    while (more) {
        point[count - 1] = p;
        [self drawPolygon:NO];
        more = [self follow:&p event:0 wait:0 came:0];
        p = centred(p, width);
    }
}

- (void)rubberBand:(Pt)p text:(BOOL)forText
{
    Pt a = p;
    BOOL more = YES;
    Box b, old;
    b.x0 = b.x1 = (int)floor(p.x);
    b.y0 = b.y1 = (int)floor(p.y);
    while (more) {
        more = [self follow:&p event:0 wait:0 came:0];
        old = b;
        b.x0 = (int)floor(a.x < p.x ? a.x : p.x);
        b.y0 = (int)floor(a.y < p.y ? a.y : p.y);
        b.x1 = (int)ceil(a.x < p.x ? p.x : a.x);
        b.y1 = (int)ceil(a.y < p.y ? p.y : a.y);
        box_clip(&b, pic->w, pic->h);
        [self refresh:old];
        [self displayIfNeeded];
        if (b.x1 - b.x0 > 1 && b.y1 - b.y0 > 1) {
            [self lockFocus];
            [self drawMarquee:[self rectOf:b] handles:NO];
            [self unlockFocus];
            [[self window] flushWindow];
        }
        [owner canvas:self pointsAt:(int)floor(p.x) and:(int)floor(p.y) size:b.x1 - b.x0 by:b.y1 - b.y0];
    }
    [self refresh:b];
    if (forText) {
        b.x0 = b.x0 > pic->w - 8 ? pic->w - 8 : b.x0;
        [self beginText:b];
    } else if (b.x1 - b.x0 > 1 && b.y1 - b.y0 > 1)
        [self select:b mask:0];
}

- (void)lasso:(Pt)p
{
    Shape s;
    Paint t;
    Box b;
    BOOL more = YES;
    float x0, y0, x1, y1;
    shape_init(&s);
    shape_move(&s, p.x, p.y);
    [self lockFocus];
    while (more) {
        Pt q = p;
        more = [self follow:&p event:0 wait:0 came:0];
        p.x = p.x < 0 ? 0 : p.x > pic->w ? pic->w : p.x;
        p.y = p.y < 0 ? 0 : p.y > pic->h ? pic->h : p.y;
        shape_line(&s, p.x, p.y);
        PSsetlinewidth(1);
        [rgb(0x2040a0) set];
        PSmoveto(EDGE_ROOM + q.x * zoom, EDGE_ROOM + q.y * zoom);
        PSlineto(EDGE_ROOM + p.x * zoom, EDGE_ROOM + p.y * zoom);
        PSstroke();
        [[self window] flushWindow];
    }
    [self unlockFocus];
    shape_bounds(&s, &x0, &y0, &x1, &y1);
    b.x0 = (int)floor(x0);
    b.y0 = (int)floor(y0);
    b.x1 = (int)ceil(x1);
    b.y1 = (int)ceil(y1);
    box_clip(&b, pic->w, pic->h);
    [self refresh:b];
    if (b.x1 - b.x0 > 2 && b.y1 - b.y0 > 2) {
        int w = b.x1 - b.x0, h = b.y1 - b.y0, i;
        Pic *scrap = pic_new(w, h, 0);
        unsigned char *m;
        for (i = 0; i < s.n; i++) {
            s.p[i].x -= b.x0;
            s.p[i].y -= b.y0;
        }
        paint_begin(&t, scrap);
        paint_shape(&t, &s, 1, 0xffffff, 0);
        m = (unsigned char *)malloc(w * h + 1);
        memcpy(m, t.cover, w * h);
        paint_end(&t);
        pic_free(scrap);
        [self select:b mask:m];
    }
    shape_free(&s);
}

- (void)moveSelection:(Pt)p copy:(BOOL)copy
{
    Pt a = p;
    int x = left, y = top;
    BOOL more = YES, moved = NO;
    while (more) {
        int nx, ny;
        more = [self follow:&p event:0 wait:0 came:0];
        nx = x + (int)floor(p.x - a.x + .5);
        ny = y + (int)floor(p.y - a.y + .5);
        if (nx == left && ny == top)
            continue;
        if (!moved) {
            moved = YES;
            [self lift:copy];
        }
        [self refresh:[self selectionBox]];
        left = nx;
        top = ny;
        [self refresh:[self selectionBox]];
        [self displayIfNeeded];
    }
    [owner canvasChanged:self];
}

/* Pulls the size from a handle: of the selection, or of the whole picture (then nothing is stretched). */
- (void)pull:(int)i from:(Pt)p
{
    float u, v;
    Box b, old;
    Pt a = p;
    BOOL more = YES, ofPicture = !selected;
    int x0 = selected ? left : 0, y0 = selected ? top : 0, w = selected ? wide : pic->w, h = selected ? high : pic->h;
    NSEvent *e = nil;
    handleAt(i, &u, &v);
    b.x0 = x0;
    b.y0 = y0;
    b.x1 = x0 + w;
    b.y1 = y0 + h;
    while (more) {
        int dx, dy;
        more = [self follow:&p event:&e wait:0 came:0];
        dx = (int)floor(p.x - a.x + .5);
        dy = (int)floor(p.y - a.y + .5);
        old = b;
        b.x0 = x0 + (u == 0 ? dx : 0);
        b.x1 = x0 + w + (u == 1 ? dx : 0);
        b.y0 = y0 + (v == 0 ? dy : 0);
        b.y1 = y0 + h + (v == 1 ? dy : 0);
        if (!ofPicture && u != .5 && v != .5 && !([e modifierFlags] & NSShiftKeyMask)) { /* a corner keeps the shape */
            float k = (float)(b.x1 - b.x0) / w, l = (float)(b.y1 - b.y0) / h;
            k = k > l ? k : l;
            if (u == 0)
                b.x0 = b.x1 - (int)(w * k + .5);
            else
                b.x1 = b.x0 + (int)(w * k + .5);
            if (v == 0)
                b.y0 = b.y1 - (int)(h * k + .5);
            else
                b.y1 = b.y0 + (int)(h * k + .5);
        }
        if (b.x1 - b.x0 < 1 || b.y1 - b.y0 < 1 || b.x1 - b.x0 > LARGEST || b.y1 - b.y0 > LARGEST) {
            b = old;
            continue;
        }
        [owner canvas:self pointsAt:(int)p.x and:(int)p.y size:b.x1 - b.x0 by:b.y1 - b.y0];
        if (ofPicture) {
            [self setNeedsDisplayInRect:NSInsetRect([self rectOf:old], -HANDLE, -HANDLE)];
            [self displayIfNeeded];
            [self lockFocus];
            [self drawMarquee:[self rectOf:b] handles:NO];
            [self unlockFocus];
            [[self window] flushWindow];
        } else if (memcmp(&old, &b, sizeof b)) {
            int nw = b.x1 - b.x0, nh = b.y1 - b.y0;
            [self lift:NO];
            [self refresh:old];
            /* quick while the mouse moves, smooth at the end */
            [self setPiece:pic_sized(whole, nw, nh, 0) mask:mask_sized(wholeMask, whole->w, whole->h, nw, nh)];
            left = b.x0;
            top = b.y0;
            [self refresh:b];
            [self displayIfNeeded];
        }
    }
    if (ofPicture)
        [self resizeTo:b.x1 by:b.y1];
    else if (floating) {
        [self setPiece:pic_sized(whole, wide, high, soft) mask:mask_sized(wholeMask, whole->w, whole->h, wide, high)];
        [owner canvasChanged:self];
    }
    [self setNeedsDisplay:YES];
}

- (void)press:(NSEvent *)e
{
    NSPoint at = [self convertPoint:[e locationInWindow] fromView:nil];
    Pt p = [self pointOf:e];
    NSRect paper = NSMakeRect(EDGE_ROOM, EDGE_ROOM, pic->w * zoom, pic->h * zoom);
    int i;
    [[self window] makeFirstResponder:self];
    if (text) {
        NSRect r = NSInsetRect([self rectOf:frame], -3, -3);
        if (NSPointInRect(at, r)) {
            caret = [self placeInRow:(int)((p.y - frame.y0) / [self lineHeight]) x:p.x - frame.x0];
            [self textChanged];
            return;
        }
        [self finishText];
        return;
    }
    if (selected) {
        NSRect r = [self rectOf:[self selectionBox]];
        for (i = 7; i >= 0; i--)
            if (NSPointInRect(at, NSInsetRect([self handle:i of:r], -2, -2))) {
                [self pull:i from:p];
                return;
            }
        if (NSPointInRect(at, r)) {
            [self moveSelection:p copy:([e modifierFlags] & NSAlternateKeyMask) != 0];
            return;
        }
        [self putDown];
        if (tool != SELECT && tool != LASSO)
            return;
    }
    for (i = 4; i < 8; i++)
        if (i != 5 && NSPointInRect(at, NSInsetRect([self handle:i of:NSInsetRect(paper, -HANDLE / 2.0 - 1,
                                                                                 -HANDLE / 2.0 - 1)], -2, -2))) {
            [self settle];
            [self pull:i from:p];
            return;
        }
    switch (tool) {
    case SELECT: [self rubberBand:p text:NO]; break;
    case TEXT: [self rubberBand:p text:YES]; break;
    case LASSO: [self lasso:p]; break;
    case PENCIL:
    case BRUSH:
    case ERASER: [self freehand:p]; break;
    case SPRAY: [self spray:p]; break;
    case LINE: [self figure:p]; break;
    case POLYGON: [self polygon:p clicks:[e clickCount]]; break;
    case CURVE:
        if (painting)
            [self bend:p];
        else
            [self figure:p];
        break;
    case BUCKET:
        if (p.x < 0 || p.y < 0 || p.x >= pic->w || p.y >= pic->h)
            break;
        paint_begin(&paint, pic);
        paint_bucket(&paint, (int)p.x, (int)p.y, [self colour], soft);
        [self finishStep];
        break;
    case PICKER: {
        BOOL more = YES;
        while (more) {
            if (p.x >= 0 && p.y >= 0 && p.x < pic->w && p.y < pic->h)
                [owner canvas:self picked:pic_at(pic, (int)p.x, (int)p.y) back:right];
            more = [self follow:&p event:0 wait:0 came:0];
        }
        [self setTool:lastTool];
        [owner canvasChoseTool:self];
        break;
    }
    case MAGNIFIER: {
        BOOL smaller = right || ([e modifierFlags] & (NSAlternateKeyMask | NSShiftKeyMask));
        int z = smaller ? zoom / 2 : zoom * 2;
        NSSize s;
        if (z < 1 || z > 8)
            break;
        [self setZoom:z];
        s = [self visibleRect].size;
        [self scrollPoint:NSMakePoint(floor(EDGE_ROOM + p.x * z - s.width / 2), floor(EDGE_ROOM + p.y * z - s.height / 2))];
        break;
    }
    default: [self figure:p];
    }
}

- (void)mouseDown:(NSEvent *)e
{
    right = ([e modifierFlags] & NSControlKeyMask) != 0;
    if (right) { /* the other colour with the only button: the events are still the left button's */
        int was = fore;
        right = NO;
        if (tool != MAGNIFIER && tool != PICKER && !text && !selected) {
            fore = back;
            back = was;
            [self press:e];
            if (!painting) {
                back = fore;
                fore = was;
            }
            return;
        }
    }
    [self press:e];
}

- (void)rightMouseDown:(NSEvent *)e
{
    right = YES;
    [self press:e];
    if (!painting)
        right = NO;
}

- (void)mouseMoved:(NSEvent *)e
{
    Pt p = [self pointOf:e];
    [owner canvas:self pointsAt:(int)floor(p.x) and:(int)floor(p.y) size:0 by:0];
}

- (void)resetCursorRects
{
    static NSCursor *cross;
    if (!cross)
        cross = [[NSCursor alloc] initWithImage:[NSImage imageNamed:@"Cross"] hotSpot:NSMakePoint(7, 7)];
    [self addCursorRect:[self visibleRect] cursor:tool == TEXT ? [NSCursor IBeamCursor] : cross];
}

/* ---- keys ---- */

- (void)keyDown:(NSEvent *)e
{
    NSString *s = [e charactersIgnoringModifiers];
    int c = [s length] ? [s characterAtIndex:0] : 0, by = [e modifierFlags] & NSShiftKeyMask ? 10 : 1, dx = 0, dy = 0;
    if (text) {
        [self textKey:c event:e];
        return;
    }
    switch (c) {
    case 27:
        if (floating || selected)
            [self putDown];
        else
            [self dropEverything];
        return;
    case 0x7f:
    case 8:
    case NSDeleteFunctionKey: [self erase]; return;
    case NSLeftArrowFunctionKey: dx = -by; break;
    case NSRightArrowFunctionKey: dx = by; break;
    case NSUpArrowFunctionKey: dy = -by; break;
    case NSDownArrowFunctionKey: dy = by; break;
    default: [super keyDown:e]; return;
    }
    if (selected) {
        [self lift:NO];
        [self refresh:[self selectionBox]];
        left += dx;
        top += dy;
        [self refresh:[self selectionBox]];
    }
}

/* ---- what the window tells ---- */

- (void)settle
{
    if (text)
        [self finishText];
    if (painting) {
        if (tool == POLYGON && count > 2)
            [self drawPolygon:YES];
        [self finishStep];
    }
    [self putDown];
}

- (void)setTool:(Tool)t
{
    [self settle];
    if (t == PICKER || t == MAGNIFIER) {
        if (tool != PICKER && tool != MAGNIFIER)
            lastTool = tool;
    }
    tool = t;
    [[self window] invalidateCursorRectsForView:self];
}

- (void)setZoom:(int)z
{
    if (z < 1 || z > 8 || z == zoom)
        return;
    zoom = z;
    [self fitFrame];
    [owner canvasChanged:self];
}

- (void)lookChanged
{
    if (text)
        [self textChanged];
    if (floating)
        [self refresh:[self selectionBox]];
}

@end
