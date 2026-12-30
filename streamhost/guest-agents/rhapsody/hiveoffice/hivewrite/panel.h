/* The WordArt window. */
#import "art.h"

@interface ArtPanel : NSObject
{
    NSPanel *panel;
    NSTextField *text, *notes[3];
    NSPopUpButton *face, *size, *shape, *fillKind, *shadow;
    NSButton *bold, *italic;
    NSSlider *bend, *edge, *depth;
    NSColorWell *wells[5];
    NSView *preview, *gallery;
@public
    WordArt *word;
    NSBitmapImageRep *picture, *samples[STYLES];
}
- (WordArt *)edit:(WordArt *)w; /* nil when the user cancels */
- (void)chooseStyle:(int)i;
@end
