/*--------------------------------------------------------------------------
**  window_tubes.c - the two round tubes of the dd60A console, for DtCyber.
**
**  Takes the place of DtCyber's window_x11.c (same functions, see proto.h).
**  One borderless X11 window, twice as wide as high: the left tube is the left
**  half and the right tube the right half. Each has the 512 x 512 positions of
**  the real raster, drawn as spots of light that stay a moment and then fade,
**  so a picture that the peripheral processor draws anew stands still.
**
**  Environment:  KH_TUBE       side of one tube in pixels (960)
**                KH_TUBE_TEXT  file that gets both screens as text, for tests
**
**  This file is part of the museum's build of DtCyber and is, like DtCyber,
**  free software under the GNU General Public License version 3.
**--------------------------------------------------------------------------*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/keysym.h>
#include "const.h"
#include "types.h"
#include "proto.h"

#define Raster     512
#define Frames     25          /* pictures a second */
#define Hold       3           /* frames a spot stays at full light after it was last drawn: Hold to 2 * Hold */
#define ListSize   40000
#define Keys       256
#define Cols       64
#define Rows       64

typedef struct { u8 w, h; i16 x, y; u8 *a; } Stamp;    /* light of one character or dot */
typedef struct { u16 x, y; u8 font, ch; } Item;

/*
**  Five columns a character, lowest bit at the top.
*/
static const struct { char ch; u8 col[5]; } glyphs[] =
    {
    { 'A', { 0x7E, 0x11, 0x11, 0x11, 0x7E } }, { 'B', { 0x7F, 0x49, 0x49, 0x49, 0x36 } }, { 'C', { 0x3E, 0x41, 0x41, 0x41, 0x22 } },
    { 'D', { 0x7F, 0x41, 0x41, 0x22, 0x1C } }, { 'E', { 0x7F, 0x49, 0x49, 0x49, 0x41 } }, { 'F', { 0x7F, 0x09, 0x09, 0x09, 0x01 } },
    { 'G', { 0x3E, 0x41, 0x49, 0x49, 0x7A } }, { 'H', { 0x7F, 0x08, 0x08, 0x08, 0x7F } }, { 'I', { 0x00, 0x41, 0x7F, 0x41, 0x00 } },
    { 'J', { 0x20, 0x40, 0x41, 0x3F, 0x01 } }, { 'K', { 0x7F, 0x08, 0x14, 0x22, 0x41 } }, { 'L', { 0x7F, 0x40, 0x40, 0x40, 0x40 } },
    { 'M', { 0x7F, 0x02, 0x0C, 0x02, 0x7F } }, { 'N', { 0x7F, 0x04, 0x08, 0x10, 0x7F } }, { 'O', { 0x3E, 0x41, 0x41, 0x41, 0x3E } },
    { 'P', { 0x7F, 0x09, 0x09, 0x09, 0x06 } }, { 'Q', { 0x3E, 0x41, 0x51, 0x21, 0x5E } }, { 'R', { 0x7F, 0x09, 0x19, 0x29, 0x46 } },
    { 'S', { 0x46, 0x49, 0x49, 0x49, 0x31 } }, { 'T', { 0x01, 0x01, 0x7F, 0x01, 0x01 } }, { 'U', { 0x3F, 0x40, 0x40, 0x40, 0x3F } },
    { 'V', { 0x1F, 0x20, 0x40, 0x20, 0x1F } }, { 'W', { 0x3F, 0x40, 0x38, 0x40, 0x3F } }, { 'X', { 0x63, 0x14, 0x08, 0x14, 0x63 } },
    { 'Y', { 0x07, 0x08, 0x70, 0x08, 0x07 } }, { 'Z', { 0x61, 0x51, 0x49, 0x45, 0x43 } }, { '0', { 0x3E, 0x51, 0x49, 0x45, 0x3E } },
    { '1', { 0x00, 0x42, 0x7F, 0x40, 0x00 } }, { '2', { 0x42, 0x61, 0x51, 0x49, 0x46 } }, { '3', { 0x21, 0x41, 0x45, 0x4B, 0x31 } },
    { '4', { 0x18, 0x14, 0x12, 0x7F, 0x10 } }, { '5', { 0x27, 0x45, 0x45, 0x45, 0x39 } }, { '6', { 0x3C, 0x4A, 0x49, 0x49, 0x30 } },
    { '7', { 0x01, 0x71, 0x09, 0x05, 0x03 } }, { '8', { 0x36, 0x49, 0x49, 0x49, 0x36 } }, { '9', { 0x06, 0x49, 0x49, 0x29, 0x1E } },
    { '.', { 0x00, 0x60, 0x60, 0x00, 0x00 } }, { ',', { 0x00, 0x50, 0x30, 0x00, 0x00 } }, { '=', { 0x14, 0x14, 0x14, 0x14, 0x14 } },
    { '-', { 0x08, 0x08, 0x08, 0x08, 0x08 } }, { '+', { 0x08, 0x08, 0x3E, 0x08, 0x08 } }, { '*', { 0x14, 0x08, 0x3E, 0x08, 0x14 } },
    { '/', { 0x20, 0x10, 0x08, 0x04, 0x02 } }, { '(', { 0x00, 0x1C, 0x22, 0x41, 0x00 } }, { ')', { 0x00, 0x41, 0x22, 0x1C, 0x00 } },
    };

static Display         *disp;
static Window          window;
static GC              gc;
static XImage          *image;
static pthread_t       thread;
static pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;
static volatile bool   active;

static int             side = 960;
static double          unit, margin;
static Stamp           stamps[4][128];             /* dot, small, medium, large */
static u8              *light, *fresh, *before;   /* both tubes, 2 * side wide */
static u32             colour[256];

static Item            *list;
static u32             listEnd;
static u8              font;
static i32             curX = -1, curY = -1;

static u8              keys[Keys];
static volatile u32    keyIn, keyOut;

static char            *textFile;
static char            text[2][Rows][Cols + 1];

extern volatile bool   opTyping;                   /* operator.c: "enter_keys" is at work */

static void *windowThread(void *param);

/*--------------------------------------------------------------------------
**  Purpose:        The light that a character of one size leaves.
**------------------------------------------------------------------------*/
static void makeStamp(Stamp *s, const u8 *col, double step, double rise, double spot)
    {
    int    n     = col == NULL ? 1 : 5, m = col == NULL ? 1 : 7;
    double reach = spot * 3;
    double *sum;

    s->x = (i16)floor(-reach);
    s->y = (i16)floor(-reach);
    s->w = (u8)ceil((n - 1) * step + 2 * reach + 2);
    s->h = (u8)ceil((m - 1) * rise + 2 * reach + 2);
    sum  = calloc((size_t)s->w * s->h, sizeof(double));
    s->a = malloc((size_t)s->w * s->h);
    for (int i = 0; i < n; i++)
        {
        for (int j = 0; j < m; j++)
            {
            if (col != NULL && ((col[i] >> j) & 1) == 0)
                {
                continue;
                }
            for (int y = 0; y < s->h; y++)
                {
                for (int x = 0; x < s->w; x++)
                    {
                    double dx = x + s->x - i * step, dy = y + s->y - j * rise;
                    double r2 = (dx * dx + dy * dy) / (spot * spot);
                    sum[y * s->w + x] += 1.15 * exp(-r2) + 0.10 * exp(-r2 / 5);
                    }
                }
            }
        }
    for (int i = 0; i < s->w * s->h; i++)
        {
        s->a[i] = (u8)(sum[i] >= 1 ? 255 : sum[i] * 255);
        }
    free(sum);
    }

/*--------------------------------------------------------------------------
**  Purpose:        Open the window and start the thread that owns it.
**------------------------------------------------------------------------*/
void windowInit(void)
    {
    char                 *p = getenv("KH_TUBE");
    XSetWindowAttributes at;
    static const char    title[] = "CDC 6600 console";

    XInitThreads();
    disp = XOpenDisplay(0);
    if (disp == NULL)
        {
        logDtError(LogErrorLocation, "Could not open display\n");
        exit(1);
        }
    if (p != NULL && atoi(p) >= 256 && atoi(p) <= 1536)
        {
        side = atoi(p);
        }
    textFile = getenv("KH_TUBE_TEXT");

    /*
    **  The manual gives a raster of 10 in on a round glass of which 264 mm is seen.
    **  That would cut the ends off the first and last lines of the system's own
    **  displays, so an engineer must have turned the size down. So does this.
    */
    unit   = side * 0.835 / Raster;
    margin = (side - unit * Raster) / 2;

    makeStamp(&stamps[0][0], NULL, 0, 0, fmax(0.75, 0.62 * unit));
    for (int size = 1; size <= 3; size++)
        {
        double step = unit * (4 << size) / 8;

        for (size_t i = 0; i < sizeof(glyphs) / sizeof(glyphs[0]); i++)
            {
            makeStamp(&stamps[size][(int)glyphs[i].ch], glyphs[i].col, 1.15 * step, step, fmax(0.72, step * (size == 1 ? 0.50 : 0.42)));
            }
        }

    /*
    **  From dark glass to the green of the phosphor.
    */
    for (int i = 0; i < 256; i++)
        {
        double l = i / 255.0;
        int    r = (int)(9 + 172 * pow(l, 1.9)), g = (int)(17 + 238 * pow(l, 0.95)), b = (int)(12 + 180 * pow(l, 1.6));

        colour[i] = ((u32)r << 16) | ((u32)g << 8) | (u32)b;
        }

    light = calloc((size_t)2 * side * side, 1);
    fresh  = calloc((size_t)2 * side * side, 1);
    before = calloc((size_t)2 * side * side, 1);
    list  = malloc(sizeof(Item) * ListSize);
    memset(text, ' ', sizeof(text));

    window = XCreateSimpleWindow(disp, DefaultRootWindow(disp), 0, 0, 2 * side, side, 0, 0, 0);
    at.override_redirect = True;
    XChangeWindowAttributes(disp, window, CWOverrideRedirect, &at);
    XStoreName(disp, window, title);
    XSelectInput(disp, window, KeyPressMask | StructureNotifyMask);
    gc    = XCreateGC(disp, window, 0, 0);
    image = XCreateImage(disp, DefaultVisual(disp, DefaultScreen(disp)), (unsigned)DefaultDepth(disp, DefaultScreen(disp)), ZPixmap, 0,
                         malloc((size_t)8 * side * side), (unsigned)(2 * side), (unsigned)side, 32, 0);
    if (image == NULL || image->bits_per_pixel != 32)
        {
        logDtError(LogErrorLocation, "The tubes need a display with 32 bits a pixel\n");
        exit(1);
        }
    XMapRaised(disp, window);
    active = TRUE;
    pthread_create(&thread, NULL, windowThread, NULL);
    }

void windowSetFont(u8 size)
    {
    font = size;
    }

void windowSetX(u16 x)
    {
    curX = x;
    }

void windowSetY(u16 y)
    {
    curY = 0777 - y;
    }

/*--------------------------------------------------------------------------
**  Purpose:        One character or dot at the present place.
**------------------------------------------------------------------------*/
void windowQueue(u8 ch)
    {
    if (keyOut != keyIn && ppKeyIn == 0)
        {
        ppKeyIn = (char)keys[keyOut % Keys];
        keyOut++;
        }
    if (curX < 0 || curY < 0)
        {
        return;
        }
    if (ch != 0 && ch != ' ')
        {
        pthread_mutex_lock(&mutex);
        if (listEnd < ListSize)
            {
            list[listEnd++] = (Item){ (u16)curX, (u16)curY, font, ch };
            }
        pthread_mutex_unlock(&mutex);
        }
    curX += font;
    }

void windowTerminate(void)
    {
    if (active)
        {
        active = FALSE;
        pthread_join(thread, NULL);
        }
    }

/*--------------------------------------------------------------------------
**  Purpose:        Lay one item's light on its tube.
**------------------------------------------------------------------------*/
static void draw(const Item *it)
    {
    int         tube = it->x >= OffRightScreen;
    int         size = it->font == FontLarge ? 3 : it->font == FontMedium ? 2 : it->font == FontSmall ? 1 : 0;
    double      x    = it->x - (tube ? OffRightScreen : OffLeftScreen);
    const Stamp *s   = &stamps[size][size == 0 ? 0 : it->ch & 0x7F];
    int         px, py;

    if (s->a == NULL || x < 0 || x >= Raster)
        {
        return;
        }

    /*
    **  A character stands on its line, a dot lies on it.
    */
    px = (int)lround(margin + x * unit) + s->x;
    py = (int)lround(margin + it->y * unit - (size == 0 ? 0 : 6 * unit * (4 << size) / 8)) + s->y;
    for (int j = 0; j < s->h; j++)
        {
        if (py + j < 0 || py + j >= side)
            {
            continue;
            }
        for (int i = 0; i < s->w; i++)
            {
            u8 a = s->a[j * s->w + i];

            if (a > 2 && px + i >= 0 && px + i < side)
                {
                size_t at = (size_t)(py + j) * 2 * side + tube * side + px + i;

                if (fresh[at] < a)
                    {
                    fresh[at] = a;
                    }
                }
            }
        }
    if (size != 0)
        {
        text[tube][it->y * Rows / Raster][(int)x / 8] = (char)it->ch;
        }
    }

static void writeText(void)
    {
    char name[512];
    FILE *f;

    snprintf(name, sizeof(name), "%s.new", textFile);
    if ((f = fopen(name, "w")) != NULL)
        {
        for (int t = 0; t < 2; t++)
            {
            fprintf(f, "%s\n", t ? "== right" : "== left");
            for (int r = 0; r < Rows; r++)
                {
                int n = Cols;

                while (n > 0 && text[t][r][n - 1] == ' ')
                    {
                    n--;
                    }
                if (n > 0)
                    {
                    fprintf(f, "%.*s\n", n, text[t][r]);
                    }
                }
            }
        fclose(f);
        rename(name, textFile);
        }
    memset(text, ' ', sizeof(text));
    }

/*--------------------------------------------------------------------------
**  Purpose:        Window thread: the keys in, a picture out.
**------------------------------------------------------------------------*/
static void *windowThread(void *param)
    {
    Item   *now   = malloc(sizeof(Item) * ListSize);
    size_t pixels = (size_t)2 * side * side;
    u32    *out   = (u32 *)image->data;
    u32    n, frame = 0, typed = 0;
    bool   ready;
    XEvent event;
    KeySym key;
    char   got[8];
    bool   empty = TRUE;

    while (active)
        {
        /*
        **  The visitor's keys count when the start is over: the time and AUTO typed.
        */
        if (opTyping)
            {
            typed = frame + Frames;
            }
        ready = typed != 0 && frame > typed;

        while (XPending(disp))
            {
            XNextEvent(disp, &event);
            if (event.type == MapNotify)
                {
                XSetInputFocus(disp, window, RevertToParent, CurrentTime);
                }
            if (event.type == KeyPress && ready && XLookupString(&event.xkey, got, sizeof(got), &key, NULL) == 1 && keyIn - keyOut < Keys - 1)
                {
                char c = got[0] == 0x7F || got[0] == 0x1B ? '[' : got[0];

                /*
                **  A line that was refused stays on the screen until the erase key is
                **  pressed. The first key of the next line presses it, for the visitor,
                **  and takes away blanks before the line too, which make it a wrong one.
                */
                if (empty && c > ' ' && c != '[')
                    {
                    keys[keyIn++ % Keys] = '[';
                    }
                keys[keyIn++ % Keys] = (u8)c;
                empty                = c == '\r' || c == '[' || (empty && c == ' ');
                }
            }

        pthread_mutex_lock(&mutex);
        n = listEnd;
        memcpy(now, list, n * sizeof(Item));
        listEnd = 0;
        pthread_mutex_unlock(&mutex);

        for (u32 i = 0; i < n; i++)
            {
            draw(&now[i]);
            }
        for (size_t i = 0; i < pixels; i++)
            {
            u8 goal = fresh[i] > before[i] ? fresh[i] : before[i];
            u8 fade = (u8)(light[i] * 150 >> 8);

            light[i] = goal > fade ? goal : fade;
            }
        for (size_t i = 0; i < pixels; i++)
            {
            out[i] = colour[light[i]];
            }
        if (frame % Hold == 0)
            {
            u8 *old = before;

            before = fresh;
            fresh  = memset(old, 0, pixels);
            }
        XPutImage(disp, window, gc, image, 0, 0, 0, 0, (unsigned)(2 * side), (unsigned)side);
        XSync(disp, 0);
        if (++frame % Frames == 0 && textFile != NULL)
            {
            writeText();
            }
        sleepUsec(1000000 / Frames);
        }
    XCloseDisplay(disp);
    return NULL;
    }
