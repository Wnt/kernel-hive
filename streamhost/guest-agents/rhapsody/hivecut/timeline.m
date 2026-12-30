/* The timeline: a ruler, three picture tracks, four sound tracks. */
#import "app.h"
#import <math.h>
#import <stdlib.h>
#import <string.h>

/* The colours of the timeline: 0x, then red, green and blue from 00 to ff.
 * Something to try: change PICTURE_TRACK to 0xffb0c0, then build and launch (see README.txt). */
#define PICTURE_TRACK 0xc8c8d4
#define SOUND_TRACK 0xc6d0c8
#define PICTURE_CLIP 0xb8bce8
#define SOUND_CLIP 0xb4dcc0
#define TITLE_CLIP 0xf0dca0
#define PICTURE_NAME 0x8c92d0 /* the bar with the clip's name */
#define SOUND_NAME 0x7cbc94
#define TITLE_NAME 0xd8bc68
#define SELECTED 0x333399
#define WAVE 0x1f6b43
#define FADE 0xcc3333
#define TRANSITION 0xffcc33
#define PLAYHEAD 0xcc0000

#define RULER 24
#define HANDLE 6 /* points at a clip's edge that trim it */

static NSColor *rgb(int hex)
{
    return [NSColor colorWithDeviceRed:(hex >> 16) / 255.0 green:(hex >> 8 & 255) / 255.0 blue:(hex & 255) / 255.0
                                 alpha:1];
}

static NSDictionary *look(int hex, float size)
{
    return [NSDictionary dictionaryWithObjectsAndKeys:[NSFont systemFontOfSize:size], NSFontAttributeName, rgb(hex),
                                                      NSForegroundColorAttributeName, nil];
}

static void fill(int hex, float x, float y, float w, float h)
{
    [rgb(hex) set];
    NSRectFill(NSMakeRect(x, y, w, h));
}

/* Light above and to the left, dark below and to the right. */
static void bevel(NSRect r, int light, int dark)
{
    fill(light, r.origin.x, r.origin.y, r.size.width, 1);
    fill(light, r.origin.x, r.origin.y, 1, r.size.height);
    fill(dark, r.origin.x, NSMaxY(r) - 1, r.size.width, 1);
    fill(dark, NSMaxX(r) - 1, r.origin.y, 1, r.size.height);
}

static float trackTop(int t, float height)
{
    /* Picture tracks get 4 parts, sound tracks 3, titles (V3) 3. */
    static const int before[TRACKS + 1] = {0, 3, 7, 11, 14, 17, 20, 23};
    return RULER + (height - RULER) * before[t] / 23;
}

@implementation Timeline

- (id)initWithFrame:(NSRect)r
{
    [super initWithFrame:r];
    scale = 0.5;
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

- (BOOL)acceptsFirstResponder
{
    return YES;
}

- (BOOL)acceptsFirstMouse:(NSEvent *)e
{
    return YES;
}

- (NSRect)trackRect:(int)t
{
    float h = [self bounds].size.height, y = floor(trackTop(t, h));
    return NSMakeRect(0, y, [self bounds].size.width, floor(trackTop(t + 1, h)) - y);
}

- (int)trackAt:(float)y
{
    int t;
    for (t = 0; t < TRACKS; t++) {
        NSRect r = [self trackRect:t];
        if (y >= r.origin.y && y < NSMaxY(r))
            return t;
    }
    return -1;
}

- (int)frameAt:(float)x
{
    int f = (int)floor(x / scale + 0.5);
    return f < 0 ? 0 : f;
}

- (void)resize
{
    NSSize s = [[self superview] bounds].size;
    float w = (edit_length(app->project) + 20 * FPS) * scale;
    [self setFrameSize:NSMakeSize(w > s.width ? ceil(w) : s.width, s.height)];
    [self setNeedsDisplay:YES];
}

- (void)setScale:(double)s
{
    NSRect v = [self visibleRect];
    float head = app->at[0] * scale - v.origin.x;
    if (head < 0 || head > v.size.width)
        head = v.size.width / 2;
    scale = s;
    [self resize];
    v.origin.x = app->at[0] * scale - head;
    if (v.origin.x < 0)
        v.origin.x = 0;
    [self scrollPoint:NSMakePoint(v.origin.x, 0)];
}

- (NSRect)clipRect:(const Clip *)c
{
    NSRect t = [self trackRect:c->track];
    float x = floor(c->start * scale), to = floor((c->start + c->len) * scale);
    return NSMakeRect(x, t.origin.y + 1, to - x < 2 ? 2 : to - x, t.size.height - 3);
}

- (void)drawWave:(const Clip *)c box:(NSRect)box part:(NSRect)r
{
    const unsigned char *peaks = media_peaks(c->media);
    float mid = box.origin.y + 13 + (box.size.height - 14) / 2, half = (box.size.height - 16) / 2;
    int x, x1 = (int)MIN(NSMaxX(box) - 1, NSMaxX(r)), n = 0;
    static NSRect bars[2048];
    if (!peaks)
        return;
    for (x = (int)MAX(box.origin.x + 1, r.origin.x); x < x1 && n < 2048; x++) {
        int f = c->in + (int)((x - box.origin.x) / scale), to = c->in + (int)((x + 1 - box.origin.x) / scale), top = 0;
        do
            if (f < media[c->media].len && peaks[f] > top)
                top = peaks[f];
        while (++f < to);
        {
            float h = half * top / 255 * c->level / 100;
            if (h > half)
                h = half;
            bars[n++] = NSMakeRect(x, floor(mid - h), 1, floor(2 * h) + 1);
        }
    }
    [rgb(WAVE) set];
    if (n)
        NSRectFillList(bars, n);
}

- (void)drawClip:(const Clip *)c in:(NSRect)r
{
    NSRect b = [self clipRect:c];
    int sound = c->track >= PICTURES, title = c->media == TITLE;
    int body = title ? TITLE_CLIP : sound ? SOUND_CLIP : PICTURE_CLIP;
    int bar = c->selected ? SELECTED : title ? TITLE_NAME : sound ? SOUND_NAME : PICTURE_NAME;
    const char *name = title ? c->text : [app nameOf:c];
    if (!NSIntersectsRect(b, r))
        return;
    PSgsave();
    NSRectClip(b);
    fill(body, b.origin.x, b.origin.y, b.size.width, b.size.height);
    fill(bar, b.origin.x, b.origin.y, b.size.width, 13);
    if (!title && !sound) { /* a strip of pictures, on the same places of the source at every scroll position */
        int h = (int)b.size.height - 14, w = h * CW / CH, step, f;
        step = (int)ceil(w / scale);
        for (f = c->in / step * step; f < c->in + c->len; f += step) {
            float x = b.origin.x + (f - c->in) * scale;
            if (x > NSMaxX(r))
                break;
            if (x + w >= r.origin.x) {
                int at = MAX(c->in, MIN(f + step / 2, c->in + c->len - 1)); /* never past the clip's own edges */
                NSBitmapImageRep *t = thumbnail(c->media, at, w, h);
                if (t)
                    paintFlipped(t, floor(x), b.origin.y + 13);
            }
        }
    }
    if (sound && !title)
        [self drawWave:c box:b part:r];
    if (c->fade_in || c->fade_out) {
        [rgb(FADE) set];
        if (c->fade_in) {
            PSmoveto(b.origin.x, NSMaxY(b));
            PSlineto(b.origin.x + c->fade_in * scale, b.origin.y + 13);
        }
        if (c->fade_out) {
            PSmoveto(NSMaxX(b) - c->fade_out * scale, b.origin.y + 13);
            PSlineto(NSMaxX(b), NSMaxY(b));
        }
        PSstroke();
    }
    if (c->transition != CUT) {
        float w = c->trans_len * scale, y;
        [rgb(TRANSITION) set];
        for (y = 13; y < b.size.height; y += 3)
            NSRectFill(NSMakeRect(b.origin.x, b.origin.y + y,
                                  c->transition == WIPE ? w * (y - 13) / (b.size.height - 13) + 1 : w, 1));
    }
    if (b.size.width > 18) {
        [[NSString stringWithCString:name] drawAtPoint:NSMakePoint(b.origin.x + 4, b.origin.y)
                                     withAttributes:look(c->selected ? 0xffffff : 0, 9)];
    }
    bevel(b, 0xffffff, 0x555555);
    if (c->selected)
        bevel(NSInsetRect(b, 1, 1), SELECTED, SELECTED);
    PSgrestore();
}

- (void)drawRect:(NSRect)r
{
    static const int steps[] = {1, 5, 15, 30, 60, 150, 300, 900, 1800, 9000, 18000};
    int i, t, f, step;
    float w = [self bounds].size.width;
    for (t = 0; t < TRACKS; t++) {
        NSRect k = [self trackRect:t];
        int off = app->project->muted[t];
        fill(t < PICTURES ? (off ? 0x9a9aa2 : PICTURE_TRACK) : (off ? 0x98a09a : SOUND_TRACK), r.origin.x, k.origin.y,
             r.size.width, k.size.height);
        fill(0x888888, r.origin.x, NSMaxY(k) - 1, r.size.width, 1);
    }
    for (i = 0; i < app->project->n; i++)
        [self drawClip:&app->project->c[i] in:r];
    if (ghostLen && ghostTrack >= 0) {
        NSRect k = [self trackRect:ghostTrack];
        [rgb(SELECTED) set];
        NSFrameRectWithWidth(NSMakeRect(ghostStart * scale, k.origin.y + 1, ghostLen * scale, k.size.height - 3), 2);
    }
    fill(0xdddddd, r.origin.x, 0, r.size.width, RULER);
    fill(0x777777, r.origin.x, RULER - 1, r.size.width, 1);
    for (step = 0; step < 10 && steps[step] * scale < 78; step++)
        ;
    step = steps[step];
    for (f = (int)(r.origin.x / scale) / step * step; f * scale < NSMaxX(r) && f * scale < w; f += step) {
        int k;
        fill(0x444444, floor(f * scale), 8, 1, RULER - 9);
        for (k = 1; k < 5; k++)
            fill(0x888888, floor((f + k * step / 5.0) * scale), RULER - 6, 1, 5);
        [timecode(f) drawAtPoint:NSMakePoint(floor(f * scale) + 3, 2) withAttributes:look(0x222222, 9)];
    }
    {
        float x = floor(app->at[0] * scale);
        fill(PLAYHEAD, x, 0, 1, [self bounds].size.height);
        fill(PLAYHEAD, x - 4, 0, 9, 5);
        fill(PLAYHEAD, x - 2, 5, 5, 3);
    }
}

- (void)movePlayheadFrom:(int)old to:(int)new
{
    float h = [self bounds].size.height;
    [self setNeedsDisplayInRect:NSMakeRect(floor(old * scale) - 5, 0, 11, h)];
    [self displayIfNeeded];
    [self setNeedsDisplayInRect:NSMakeRect(floor(new * scale) - 5, 0, 11, h)];
    [self displayIfNeeded];
}

- (void)revealPlayhead
{
    NSRect v = [self visibleRect];
    float x = app->at[0] * scale;
    if (x < v.origin.x || x > NSMaxX(v) - 12)
        [self scrollPoint:NSMakePoint(x < 40 ? 0 : x - 40, 0)];
}

- (void)rightMouseDown:(NSEvent *)e
{
    [self mouseDown:e];
}

/* Every move of the mouse until the button comes up; NO at the end. */
- (BOOL)drag:(NSPoint *)p
{
    NSEvent *e = [[self window] nextEventMatchingMask:NSLeftMouseUpMask | NSLeftMouseDraggedMask], *more;
    while ([e type] == NSLeftMouseDragged &&
           (more = [NSApp nextEventMatchingMask:NSLeftMouseUpMask | NSLeftMouseDraggedMask untilDate:nil
                                         inMode:NSEventTrackingRunLoopMode dequeue:YES]))
        e = more;
    *p = [self convertPoint:[e locationInWindow] fromView:nil];
    [self autoscroll:e];
    return [e type] != NSLeftMouseUp;
}

- (void)scrub:(NSPoint)p
{
    BOOL more = YES;
    while (more) {
        [app goTo:[self frameAt:p.x]];
        more = [self drag:&p];
    }
    [app goTo:[self frameAt:p.x]];
}

/* side: -1 the left edge, 1 the right edge; NO if the mouse only clicked */
- (BOOL)trim:(int)i side:(int)side from:(NSPoint)p
{
    Edit *e = app->project;
    Clip was[MAXCLIPS];
    int link = e->c[i].link, moved = 0, k, n = e->n;
    float x0 = p.x;
    BOOL more = YES;
    memcpy(was, e->c, sizeof was);
    [app keep];
    while (more) {
        int by, lo = -100000000, hi = 100000000;
        more = [self drag:&p];
        by = (int)floor((p.x - x0) / scale + 0.5);
        by = [app snapped:(side < 0 ? was[i].start : was[i].start + was[i].len) + by except:link ? link : -2 - i] -
             (side < 0 ? was[i].start : was[i].start + was[i].len);
        for (k = 0; k < n; k++) { /* how far may every linked clip go */
            const Clip *c = &was[k];
            int j;
            if (k != i && !(link && c->link == link))
                continue;
            if (side < 0) {
                lo = MAX(lo, c->media == TITLE ? -c->start : MAX(-c->in, -c->start));
                hi = MIN(hi, c->len - 2);
            } else {
                lo = MAX(lo, 2 - c->len);
                hi = MIN(hi, edit_limit(e, c) - c->len);
            }
            for (j = 0; j < n; j++) {
                if (j == k || was[j].track != c->track)
                    continue;
                if (side < 0 && was[j].start < c->start)
                    lo = MAX(lo, was[j].start + was[j].len - c->start);
                if (side > 0 && was[j].start > c->start)
                    hi = MIN(hi, was[j].start - c->start - c->len);
            }
        }
        by = by < lo ? lo : by > hi ? hi : by;
        if (by == moved)
            continue;
        moved = by;
        for (k = 0; k < n; k++) {
            if (k != i && !(link && was[k].link == link))
                continue;
            e->c[k] = was[k];
            if (side < 0) {
                e->c[k].start += by;
                e->c[k].in += was[k].media == TITLE ? 0 : by;
                e->c[k].len -= by;
            } else
                e->c[k].len += by;
        }
        [app goTo:side < 0 ? e->c[i].start : e->c[i].start + e->c[i].len - 1];
        [self display];
    }
    if (moved)
        [app changed];
    else
        [app->undo removeLastObject];
    return moved != 0;
}

- (BOOL)move:(int)i from:(NSPoint)p
{
    Edit *e = app->project;
    Clip *c = &e->c[i], held[MAXCLIPS];
    int by = 0, to = c->track, n = 0, k, first = 100000000, slot;
    float x0 = p.x;
    BOOL more = YES, going = NO;
    for (k = 0; k < e->n; k++)
        if (e->c[k].selected)
            first = MIN(first, e->c[k].start);
    while (more) {
        int t;
        more = [self drag:&p];
        if (!going && fabs(p.x - x0) < 4 && [self trackAt:p.y] == c->track)
            continue;
        going = YES;
        t = [self trackAt:p.y];
        if (t >= 0 && (t < PICTURES) == (c->track < PICTURES))
            to = t;
        by = (int)floor((p.x - x0) / scale + 0.5);
        k = [app snapped:c->start + by except:-1000];
        if (k == c->start + by)
            k = [app snapped:c->start + c->len + by except:-1000] - c->len;
        by = MAX(k - c->start, -first);
        ghostTrack = to;
        ghostStart = c->start + by;
        ghostLen = c->len;
        [self display];
    }
    ghostLen = 0;
    if (!going || (!by && to == c->track)) {
        [self setNeedsDisplay:YES];
        return going;
    }
    [app keep];
    slot = to - c->track;
    i = c->track;
    for (k = e->n - 1; k >= 0; k--)
        if (e->c[k].selected) {
            held[n] = e->c[k];
            held[n].start += by;
            if (held[n].track == i)
                held[n].track += slot;
            n++;
            edit_remove(e, k);
        }
    for (k = 0; k < n; k++)
        edit_add(e, &held[k]);
    [app changed];
    return YES;
}

- (void)mouseDown:(NSEvent *)ev
{
    NSPoint p = [self convertPoint:[ev locationInWindow] fromView:nil];
    int t = [self trackAt:p.y], i;
    BOOL edited = NO, more = ([ev modifierFlags] & NSShiftKeyMask) != 0;
    Edit *e = app->project;
    [[self window] makeFirstResponder:self];
    [app showProject];
    if (t < 0) {
        [self scrub:p];
        return;
    }
    i = edit_at(e, t, (int)(p.x / scale));
    if (i < 0 || !e->c[i].selected || more)
        edit_select(e, i, more);
    [app selectionChanged];
    [self display];
    if (i < 0) {
        [self scrub:p];
        return;
    }
    {
        NSRect r = [self clipRect:&e->c[i]];
        if (r.size.width > 3 * HANDLE && p.x < r.origin.x + HANDLE)
            edited = [self trim:i side:-1 from:p];
        else if (r.size.width > 3 * HANDLE && p.x > NSMaxX(r) - HANDLE)
            edited = [self trim:i side:1 from:p];
        else if (e->c[i].selected)
            edited = [self move:i from:p];
    }
    if (!edited && !more) /* a click anywhere moves the playhead there */
        [app goTo:[self frameAt:p.x]];
}

- (void)keyDown:(NSEvent *)ev
{
    NSString *s = [ev charactersIgnoringModifiers];
    int c = [s length] ? [s characterAtIndex:0] : 0, big = [ev modifierFlags] & NSShiftKeyMask ? FPS : 1;
    switch (c) {
    case ' ':
        [app togglePlay:self];
        break;
    case NSLeftArrowFunctionKey:
        [app goTo:[app frame] - big];
        break;
    case NSRightArrowFunctionKey:
        [app goTo:[app frame] + big];
        break;
    case NSUpArrowFunctionKey:
        [app performSelector:@selector(previousCut:) withObject:self];
        break;
    case NSDownArrowFunctionKey:
        [app performSelector:@selector(nextCut:) withObject:self];
        break;
    case NSHomeFunctionKey:
        [app goTo:0];
        break;
    case NSEndFunctionKey:
        [app goTo:edit_length(app->shown) - 1];
        break;
    case 0x7f:
    case 8:
    case NSDeleteFunctionKey:
        [app performSelector:@selector(deleteClips:) withObject:self];
        break;
    case 'b':
    case 'B':
        [app performSelector:@selector(split:) withObject:self];
        break;
    case '+':
    case '=':
        [app performSelector:@selector(zoomIn:) withObject:self];
        break;
    case '-':
        [app performSelector:@selector(zoomOut:) withObject:self];
        break;
    default:
        [super keyDown:ev];
    }
}

@end

/* ---- the names of the tracks, left of the timeline ---- */

@implementation TrackHeads

- (BOOL)acceptsFirstMouse:(NSEvent *)e
{
    return YES;
}

- (BOOL)isFlipped
{
    return YES;
}

- (void)drawRect:(NSRect)r
{
    static const char *const names[TRACKS] = {"Titles",  "Video 2", "Video 1", "Audio 1",
                                              "Audio 2", "Audio 3", "Audio 4"};
    int t;
    float w = [self bounds].size.width;
    fill(0xdddddd, 0, 0, w, [self bounds].size.height);
    for (t = 0; t < TRACKS; t++) {
        NSRect k = [app->timeline trackRect:t], b;
        int off = app->project->muted[t];
        k.origin.x = 0;
        k.size.width = w;
        bevel(k, 0xffffff, 0x888888);
        [[NSString stringWithCString:app->project->name[t][0] ? app->project->name[t] : names[t]]
               drawAtPoint:NSMakePoint(5, k.origin.y + 3)
            withAttributes:look(off ? 0x888888 : 0, 10)];
        b = NSMakeRect(6, NSMaxY(k) - 19, 28, 14); /* the lamp: is this track seen or heard */
        fill(off ? 0xbbbbbb : t < PICTURES ? 0x9ca4ee : 0x84d4a0, b.origin.x, b.origin.y, b.size.width, b.size.height);
        bevel(b, off ? 0x888888 : 0xffffff, off ? 0xffffff : 0x666666);
        [off ? @"Off" : @"On" drawAtPoint:NSMakePoint(b.origin.x + 6, b.origin.y) withAttributes:look(0, 9)];
    }
}

- (void)mouseDown:(NSEvent *)e
{
    NSPoint p = [self convertPoint:[e locationInWindow] fromView:nil];
    int t = [app->timeline trackAt:p.y];
    if (t < 0)
        return;
    [app keep];
    app->project->muted[t] = !app->project->muted[t];
    [self setNeedsDisplay:YES];
    [app changed];
}

@end
