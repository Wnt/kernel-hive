/* The canvas: the picture on the screen, the tools, the selection and the text being written. */
#import "kit.h"
#import "faces.h"
#import "paint.h"

/* The order of the pictures in Tools.tiff; tools/makeicons.py draws them. */
typedef enum {
    SELECT, LASSO, ERASER, BUCKET, PICKER, MAGNIFIER, PENCIL, BRUSH, SPRAY, TEXT, LINE, CURVE, FIRST_FIGURE,
    POLYGON = FIRST_FIGURE + FIGURES, TOOLS
} Tool;

typedef enum { OUTLINE, OUTLINE_AND_FILL, FILL } Style;

#define SIZES 5
#define POINTS 200 /* corners of a polygon */
#define STEPS 200  /* of Undo */
#define STEP_BYTES (40 * 1024 * 1024)

typedef struct {
    Pic *pic; /* how that part was before; or the whole picture, when its size changed too */
    int x, y, whole;
} Step;

@interface Canvas : NSView
{
@public
    Pic *pic;
    int zoom, fore, back, size; /* size: 0 to SIZES - 1 */
    Tool tool, lastTool;        /* lastTool: where the picker and the magnifier go back to */
    Style style;
    BOOL grid, soft, seeThrough;
    int face, points; /* of the text */
    BOOL bold, italic;
    id owner;          /* told of changes; see the category below */
    BOOL edited;
@private
    Paint paint;
    BOOL right, painting; /* the other mouse button; a curve or polygon is not finished */
    Pt point[POINTS];
    int count;
    Step undo[STEPS], redo[STEPS];
    int undos, redos;
    /* the selection */
    BOOL selected, floating; /* floating: its pixels are no more in the picture, or not yet */
    Pic *piece, *whole;      /* whole: before it was made larger or smaller */
    unsigned char *mask, *wholeMask;
    int left, top, wide, high;
    Pic *before; /* the picture before the selection came loose */
    int phase;
    /* the text */
    NSMutableString *text; /* nil when none is being written */
    int caret;
    Box frame;
    BOOL blink;
    NSTimer *timer;
}
- (void)setPicture:(Pic *)p; /* takes it; forgets Undo */
- (void)settle;              /* ends what is unfinished: text, curve, polygon, loose selection */
- (void)setTool:(Tool)t;
- (void)setZoom:(int)z;
- (void)lookChanged; /* colour, size or typeface: what is unfinished is drawn again */
- (void)resizeTo:(int)w by:(int)h;
- (void)undo;
- (void)redo;
- (BOOL)canUndo;
- (BOOL)canRedo;
- (BOOL)hasSelection;
- (BOOL)isWriting;
- (void)selectEverything;
- (void)erase;                /* the selection */
- (void)pastePicture:(Pic *)p; /* takes it */
- (Pic *)copyOfSelection;     /* or of the whole picture */
- (void)turn:(int)degrees;    /* these work on the selection, or on the whole picture */
- (void)mirror:(BOOL)upsideDown;
- (void)stretchTo:(int)w by:(int)h;
- (void)selectionSize:(int *)w by:(int *)h;
- (void)effect:(Effect)e;
- (void)clear;
- (void)crop;
- (void)insertText:(NSString *)s;
@end

@interface NSObject (CanvasOwner)
- (void)canvasChanged:(Canvas *)c;                     /* the picture, its size, or the selection */
- (void)canvas:(Canvas *)c pointsAt:(int)x and:(int)y size:(int)w by:(int)h; /* w is 0 when nothing is being sized */
- (void)canvas:(Canvas *)c picked:(int)colour back:(BOOL)b;
- (void)canvasChoseTool:(Canvas *)c;
@end

int lineWidth(Tool t, int size);
