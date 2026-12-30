#import "panel.h"
#import "kit.h"
#import "faces.h"

#define SW 116 /* a sample in the gallery */
#define SH 58

@interface Preview : NSView
{
@public
    ArtPanel *owner;
}
@end

@implementation Preview

- (void)drawRect:(NSRect)r
{
    NSRect b = [self bounds];
    NSBitmapImageRep *p = owner->picture;
    fill(0xffffff, 0, 0, b.size.width, b.size.height);
    if (p)
        [p drawAtPoint:NSMakePoint((int)(b.size.width - [p pixelsWide]) / 2, (int)(b.size.height - [p pixelsHigh]) / 2)];
    [rgb(EDGE) set];
    NSFrameRect(b);
}

@end

@interface Gallery : Preview
@end

@implementation Gallery

- (void)drawRect:(NSRect)r
{
    int i;
    for (i = 0; i < STYLES; i++) {
        NSBitmapImageRep *p = owner->samples[i];
        NSRect b = NSMakeRect(i % 5 * SW, (1 - i / 5) * SH, SW - 4, SH - 4);
        fill(0xffffff, b.origin.x, b.origin.y, b.size.width, b.size.height);
        [p drawAtPoint:NSMakePoint(b.origin.x + (int)(b.size.width - [p pixelsWide]) / 2,
                                   b.origin.y + (int)(b.size.height - [p pixelsHigh]) / 2)];
        [rgb(EDGE) set];
        NSFrameRect(b);
    }
}

- (void)mouseDown:(NSEvent *)e
{
    NSPoint p = [self convertPoint:[e locationInWindow] fromView:nil];
    int x = p.x / SW, y = p.y / SH;
    if (x >= 0 && x < 5 && y >= 0 && y < 2)
        [owner chooseStyle:(1 - y) * 5 + x];
}

@end

/* A colour that opens the Colors panel wherever it is clicked. */
@interface Well : NSColorWell
@end

@implementation Well

- (void)mouseDown:(NSEvent *)e
{
    NSRect w = [[self window] frame];
    [self activate:YES];
    [[NSColorPanel sharedColorPanel] setFrameTopLeftPoint:NSMakePoint(NSMaxX(w) + 8, NSMaxY(w))];
    [[NSColorPanel sharedColorPanel] setWorksWhenModal:YES];
    [NSApp orderFrontColorPanel:self];
}

@end

@implementation ArtPanel

- (NSColorWell *)wellAt:(float)x and:(float)y in:(NSView *)v
{
    NSColorWell *w = [[Well alloc] initWithFrame:NSMakeRect(x, y, 38, 22)];
    [w setTarget:self];
    [w setAction:@selector(changed:)];
    [v addSubview:w];
    return [w autorelease];
}

- (void)build
{
    NSView *v;
    int i;
    float y;
    panel = [[NSPanel alloc] initWithContentRect:NSMakeRect(0, 0, 600, 560) styleMask:NSTitledWindowMask
                                         backing:NSBackingStoreBuffered defer:NO];
    [panel setTitle:@"WordArt"];
    [panel setReleasedWhenClosed:NO];
    v = [panel contentView];

    label(@"1. Type the text", NSMakeRect(12, 534, 200, 16), v);
    text = field(@"", NSMakeRect(12, 508, 576, 22), self, @selector(changed:), v);
    [text setDelegate:self];

    label(@"2. Click a style", NSMakeRect(12, 484, 200, 16), v);
    gallery = [[Gallery alloc] initWithFrame:NSMakeRect(12, 364, 5 * SW, 2 * SH)];
    ((Preview *)gallery)->owner = self;
    [v addSubview:gallery];

    label(@"3. Change what you like", NSMakeRect(12, 338, 250, 16), v);
    y = 308;
    label(@"Shape:", NSMakeRect(12, y + 3, 52, 16), v);
    shape = popup([NSArray arrayWithObjects:@"Straight", @"Uphill", @"Arch", @"Smile", @"Circle", @"Wave", @"Flag", @"Bulge",
                                            @"Pinch", @"Growing", @"Far away", @"Hill", nil],
                  NSMakeRect(66, y, 104, 22), self, @selector(changed:), v);
    label(@"Amount:", NSMakeRect(178, y + 3, 50, 16), v);
    bend = slider(10, 150, 100, NSMakeRect(230, y + 2, 84, 18), self, @selector(changed:), v);
    label(@"Font:", NSMakeRect(326, y + 3, 40, 16), v);
    face = popup(faceNames(), NSMakeRect(366, y, 124, 22), self, @selector(changed:), v);
    size = popup([NSArray arrayWithObjects:@"24", @"32", @"40", @"48", @"60", @"72", @"96", @"120", nil],
                 NSMakeRect(494, y, 50, 22), self, @selector(changed:), v);
    bold = toolButton(@"Bar", 18, 11, @"Bold", NSMakeRect(546, y - 2, 22, 26), self, @selector(changed:), v);
    italic = toolButton(@"Bar", 18, 12, @"Italic", NSMakeRect(568, y - 2, 22, 26), self, @selector(changed:), v);
    [bold setButtonType:NSPushOnPushOffButton];
    [italic setButtonType:NSPushOnPushOffButton];

    y = 278;
    label(@"Colour:", NSMakeRect(12, y + 3, 52, 16), v);
    fillKind = popup([NSArray arrayWithObjects:@"One colour", @"Downwards", @"Across", @"Rainbow", nil],
                     NSMakeRect(66, y, 104, 22), self, @selector(changed:), v);
    wells[0] = [self wellAt:178 and:y in:v];
    wells[1] = [self wellAt:220 and:y in:v];
    label(@"Shadow:", NSMakeRect(326, y + 3, 50, 16), v);
    shadow = popup([NSArray arrayWithObjects:@"None", @"Behind", @"On the floor", nil], NSMakeRect(376, y, 114, 22), self,
                   @selector(changed:), v);
    wells[3] = [self wellAt:494 and:y in:v];

    y = 248;
    label(@"Edge:", NSMakeRect(12, y + 3, 52, 16), v);
    edge = slider(0, 16, 0, NSMakeRect(66, y + 2, 104, 18), self, @selector(changed:), v);
    wells[2] = [self wellAt:178 and:y in:v];
    label(@"Depth:", NSMakeRect(326, y + 3, 50, 16), v);
    depth = slider(0, 24, 0, NSMakeRect(376, y + 2, 114, 18), self, @selector(changed:), v);
    wells[4] = [self wellAt:494 and:y in:v];

    preview = [[Preview alloc] initWithFrame:NSMakeRect(12, 48, 576, 190)];
    ((Preview *)preview)->owner = self;
    [v addSubview:preview];
    pushButton(@"Cancel", NSMakeRect(410, 12, 84, 26), self, @selector(cancel:), v);
    [pushButton(@"OK", NSMakeRect(504, 12, 84, 26), self, @selector(ok:), v) setKeyEquivalent:@"\r"];

    for (i = 0; i < STYLES; i++) {
        WordArt *w = [[WordArt alloc] init];
        [w setText:@"WordArt"];
        [w takeStyle:i];
        w->size = 26;
        w->art.depth = (w->art.depth + 1) / 2;
        w->art.edge = (w->art.edge + 1) / 2;
        samples[i] = [[w pictureWithin:NSMakeSize(SW - 10, SH - 10) size:NULL] retain];
        [w release];
    }
}

- (void)look
{
    NSSize most = [preview bounds].size;
    [picture release];
    picture = [[word pictureWithin:NSMakeSize(most.width - 12, most.height - 12) size:NULL] retain];
    [preview display];
}

- (void)show /* the word's settings in the controls */
{
    Art *a = &word->art;
    int colours[5], i;
    NSString *points = [NSString stringWithFormat:@"%d", (int)word->size];
    colours[0] = a->c1, colours[1] = a->c2, colours[2] = a->edge_colour, colours[3] = a->shadow_colour, colours[4] = a->side;
    for (i = 0; i < 5; i++)
        [wells[i] setColor:rgb(colours[i])];
    [text setStringValue:word->text];
    [face selectItemAtIndex:word->face];
    if ([size indexOfItemWithTitle:points] < 0)
        [size addItemWithTitle:points];
    [size selectItemWithTitle:points];
    [bold setState:word->bold];
    [italic setState:word->italic];
    [shape selectItemAtIndex:a->shape];
    [fillKind selectItemAtIndex:a->fill];
    [shadow selectItemAtIndex:a->shadow];
    [bend setIntValue:a->bend];
    [edge setIntValue:a->edge];
    [depth setIntValue:a->depth];
    [self look];
}

- (void)changed:(id)sender
{
    Art *a = &word->art;
    [word setText:[text stringValue]];
    word->face = [face indexOfSelectedItem];
    word->size = [[size titleOfSelectedItem] intValue];
    word->bold = [bold state];
    word->italic = [italic state];
    a->shape = [shape indexOfSelectedItem];
    a->fill = [fillKind indexOfSelectedItem];
    a->shadow = [shadow indexOfSelectedItem];
    a->bend = [bend intValue];
    a->edge = [edge intValue];
    a->depth = [depth intValue];
    a->c1 = hexOf([wells[0] color]);
    a->c2 = hexOf([wells[1] color]);
    a->edge_colour = hexOf([wells[2] color]);
    a->shadow_colour = hexOf([wells[3] color]);
    a->side = hexOf([wells[4] color]);
    [self look];
}

- (void)controlTextDidChange:(NSNotification *)n
{
    if ([[text stringValue] length] > 200)
        [text setStringValue:[[text stringValue] substringToIndex:200]];
    [self changed:text];
}

- (void)chooseStyle:(int)i
{
    [word setText:[text stringValue]];
    [word takeStyle:i];
    [self show];
}

- (void)ok:(id)sender
{
    [self changed:sender];
    [NSApp stopModalWithCode:1];
}

- (void)cancel:(id)sender
{
    [NSApp stopModalWithCode:0];
}

- (WordArt *)edit:(WordArt *)w
{
    int code, i;
    if (!panel)
        [self build];
    word = w;
    [self show];
    [panel center];
    [panel makeKeyAndOrderFront:self];
    [text selectText:self];
    code = [NSApp runModalForWindow:panel];
    for (i = 0; i < 5; i++)
        [wells[i] deactivate];
    if ([NSColorPanel sharedColorPanelExists])
        [[NSColorPanel sharedColorPanel] orderOut:self];
    [panel orderOut:self];
    return code == 1 ? w : nil;
}

@end
