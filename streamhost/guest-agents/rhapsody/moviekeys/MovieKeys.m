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
#import <stdio.h>
#import <stdlib.h>
#import <string.h>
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
extern void SetMovieBox(void *movie, const Rect *box);
extern void GetMovieGWorld(void *movie, void **port, void **device);
extern void SetMovieGWorld(void *movie, void *port, void *device);
extern void SetMovieDrawingCompleteProc(void *movie, long when, short (*proc)(void *, long), long ref);
extern short NewGWorldFromPtr(void **world, unsigned long format, const Rect *bounds, void *colors, void *device,
                              unsigned long flags, void *base, long rowBytes);
extern void DisposeGWorld(void *world);

typedef struct { void *before[5]; void *controller; void *movie; } Player; /* 0x14 and 0x18 */
typedef void (*Zoom)(id, SEL, double);
typedef void (*Send)(id, SEL, NSEvent *);

extern void _objc_flush_caches(Class);

@interface NSView (QuickTimeView)
- (void)normalSize:(id)sender;
@end

/* NSFramebuffer of Interceptor.framework, as far as it is used here */
@interface ScreenMemory : NSObject
- initFromScreen:(int)screen andMapIfPossible:(BOOL)map;
- (unsigned char *)bitmapData;
- (int)bytesPerRow;
- (int)bitsPerPixel;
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

/* The film is drawn at its own size into `small`, and stretch() puts it on the screen. QuickTime's
 * own stretch to a size that is not double takes about 0.2 s a picture and starves the sound. */
#define MOST 1600
static unsigned *small, *screenBase;
static int smallWide, smallHigh, bigWide, bigHigh, bigLeft, bigTop, screenRow;
static void *world, *oldPort, *oldDevice;
static short at[MOST], part[MOST];

static void blend(unsigned *to, const unsigned *a, const unsigned *b, int f, int n)
{
    int g = 256 - f;
    if (!f) memcpy(to, a, n * 4);
    else while (n--) {
        unsigned p = *a++, q = *b++;
        *to++ = ((((p & 0xff00ff) * g + (q & 0xff00ff) * f) >> 8) & 0xff00ff)
            | ((((p >> 8) & 0xff) * g + ((q >> 8) & 0xff) * f) & 0xff00);
    }
}

static void widen(unsigned *to, const unsigned *from)
{
    int x;
    for (x = 0; x < bigWide; x++) {
        unsigned p = from[at[x]], q = from[at[x] + 1];
        int f = part[x], g = 256 - f;
        to[x] = ((((p & 0xff00ff) * g + (q & 0xff00ff) * f) >> 8) & 0xff00ff)
            | ((((p >> 8) & 0xff) * g + ((q >> 8) & 0xff) * f) & 0xff00);
    }
}

static short stretch(void *movie, long ref)
{
    static unsigned rows[2][MOST], shown;
    unsigned sum = 0, *from = small, *end = small + (smallWide + 1) * smallHigh;
    unsigned *up = rows[0], *down = rows[1], *swap;
    int y, have = -2;
    if (!world) return 0;
    while (from < end) sum = (sum << 1 | sum >> 31) + *from++;
    if (movie && sum == shown) return 0; /* QuickTime calls 30 times a second for a still picture too */
    shown = sum;
    for (y = 0; y < bigHigh; y++) {
        int place = y * ((smallHigh - 1) * 256) / (bigHigh - 1), row = place >> 8;
        if (row >= smallHigh - 1) { row = smallHigh - 2; place = (row << 8) + 255; }
        if (row != have) {
            if (row == have + 1) { swap = up; up = down; down = swap; }
            else widen(up, small + row * (smallWide + 1));
            widen(down, small + (row + 1) * (smallWide + 1));
            have = row;
        }
        blend((unsigned *)((char *)screenBase + (bigTop + y) * screenRow) + bigLeft, up, down, place & 255, bigWide);
    }
    return 0;
}

static BOOL stretchTo(void *movie, int wide, int high, int left, int top, int filmWide, int filmHigh)
{
    static ScreenMemory *direct; /* the screen's own memory, through the window server's framework */
    Rect box;
    int x;
    if (!direct) direct = [[objc_getClass("NSFramebuffer") alloc] initFromScreen:0 andMapIfPossible:YES];
    screenBase = (unsigned *)[direct bitmapData];
    screenRow = [direct bytesPerRow];
    if ([direct bitsPerPixel] != 32 || !screenBase || wide > MOST || filmWide < 2 || filmHigh < 2) return NO;
    smallWide = filmWide; smallHigh = filmHigh; bigWide = wide; bigHigh = high; bigLeft = left; bigTop = top;
    small = calloc((filmWide + 1) * filmHigh, 4);
    box.top = box.left = 0; box.right = filmWide; box.bottom = filmHigh;
    x = small ? NewGWorldFromPtr(&world, 'BGRA', &box, NULL, NULL, 0, small, (filmWide + 1) * 4) : -1;
    if (x || !world) { free(small); world = NULL; return NO; }
    for (x = 0; x < wide; x++) {
        int place = x * ((filmWide - 1) * 256) / (wide - 1);
        at[x] = place >> 8;
        part[x] = place & 255;
    }
    GetMovieGWorld(movie, &oldPort, &oldDevice);
    SetMovieGWorld(movie, world, NULL);
    SetMovieBox(movie, &box);
    SetMovieDrawingCompleteProc(movie, 0, stretch, 0);
    return YES;
}

static void stretchEnd(void *movie)
{
    if (!world) return;
    if (movie) {
        SetMovieDrawingCompleteProc(movie, 0, NULL, 0);
        SetMovieGWorld(movie, oldPort, oldDevice);
    }
    DisposeGWorld(world);
    free(small);
    world = NULL;
}

/* A film that stands still paints itself only when it is asked to. */
static void paint(Player *player)
{
    UpdateMovie(player->movie);
    MoviesTask(player->movie, 0);
    stretch(NULL, 0);
}

static void leave(void)
{
    Player *player;
    if (!fullFilm) return;
    player = playerOf(fullFilm);
    stretchEnd(player ? player->movie : NULL);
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
    int wide, high, filmWide, filmHigh;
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
    filmWide = wide = film.right - film.left;
    filmHigh = high = film.bottom - film.top;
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
    stretchTo(player->movie, wide, high, film.left, film.top, filmWide, filmHigh);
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
