/* The Find and Replace window. */
#import <AppKit/AppKit.h>

@interface FindPanel : NSObject
{
    NSPanel *panel;
    NSTextField *what, *with, *note;
    NSButton *exact;
}
- (void)show;
- (void)next:(id)sender;
@end

@interface NSObject (FindIn) /* what the program does for it */
- (NSTextView *)writing; /* where the insertion point is */
- (void)reveal:(NSRange)r; /* selects it and shows it */
@end
