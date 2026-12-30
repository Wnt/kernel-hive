/* HiveCut's own buttons, headings, counters and the panels behind them. */
#import "app.h"
#import <math.h>

/* The colours of the window: 0x, then red, green and blue from 00 to ff. */
#define DESK 0x9397a4
#define PANEL 0xc4c7d0
#define BUTTON 0xd8dae1
#define PRESSED 0xaeb3c2
#define EDGE 0x4a4e5c /* the line around a button or a panel */
#define HEADING 0x434a60
#define DIGITS 0x6cff9c

NSColor *rgb(int hex)
{
    return [NSColor colorWithDeviceRed:(hex >> 16) / 255.0 green:(hex >> 8 & 255) / 255.0 blue:(hex & 255) / 255.0
                                 alpha:1];
}

NSDictionary *look(int hex, float size)
{
    return [NSDictionary dictionaryWithObjectsAndKeys:[NSFont systemFontOfSize:size], NSFontAttributeName, rgb(hex),
                                                      NSForegroundColorAttributeName, nil];
}

NSDictionary *boldLook(int hex, float size)
{
    return [NSDictionary dictionaryWithObjectsAndKeys:[NSFont boldSystemFontOfSize:size], NSFontAttributeName, rgb(hex),
                                                      NSForegroundColorAttributeName, nil];
}

void fill(int hex, float x, float y, float w, float h)
{
    [rgb(hex) set];
    NSRectFill(NSMakeRect(x, y, w, h));
}

/* Light above and to the left, dark below and to the right. */
void bevel(NSRect r, int light, int dark)
{
    BOOL flipped = [[NSView focusView] isFlipped];
    fill(light, r.origin.x, flipped ? r.origin.y : NSMaxY(r) - 1, r.size.width, 1);
    fill(light, r.origin.x, r.origin.y, 1, r.size.height);
    fill(dark, r.origin.x, flipped ? NSMaxY(r) - 1 : r.origin.y, r.size.width, 1);
    fill(dark, NSMaxX(r) - 1, r.origin.y, 1, r.size.height);
}

void drawIcon(int icon, float x, float y)
{
    static NSImage *all;
    if (!all)
        all = [[NSImage imageNamed:@"Icons"] retain];
    /* An image keeps upright in a flipped view, but hangs from its lower edge. */
    [all compositeToPoint:NSMakePoint(x, [[NSView focusView] isFlipped] ? y + 16 : y)
                 fromRect:NSMakeRect(icon * 16, 0, 16, 16)
                operation:NSCompositeSourceOver];
}

/* ---- buttons ---- */

@implementation ToolCell

- (void)setIcon:(int)i
{
    icon = i;
}

- (void)drawWithFrame:(NSRect)r inView:(NSView *)v
{
    BOOL in = down || ([self showsStateBy] && [self state]);
    NSString *s = [self title];
    NSDictionary *a = look(0x14161e, 10);
    NSSize text = [s length] ? [s sizeWithAttributes:a] : NSMakeSize(0, 0);
    float w = 16 + (text.width ? text.width + 4 : 0), x = floor(r.origin.x + (r.size.width - w) / 2);
    float y = floor(r.origin.y + (r.size.height - 16) / 2), push = in ? ([v isFlipped] ? 1 : -1) : 0;
    fill(EDGE, r.origin.x, r.origin.y, r.size.width, r.size.height);
    r = NSInsetRect(r, 1, 1);
    fill(in ? PRESSED : BUTTON, r.origin.x, r.origin.y, r.size.width, r.size.height);
    bevel(r, in ? 0x7c8294 : 0xffffff, in ? 0xd0d4de : 0x989cab);
    drawIcon(icon, x + (in != 0), y + push);
    if (text.width)
        [s drawAtPoint:NSMakePoint(x + 20 + (in != 0), floor(r.origin.y + (r.size.height - text.height) / 2) + push)
            withAttributes:a];
}

- (void)highlight:(BOOL)on withFrame:(NSRect)r inView:(NSView *)v
{
    if (down == on)
        return;
    down = on;
    [v lockFocus];
    [self drawWithFrame:r inView:v];
    [v unlockFocus];
    [[v window] flushWindow];
}

@end

NSButton *toolButton(int icon, NSString *title, NSString *tip, NSRect r, SEL action, NSView *in)
{
    NSButton *b = [[NSButton alloc] initWithFrame:r];
    ToolCell *c = [[ToolCell alloc] initTextCell:title];
    [c setIcon:icon];
    [b setCell:c];
    [c release];
    [b setTarget:app];
    [b setAction:action];
    [b setToolTip:tip];
    [in addSubview:b];
    return [b autorelease];
}

/* ---- headings ---- */

@implementation Heading

- (BOOL)isFlipped
{
    return YES;
}

- (void)setStringValue:(NSString *)s
{
    if ([s isEqual:text])
        return;
    [text autorelease];
    text = [s copy];
    [self setNeedsDisplay:YES];
}

- (void)drawRect:(NSRect)r
{
    NSRect b = [self bounds];
    fill(HEADING, 0, 0, b.size.width, b.size.height);
    bevel(b, 0x8089a6, 0x22263a);
    [text drawAtPoint:NSMakePoint(7, 2) withAttributes:boldLook(0xffffff, 10)];
}

- (void)dealloc
{
    [text release];
    [super dealloc];
}

@end

/* ---- counters ---- */

@implementation Counter

- (BOOL)isFlipped
{
    return YES;
}

- (void)setFrames:(int)f
{
    if (f == frames)
        return;
    frames = f;
    [self setNeedsDisplay:YES];
}

- (void)drawRect:(NSRect)r
{
    static NSDictionary *digits;
    NSRect b = [self bounds];
    NSString *s = timecode(frames);
    NSSize size;
    if (!digits)
        digits = [[NSDictionary dictionaryWithObjectsAndKeys:[NSFont fontWithName:@"Courier-Bold" size:14],
                                                             NSFontAttributeName, rgb(DIGITS),
                                                             NSForegroundColorAttributeName, nil] retain];
    fill(0x0c100e, 0, 0, b.size.width, b.size.height);
    bevel(b, 0x5a5e6c, 0xf0f2f6);
    size = [s sizeWithAttributes:digits];
    [s drawAtPoint:NSMakePoint(floor((b.size.width - size.width) / 2), floor((b.size.height - size.height) / 2))
        withAttributes:digits];
}

@end

/* ---- the panels ---- */

@implementation Desk

- (void)setPanel:(int)i to:(NSRect)r
{
    panels[i] = r;
}

- (void)drawRect:(NSRect)r
{
    int i;
    fill(DESK, r.origin.x, r.origin.y, r.size.width, r.size.height);
    for (i = 0; i < PANELS; i++) {
        NSRect p = panels[i];
        if (!NSIntersectsRect(p, r))
            continue;
        fill(EDGE, p.origin.x, p.origin.y, p.size.width, p.size.height);
        p = NSInsetRect(p, 1, 1);
        fill(PANEL, p.origin.x, p.origin.y, p.size.width, p.size.height);
        bevel(p, 0xf4f5f8, 0x8d91a0);
    }
}

@end
