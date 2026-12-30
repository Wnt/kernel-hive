/* MovieKeys: makes the full screen of DR2's QuickTimePlayer usable.
 *
 * As it came, "Full Screen" stretched the film to the shape of the screen, painted it over
 * everything past the window server (which left a square of the menu where the pointer had
 * been), took no notice of Esc or the space bar, and kept the last picture up when the
 * film had ended, which looks like a machine that has stopped. Command-1 was the way back.
 *
 * mk.sh adds this library to the ones that the player loads. The film keeps its shape on a
 * black screen, Esc goes back to normal size, the space bar plays and pauses, and a film
 * that ends goes back to its window.
 */
#import <AppKit/AppKit.h>
#import <objc/objc-class.h>
#import <objc/objc-runtime.h>

/* QuickTime's own calls, in QTML.framework, which has no headers in DR2 */
typedef struct { short top, left, bottom, right; } Rect;
enum { mcActionPlay = 8 };
extern long GetMovieRate(void *movie);
extern unsigned char IsMovieDone(void *movie);
extern void GetMovieBox(void *movie, Rect *box);
extern void GetMovieNaturalBoundsRect(void *movie, Rect *bounds);
extern long MCDoAction(void *controller, short action, void *value);
extern long MCSetVisible(void *controller, unsigned char visible);
extern long MCSetControllerBoundsRect(void *controller, const Rect *bounds);
extern short UpdateMovie(void *movie);
extern void MoviesTask(void *movie, long most);

typedef struct { void *before[5]; void *controller; void *movie; } Player; /* 0x14 and 0x18 */
typedef void (*Zoom)(id, SEL, double);
typedef void (*Send)(id, SEL, NSEvent *);

extern void _objc_flush_caches(Class);

@interface NSView (QuickTimeView)
- (void)normalSize:(id)sender;
@end

@interface MovieKeys : NSObject
@end

@interface BlackView : NSView
@end

@implementation BlackView
- (BOOL)isOpaque { return YES; }
- (void)drawRect:(NSRect)rect
{
    [[NSColor blackColor] set];
    NSRectFill(rect);
}
@end

static Send sendEvent;
static Zoom resizeWithZoom;
static NSView *fullFilm; /* the film that is on the full screen */
static BOOL wasPlaying;
static int paintAgain;   /* looks left: the window server blackens the screen in its own time */

static NSView *filmIn(NSView *view)
{
    NSEnumerator *all;
    NSView *found;
    if ([view isKindOfClass:objc_getClass("QuickTimeView")]) return view;
    all = [[view subviews] objectEnumerator];
    while ((view = [all nextObject]))
        if ((found = filmIn(view))) return found;
    return nil;
}

static Player *playerOf(NSView *film)
{
    void *player = NULL;
    if (film) object_getInstanceVariable(film, "_private", &player);
    return player && ((Player *)player)->movie && ((Player *)player)->controller ? player : NULL;
}

/* A film that stands still paints itself only when it is asked to. */
static void paint(Player *player)
{
    UpdateMovie(player->movie);
    MoviesTask(player->movie, 0);
}

static void leave(void)
{
    if (!fullFilm) return;
    fullFilm = nil;
    [NSCursor setHiddenUntilMouseMoves:NO];
}

static void newResizeWithZoom(NSView *self, SEL sel, double zoom)
{
    Player *player = playerOf(self);
    NSRect screen = [[NSScreen mainScreen] frame];
    Rect film, box;
    NSEnumerator *all;
    NSWindow *window;
    int wide, high;
    float scale;

    if (zoom || !player) {
        BOOL back = self == fullFilm;
        leave();
        if (back && player) MCSetVisible(player->controller, 1);
        resizeWithZoom(self, sel, zoom);
        return;
    }
    if (fullFilm) return;
    [NSCursor setHiddenUntilMouseMoves:YES];
    fullFilm = self;
    resizeWithZoom(self, sel, zoom);
    all = [[NSApp windows] objectEnumerator];
    while ((window = [all nextObject]))
        if ([window isVisible] && NSEqualRects([window frame], screen)) break;
    [window setContentView:[[[BlackView alloc] initWithFrame:screen] autorelease]];

    GetMovieNaturalBoundsRect(player->movie, &film);
    wide = film.right - film.left;
    high = film.bottom - film.top;
    scale = MIN(NSWidth(screen) / wide, NSHeight(screen) / high);
    wide = (int)(wide * scale) & ~3;
    high = (int)(high * scale) & ~1;
    film.left = ((int)NSWidth(screen) - wide) / 2;
    film.top = ((int)NSHeight(screen) - high) / 2;
    film.right = film.left + wide;
    film.bottom = film.top + high;
    MCSetVisible(player->controller, 0);
    MCSetControllerBoundsRect(player->controller, &film);
    GetMovieBox(player->movie, &box); /* the hidden controls still keep their strip */
    film.bottom += high - (box.bottom - box.top);
    MCSetControllerBoundsRect(player->controller, &film);
    [window display]; /* the player's own window over the screen is grey */
    PSWait();
    paint(player);
    paintAgain = 6;
}

static void newSendEvent(id self, SEL sel, NSEvent *event)
{
    /* Close, Quit or Open under the full screen would leave it up with nothing on it. */
    if (fullFilm && [event type] == NSKeyDown && ([event modifierFlags] & NSCommandKeyMask))
        [fullFilm normalSize:nil];
    if ([event type] == NSKeyDown && [[event characters] length] == 1
        && !([event modifierFlags] & (NSCommandKeyMask | NSControlKeyMask | NSAlternateKeyMask))) {
        NSView *film = fullFilm ? fullFilm : filmIn([[self keyWindow] contentView]);
        Player *player = playerOf(film);
        unichar key = [[event characters] characterAtIndex:0];
        if (fullFilm && key == 27) {
            [film normalSize:nil];
            return;
        }
        if (player && key == ' ') {
            if (![event isARepeat])
                MCDoAction(player->controller, mcActionPlay, (void *)(GetMovieRate(player->movie) ? 0 : 0x10000));
            return;
        }
    }
    sendEvent(self, sel, event);
}

static IMP swap(const char *class, SEL sel, IMP to)
{
    Method method = class_getInstanceMethod(objc_getClass(class), sel);
    IMP was = method->method_imp;
    method->method_imp = to;
    _objc_flush_caches(objc_getClass(class));
    return was;
}

@implementation MovieKeys

+ (void)load
{
    NSAutoreleasePool *pool = [NSAutoreleasePool new];
    sendEvent = (Send)swap("NSApplication", @selector(sendEvent:), (IMP)newSendEvent);
    resizeWithZoom = (Zoom)swap("QuickTimeView", @selector(resizeWithZoom:), (IMP)newResizeWithZoom);
    [NSTimer scheduledTimerWithTimeInterval:0.25 target:self selector:@selector(look:)
                                   userInfo:nil repeats:YES];
    [pool release];
}

+ (void)look:(NSTimer *)timer
{
    Player *player;
    BOOL playing;
    if (!fullFilm) return;
    player = playerOf(fullFilm);
    playing = player && GetMovieRate(player->movie);
    if (paintAgain) {
        paintAgain--;
        if (player && !playing) paint(player);
    }
    if (wasPlaying && !playing && player && IsMovieDone(player->movie)) [fullFilm normalSize:nil];
    wasPlaying = playing;
}

@end
