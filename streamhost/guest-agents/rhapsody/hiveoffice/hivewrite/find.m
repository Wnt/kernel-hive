#import "find.h"
#import "kit.h"

@implementation FindPanel

- (void)build
{
    NSView *v;
    NSButton *b;
    panel = [[NSPanel alloc] initWithContentRect:NSMakeRect(0, 0, 420, 148) styleMask:NSTitledWindowMask | NSClosableWindowMask
                                         backing:NSBackingStoreBuffered defer:NO];
    [panel setTitle:@"Find and Replace"];
    [panel setReleasedWhenClosed:NO];
    [panel setHidesOnDeactivate:YES];
    v = [panel contentView];
    label(@"Find:", NSMakeRect(12, 115, 90, 16), v);
    what = field(@"", NSMakeRect(104, 112, 304, 22), nil, NULL, v);
    label(@"Replace with:", NSMakeRect(12, 85, 90, 16), v);
    with = field(@"", NSMakeRect(104, 82, 304, 22), nil, NULL, v);
    [what setNextText:with];
    [with setNextText:what];
    exact = [[[NSButton alloc] initWithFrame:NSMakeRect(102, 56, 130, 20)] autorelease];
    [exact setButtonType:NSSwitchButton];
    [exact setTitle:@"Match case"];
    [v addSubview:exact];
    note = label(@"", NSMakeRect(236, 58, 172, 16), v);
    pushButton(@"Replace All", NSMakeRect(104, 14, 96, 28), self, @selector(replaceAll:), v);
    pushButton(@"Replace", NSMakeRect(208, 14, 90, 28), self, @selector(replace:), v);
    b = pushButton(@"Find Next", NSMakeRect(306, 14, 102, 28), self, @selector(next:), v);
    [panel setDefaultButtonCell:[b cell]];
}

- (void)show
{
    NSRect w = [[[[NSApp delegate] writing] window] frame];
    if (!panel) { /* beside the page, off the text */
        float x = NSMidX(w) + 320, most = [[NSScreen mainScreen] frame].size.width - 440;
        [self build];
        [panel setFrameOrigin:NSMakePoint((int)(x < most ? x : most), NSMinY(w) + 40)];
    }
    [note setStringValue:@""];
    [panel makeKeyAndOrderFront:self];
    [what selectText:self];
}

- (NSRange)in:(NSString *)s from:(int)i to:(int)end
{
    return [s rangeOfString:[what stringValue] options:[exact state] ? 0 : NSCaseInsensitiveSearch
                      range:NSMakeRange(i, end - i)];
}

- (void)next:(id)sender
{
    NSTextView *v = [[NSApp delegate] writing];
    NSString *s = [v string];
    int from = NSMaxRange([v selectedRange]);
    NSRange r;
    if (![[what stringValue] length])
        return;
    [note setStringValue:@""];
    r = [self in:s from:from to:[s length]];
    if (!r.length && (r = [self in:s from:0 to:[s length]]).length)
        [note setStringValue:@"From the beginning again"];
    if (r.length)
        [[NSApp delegate] reveal:r];
    else {
        [note setStringValue:@"Not found"];
        NSBeep();
    }
}

- (void)replace:(id)sender /* the match that is selected; then the next one */
{
    NSTextView *v = [[NSApp delegate] writing];
    NSRange now = [v selectedRange];
    if (now.length && [[what stringValue] length] &&
        NSEqualRanges([self in:[v string] from:now.location to:NSMaxRange(now)], now) &&
        [v shouldChangeTextInRange:now replacementString:[with stringValue]]) {
        [[v textStorage] replaceCharactersInRange:now withString:[with stringValue]];
        [v didChangeText];
        [v setSelectedRange:NSMakeRange(now.location + [[with stringValue] length], 0)];
    }
    [self next:sender];
}

- (void)replaceAll:(id)sender /* in one step, so that one Undo takes it back */
{
    NSTextView *v = [[NSApp delegate] writing];
    NSTextStorage *t = [v textStorage];
    NSMutableAttributedString *m = [[[NSMutableAttributedString alloc] initWithAttributedString:t] autorelease];
    NSRange r, all = NSMakeRange(0, [t length]);
    int i = 0, n = 0;
    if (![[what stringValue] length])
        return;
    while ((r = [self in:[m string] from:i to:[m length]]).length) {
        [m replaceCharactersInRange:r withString:[with stringValue]];
        i = r.location + [[with stringValue] length];
        n++;
    }
    if (n && [v shouldChangeTextInRange:all replacementString:[m string]]) {
        [t replaceCharactersInRange:all withAttributedString:m];
        [v didChangeText];
        [[NSApp delegate] reveal:NSMakeRange(i, 0)];
    }
    [note setStringValue:n ? [NSString stringWithFormat:@"%d replaced", n] : @"Not found"];
    if (!n)
        NSBeep();
}

@end
