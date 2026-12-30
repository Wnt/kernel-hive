/* HiveCut: the parts of the program that use AppKit. */
#import <AppKit/AppKit.h>
#import "edit.h"

typedef struct {
    int media, in, len;
    char name[48];
    int silent; /* leave its sound track out */
} Item; /* one picture in the clip library */

@class Timeline, Monitor, Library, Player, NXPlayStream, Desk, Heading, Counter;

@interface App : NSObject
{
@public
    Edit *project, *preview; /* preview: the library clip that the monitor shows */
    Edit *shown;             /* one of the two */
    int at[2];               /* the playhead in each */
    NSWindow *window;
    Timeline *timeline;
    Monitor *monitor;
    Library *library;
    Player *player;
    NSTextField *titleText, *levelLabel, *volumeLabel, *fadeInLabel, *fadeOutLabel;
    NSSlider *zoom, *level, *volume, *fadeIn, *fadeOut;
    NSPopUpButton *layout, *transition;
    NSButton *playButton, *snapButton, *importButton;
    NSView *heads, *transport, *inspector, *editTools, *zoomTools;
    NSScrollView *libraryScroll, *timelineScroll;
    Desk *desk;
    Heading *clipsHead, *what, *inspectorHead, *timelineHead;
    Counter *clock;
    id tuning; /* the slider whose moves are one step of Undo */
    NSMutableArray *undo, *redo;
    NSString *path;
    BOOL fitted; /* the whole project is in view, and stays so when the window changes */
    Item items[128];
    int itemCount;
    Clip clipboard[32];
    int copied;
    BOOL snap;
}
- (void)build;
- (void)buildWindow;
- (void)refreshClock;
- (void)loadFolder:(NSString *)folder;
- (BOOL)openProject:(NSString *)file;
- (int)frame;
- (void)goTo:(int)frame;    /* stops, and moves the playhead of what the monitor shows */
- (void)showPlaying:(BOOL)on;
- (void)showFrame:(int)frame;
- (const char *)nameOf:(const Clip *)c; /* the library's name for that part of the movie */
- (void)showProject;
- (void)showItem:(int)i;
- (void)keep;               /* before a change: remembers the project for Undo */
- (void)changed;            /* after a change */
- (void)selectionChanged;
- (int)insertItem:(int)i at:(int)frame track:(int)track; /* the frame after it */
- (void)appendItem:(int)i; /* at the playhead, which moves on */
- (int)snapped:(int)frame except:(int)link;
- (void)togglePlay:(id)sender;
@end

extern App *app;
NSString *timecode(int frame);
NSBitmapImageRep *thumbnail(int media, int frame, int w, int h);
void paintFlipped(NSBitmapImageRep *rep, float x, float y);

/* The order of the pictures in Icons.tiff; tools/makeicons.py draws them. */
enum {
    START_ICON, BEFORE_ICON, PLAY_ICON, STOP_ICON, AFTER_ICON, END_ICON, SPLIT_ICON, DELETE_ICON, UNDO_ICON, REDO_ICON,
    SNAP_ICON, OUT_ICON, IN_ICON, WHOLE_ICON, TITLE_ICON, MAKE_ICON, IMPORT_ICON, EYE_ICON, EYE_OFF_ICON, SPEAKER_ICON,
    SPEAKER_OFF_ICON, FILM_ICON
};

NSColor *rgb(int hex);
NSDictionary *look(int hex, float size); /* the system's font in that colour */
NSDictionary *boldLook(int hex, float size);
void fill(int hex, float x, float y, float w, float h);
void bevel(NSRect r, int light, int dark);
void drawIcon(int icon, float x, float y);
NSButton *toolButton(int icon, NSString *title, NSString *tip, NSRect r, SEL action, NSView *in);
NSButton *pushButton(NSString *title, NSRect r, id target, SEL action, NSView *in);
NSTextField *label(NSString *text, NSRect r, NSView *in);

@interface ToolCell : NSButtonCell
{
    int icon;
    BOOL down;
}
- (void)setIcon:(int)i;
@end

@interface Heading : NSView
{
    NSString *text;
}
- (void)setStringValue:(NSString *)s;
@end

@interface Counter : NSView
{
    int frames;
}
- (void)setFrames:(int)f;
@end

#define PANELS 4 /* library, monitor, inspector, timeline */

@interface Desk : NSView
{
    NSRect panels[PANELS];
}
- (void)setPanel:(int)i to:(NSRect)r;
@end

@interface Timeline : NSView
{
@public
    double scale;      /* points per frame */
    int ghostTrack, ghostStart, ghostLen; /* where a dragged clip would land; len 0 is none */
}
- (void)resize;
- (void)setScale:(double)s;
- (void)movePlayheadFrom:(int)old to:(int)new;
- (void)revealPlayhead;
- (int)trackAt:(float)y;
- (int)frameAt:(float)x;
- (NSRect)trackRect:(int)t;
@end

@interface TrackHeads : NSView
@end

@interface Monitor : NSView
{
    NSBitmapImageRep *rep;
    int w, h;   /* rep's size: the view's */
    int *column; /* for each x of the view: which source pixel, and how much of the next one (of 256) */
    unsigned char *small, *line[2];
}
- (void)show; /* draws the current frame now */
@end

@interface Library : NSView
{
@public
    int selected;
}
- (void)resize;
@end

@interface Player : NSObject
{
    NSTimer *timer;
    id device;
    NXPlayStream *card, *stream; /* card: made once and kept; stream: the same while playing, or nil without sound */
    double began;  /* the time at which frame `first` was heard */
    int first, queued, buffers, firstTag, drawn, done;
@public
    BOOL playing;
}
- (void)play;
- (void)stop;
@end
