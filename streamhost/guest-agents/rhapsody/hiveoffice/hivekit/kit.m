/* Colours, buttons, headings and menus of the museum's own programs. */
#import "kit.h"
#import <math.h>
#import <string.h>

NSColor *rgb(int hex)
{
    return [NSColor colorWithDeviceRed:(hex >> 16) / 255.0 green:(hex >> 8 & 255) / 255.0 blue:(hex & 255) / 255.0
                                 alpha:1];
}

int hexOf(NSColor *c)
{
    c = [c colorUsingColorSpaceName:NSDeviceRGBColorSpace];
    if (!c)
        return 0;
    return (int)([c redComponent] * 255 + .5) << 16 | (int)([c greenComponent] * 255 + .5) << 8 |
           (int)([c blueComponent] * 255 + .5);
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

void bevel(NSRect r, int light, int dark)
{
    BOOL flipped = [[NSView focusView] isFlipped];
    fill(light, r.origin.x, flipped ? r.origin.y : NSMaxY(r) - 1, r.size.width, 1);
    fill(light, r.origin.x, r.origin.y, 1, r.size.height);
    fill(dark, r.origin.x, flipped ? NSMaxY(r) - 1 : r.origin.y, r.size.width, 1);
    fill(dark, NSMaxX(r) - 1, r.origin.y, 1, r.size.height);
}

NSBitmapImageRep *newPicture(int w, int h)
{
    return [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:w pixelsHigh:h bitsPerSample:8
                                              samplesPerPixel:3 hasAlpha:NO isPlanar:NO
                                               colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:w * 3
                                                 bitsPerPixel:24];
}

void paintFlipped(NSBitmapImageRep *rep, float x, float y)
{
    PSgsave();
    PStranslate(x, y + [rep pixelsHigh]);
    PSscale(1, -1);
    [rep drawAtPoint:NSMakePoint(0, 0)];
    PSgrestore();
}

void drawIcon(NSString *strip, int side, int icon, float x, float y)
{
    /* An image keeps upright in a flipped view, but hangs from its lower edge. */
    [[NSImage imageNamed:strip]
        compositeToPoint:NSMakePoint(x, [[NSView focusView] isFlipped] ? y + side : y)
                fromRect:NSMakeRect(icon * side, 0, side, side)
               operation:NSCompositeSourceOver];
}

/* ---- buttons ---- */

@implementation ToolCell

- (void)setStrip:(NSString *)s side:(int)n icon:(int)i
{
    [strip autorelease];
    strip = [s copy];
    side = n;
    icon = i;
}

- (void)drawWithFrame:(NSRect)r inView:(NSView *)v
{
    BOOL in = down || ([self showsStateBy] && [self state]);
    int push = in ? ([v isFlipped] ? 1 : -1) : 0;
    fill(EDGE, r.origin.x, r.origin.y, r.size.width, r.size.height);
    r = NSInsetRect(r, 1, 1);
    fill(in ? PRESSED : BUTTON, r.origin.x, r.origin.y, r.size.width, r.size.height);
    bevel(r, in ? 0x7c8294 : 0xffffff, in ? 0xd0d4de : 0x989cab);
    drawIcon(strip, side, icon, floor(r.origin.x + (r.size.width - side) / 2) + (in != 0),
             floor(r.origin.y + (r.size.height - side) / 2) + push);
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

- (void)dealloc
{
    [strip release];
    [super dealloc];
}

@end

NSButton *toolButton(NSString *strip, int side, int icon, NSString *tip, NSRect r, id target, SEL action, NSView *in)
{
    NSButton *b = [[NSButton alloc] initWithFrame:r];
    ToolCell *c = [[ToolCell alloc] initTextCell:@""];
    [c setStrip:strip side:side icon:icon];
    [b setCell:c];
    [c release];
    [b setTarget:target];
    [b setAction:action];
    [b setTag:icon];
    [b setToolTip:tip];
    [in addSubview:b];
    return [b autorelease];
}

NSButton *pushButton(NSString *title, NSRect r, id target, SEL action, NSView *in)
{
    NSButton *b = [[NSButton alloc] initWithFrame:r];
    [b setTitle:title];
    [b setFont:[NSFont systemFontOfSize:12]];
    [b setTarget:target];
    [b setAction:action];
    [[b cell] setHighlightsBy:NSPushInCellMask]; /* the usual white with grey text looks like a button out of use */
    [in addSubview:b];
    return [b autorelease];
}

NSTextField *label(NSString *text, NSRect r, NSView *in)
{
    NSTextField *t = [[NSTextField alloc] initWithFrame:r];
    [t setStringValue:text];
    [t setFont:[NSFont systemFontOfSize:10]];
    [t setBezeled:NO];
    [t setBordered:NO];
    [t setEditable:NO];
    [t setSelectable:NO];
    [t setDrawsBackground:NO];
    [in addSubview:t];
    return [t autorelease];
}

NSTextField *field(NSString *text, NSRect r, id target, SEL action, NSView *in)
{
    NSTextField *t = [[NSTextField alloc] initWithFrame:r];
    [t setStringValue:text];
    [t setFont:[NSFont systemFontOfSize:12]];
    [t setTarget:target];
    [t setAction:action];
    [in addSubview:t];
    return [t autorelease];
}

NSPopUpButton *popup(NSArray *names, NSRect r, id target, SEL action, NSView *in)
{
    NSPopUpButton *p = [[NSPopUpButton alloc] initWithFrame:r pullsDown:NO];
    int i;
    for (i = 0; i < (int)[names count]; i++)
        [p addItemWithTitle:[names objectAtIndex:i]];
    [p setAutoenablesItems:NO];
    [p setFont:[NSFont systemFontOfSize:10]];
    [p setTarget:target];
    [p setAction:action];
    [in addSubview:p];
    return [p autorelease];
}

NSSlider *slider(float lo, float hi, float now, NSRect r, id target, SEL action, NSView *in)
{
    NSSlider *s = [[NSSlider alloc] initWithFrame:r];
    [s setMinValue:lo];
    [s setMaxValue:hi];
    [s setFloatValue:now];
    [s setContinuous:YES];
    [s setTarget:target];
    [s setAction:action];
    [in addSubview:s];
    return [s autorelease];
}

NSMenu *submenu(NSMenu *bar, NSString *title)
{
    NSMenu *m = [[NSMenu alloc] initWithTitle:title];
    [bar setSubmenu:m forItem:[bar addItemWithTitle:title action:NULL keyEquivalent:@""]];
    return [m autorelease];
}

NSMenuItem *item(NSMenu *m, NSString *title, SEL action, NSString *key, id target)
{
    NSMenuItem *i = (NSMenuItem *)[m addItemWithTitle:title action:action keyEquivalent:key];
    if (target)
        [i setTarget:target];
    return i;
}

/* ---- headings and panels ---- */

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

Heading *heading(NSString *text, NSRect r, NSView *in)
{
    Heading *h = [[Heading alloc] initWithFrame:r];
    [h setStringValue:text];
    [in addSubview:h];
    return [h autorelease];
}

@implementation Plate

- (void)setColour:(int)hex raised:(BOOL)on
{
    colour = hex;
    raised = on;
    [self setNeedsDisplay:YES];
}

- (void)drawRect:(NSRect)r
{
    NSRect b = [self bounds];
    fill(colour, r.origin.x, r.origin.y, r.size.width, r.size.height);
    if (!raised)
        return;
    fill(EDGE, 0, 0, b.size.width, 1);
    fill(EDGE, 0, b.size.height - 1, b.size.width, 1);
    fill(EDGE, 0, 0, 1, b.size.height);
    fill(EDGE, b.size.width - 1, 0, 1, b.size.height);
    bevel(NSInsetRect(b, 1, 1), 0xf4f5f8, 0x8d91a0);
}

@end

Plate *plate(NSRect r, int hex, BOOL raised, NSView *in)
{
    Plate *p = [[Plate alloc] initWithFrame:r];
    [p setColour:hex raised:raised];
    [in addSubview:p];
    return [p autorelease];
}
