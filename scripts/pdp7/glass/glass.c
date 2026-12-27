/* pdp7-glass - the Teletype and the GRAPHIC-2 display of the museum's PDP-7, in one window.
 *
 * Runs SIMH's PDP-7 on a pty, prints what Unix types on a roll of paper, and draws the
 * display lists that the simulator publishes in shared memory (kh_g2.h). Plain Xlib,
 * everything is drawn here: no fonts, no toolkit, no window manager needed.
 *
 * Two pictures, chosen by the machine itself:
 *   Unix          the paper is large, the display small above the operator's card
 *   a program that takes the display (Space Travel)
 *                 the display is large, the end of the paper small below the card
 *
 * usage: pdp7-glass SIMULATOR SCRIPT IMAGE WORKDIR
 */
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/keysym.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <poll.h>
#include <pty.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>

#include "kh_g2.h"

enum { W = 1440, H = 1080, PW = 960, SIDE = W - PW };
enum { CELL = 25, CW2 = 25, LINE = 21, COLS = 72, MARGIN = 30, BASE = 968 }; /* CW2: two columns */
enum { KEEP = 4000 };

static uint32_t fb[W * H];
static uint32_t paper[PW * H]; /* the paper alone, so that both pictures can show it */
static Display *dpy;
static Window win;
static GC gc;
static XImage *img;
static kh_g2 *g2;
static int pty_fd = -1;
static pid_t sim_pid;
static const char *a_sim, *a_script, *a_image, *a_work;
static volatile sig_atomic_t quit;

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

/* ------------------------------------------------------------------ drawing */

static void blend(uint32_t *p, uint32_t ink, float a) {
    if (a <= 0) return;
    if (a > 1) a = 1;
    int k = (int)(a * 256), r = *p >> 16 & 255, g = *p >> 8 & 255, b = *p & 255;
    r += ((int)(ink >> 16 & 255) - r) * k >> 8;
    g += ((int)(ink >> 8 & 255) - g) * k >> 8;
    b += ((int)(ink & 255) - b) * k >> 8;
    *p = (uint32_t)(r << 16 | g << 8 | b);
}

static void box(uint32_t *buf, int stride, int x, int y, int w, int h, uint32_t c) {
    for (int j = y < 0 ? 0 : y; j < y + h && j < H; j++)
        for (int i = x < 0 ? 0 : x; i < x + w && i < stride; i++) buf[j * stride + i] = c;
}

/* A stroke with round ends, half its width in r. */
static void stroke(uint32_t *buf, int stride, float x0, float y0, float x1, float y1, float r, uint32_t ink, float a) {
    float dx = x1 - x0, dy = y1 - y0, len2 = dx * dx + dy * dy;
    int xa = (int)floorf(fminf(x0, x1) - r - 1), xb = (int)ceilf(fmaxf(x0, x1) + r + 1);
    int ya = (int)floorf(fminf(y0, y1) - r - 1), yb = (int)ceilf(fmaxf(y0, y1) + r + 1);
    if (xa < 0) xa = 0;
    if (ya < 0) ya = 0;
    if (xb >= stride) xb = stride - 1;
    if (yb >= H) yb = H - 1;
    for (int y = ya; y <= yb; y++)
        for (int x = xa; x <= xb; x++) {
            float px = x - x0, py = y - y0, t = len2 > 0 ? (px * dx + py * dy) / len2 : 0;
            t = t < 0 ? 0 : t > 1 ? 1 : t;
            px -= t * dx;
            py -= t * dy;
            float d = r + 0.5f - sqrtf(px * px + py * py);
            if (d > 0) blend(&buf[y * stride + x], ink, (d > 1 ? 1 : d) * a);
        }
}

/* ------------------------------------------------------------------ type */

/* The 64 characters of a Model 33, 040 to 0137, as strokes: pairs of x (0-8) and y (0-e, down;
 * capitals are 0 to c). 0136 and 0137 are the arrows that the Model 33 still had. */
static const char *const type33[64] = {
    "", "4048 4b4c", "2023 6063", "301c 705c 0484 0888", "8271503011020415365677888a7b5c3c1b0a 404c", "800c 0022 6a8c",
    "8c2321406163170 90a1b3c5c88", "4044", "6042343 84a6c", "20425 4584a2c", "424a 1478 7418", "434b 0787",
    "4a4c2e", "1777", "4b4c", "800c",
    "402113192b4c6b79736140", "22404c 2c6c", "021130507182840c8c", "02113050718284755636 5677888a7b5c3c1b0a",
    "6c600888", "80000555768 88a7b5c3c1b0a", "7150301103091b3c5c7b8a887756361709", "00803c",
    "36150402113050718284755636170 80a1b3c5c7b8a88775636", "1b3c5c7b898371503011020415365675 83",
    "4445 4a4b", "4445 4a4c2e", "71167b", "1575 1979", "11761b", "021130507182844648 4b4c",
    "7b5c3c1b0903113050718388585484", "0c408c 1878", "000c5c7b8a88775606 56758482715000",
    "827150301103091b3c5c7b8a", "000c4c6b7a888472614000", "80000c8c 0666", "80000c 0666",
    "827150301103091b3c5c7b8a8757", "000c 808c 0686", "2060 404c 2c6c", "808a7b5c3c1b0a", "000c 8007 358c",
    "000c8c", "0c0046808c", "0c008c80", "301103091b3c5c7b898371503 0", "0c0050718284755606",
    "301103091b3c5c7b8983715030 598c", "0c0050718284755606 468c", "8271503011020415365677888a7b5c3c1b0a",
    "0080 404c", "000a1b3c5c7b8a80", "004c80", "002c466c80", "008c 800c", "004680 464c", "00800c8c",
    "60303c6c", "008c", "20505c2c", "404c 044084", "0787 33073b",
};

static int hexd(char c) { return c <= '9' ? c - '0' : c - 'a' + 10; }

/* Draw one character with its capital box at x, y (left, top), w wide and h high. */
static void glyph(uint32_t *buf, int stride, int c, float x, float y, float w, float h, float r, uint32_t ink, float a) {
    if (c >= 0140) c -= 040;
    if (c < 040 || c > 0137) return;
    const char *s = type33[c - 040];
    float px = 0, py = 0;
    int have = 0;
    /* A blank inside a pair is a slip of the table's layout, a blank between pairs lifts the pen. */
    int digit[2], n = 0;
    for (; *s; s++) {
        if (*s == ' ') {
            if (n == 0) have = 0;
            continue;
        }
        digit[n++] = hexd(*s);
        if (n < 2) continue;
        n = 0;
        float qx = x + digit[0] * w / 8, qy = y + digit[1] * h / 12;
        if (have) stroke(buf, stride, px, py, qx, qy, r, ink, a);
        px = qx;
        py = qy;
        have = 1;
    }
}

static void text(int x, int y, const char *s, float w, float h, float adv, float r, uint32_t ink) {
    for (float fx = (float)x; *s; s++, fx += adv) glyph(fb, W, (unsigned char)*s, fx, (float)y, w, h, r, ink, 1);
}

/* ------------------------------------------------------------------ paper */

typedef struct {
    int n;
    unsigned char c[160], col[160]; /* in the order struck: overprinting stays */
} row_t;
static row_t rows[KEEP];
static int row, col, view; /* row being printed; view: lines scrolled back */
static int paper_dirty = 1;
static uint32_t noise = 12345;

static uint32_t paper_tone(int x, int y) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u;
    h = (h ^ (h >> 13)) * 1274126177u;
    int n = (int)(h >> 28) - 8, r = 238 + n / 4, g = 228 + n / 4, b = 202 + n / 3;
    if (x < 6 || x > PW - 7) r -= 24, g -= 24, b -= 24;
    return (uint32_t)(r << 16 | g << 8 | b);
}

static void strike(int c, int column, int top) {
    /* every type sits a little off in its own way, and the blow varies */
    float jx = (float)((c * 7) % 5 - 2) * 0.16f, jy = (float)((c * 11) % 7 - 3) * 0.18f;
    noise = noise * 1103515245u + 12345u;
    float a = 0.74f + (float)(noise >> 16 & 63) / 63 * 0.22f;
    glyph(paper, PW, c, MARGIN + column * CW2 / 2.0f + 1.8f + jx, top + 3 + jy, 8.6f, 13.2f, 0.85f, 0x1d1c2b, a);
}

static void draw_row(int r, int top) {
    if (r < 0 || top < -LINE || top > BASE) return;
    const row_t *p = &rows[r % KEEP];
    for (int i = 0; i < p->n; i++) strike(p->c[i], p->col[i], top);
}

static void paper_all(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < PW; x++) paper[y * PW + x] = paper_tone(x, y + (row - view) * LINE);
    for (int k = 0; k * LINE <= BASE + LINE; k++) draw_row(row - view - k, BASE - LINE - k * LINE);
    paper_dirty = 1;
}

static void line_feed(void) {
    row++;
    rows[row % KEEP].n = 0;
    if (view) {
        view = 0;
        paper_all();
        return;
    }
    memmove(paper, paper + LINE * PW, (size_t)(H - LINE) * PW * 4);
    for (int y = BASE - LINE; y < H; y++)
        for (int x = 0; x < PW; x++) paper[y * PW + x] = paper_tone(x, y + row * LINE);
    paper_dirty = 1;
}

static void print_char(int c) {
    c &= 0177;
    if (c == '\n') line_feed();
    else if (c == '\r') col = 0;
    else if (c == '\t') col = col < COLS - 8 ? (col / 8 + 1) * 8 : COLS - 1; /* a Model 33 had none: for the listings */
    else if (c >= 040 && c < 0177) {
        if (view) view = 0, paper_all();
        row_t *p = &rows[row % KEEP];
        if (c != ' ' && p->n < 160) {
            p->c[p->n] = (unsigned char)c;
            p->col[p->n++] = (unsigned char)col;
            strike(c, col, BASE - LINE);
        }
        if (col < COLS - 1) col++; /* at the end of the line a Model 33 prints on the spot */
    }
    paper_dirty = 1;
}

/* The carriage below the line being printed. */
static void mechanism(void) {
    box(fb, W, 0, BASE + 4, PW, H - BASE - 4, 0x23211f);
    box(fb, W, 0, BASE + 4, PW, 3, 0x0d0c0b);
    box(fb, W, 0, BASE + 40, PW, 9, 0x6f6c66);
    box(fb, W, 0, BASE + 42, PW, 2, 0xa7a39a);
    box(fb, W, 0, BASE + 80, PW, 7, 0x4e4b47);
    int x = MARGIN + col * CW2 / 2 + 6;
    box(fb, W, x - 46, BASE + 26, 92, 74, 0x3b3835);
    box(fb, W, x - 46, BASE + 26, 92, 2, 0x5d5953);
    for (int i = 0; i < 9; i++) box(fb, W, x - 13 + i * 3, BASE + 9, 2, 36, i & 1 ? 0x8d887e : 0xb6b1a5);
    box(fb, W, x - 15, BASE + 45, 30, 8, 0x181716);
}

/* ------------------------------------------------------------------ display */

typedef struct {
    int x, y, size;
} tube_t;
static const tube_t small_tube = {PW + 14, 14, SIDE - 28}, large_tube = {6, 6, H - 12};
static float *glow; /* light of the phosphor, H x H */
static int glow_size;
enum { CELLS = H / 32 + 1 };
static unsigned char lit[CELLS][CELLS]; /* squares of 32 x 32 with light in them: the rest needs no work */
static float decay = 0.72f;             /* what is left of the light after one picture */
static uint32_t g2_seen;

static void beam(float x0, float y0, float x1, float y1, float r, float a) {
    int n = glow_size;
    float dx = x1 - x0, dy = y1 - y0, len2 = dx * dx + dy * dy, R = r * 2.6f + 1;
    int xa = (int)(fminf(x0, x1) - R), xb = (int)(fmaxf(x0, x1) + R) + 1;
    int ya = (int)(fminf(y0, y1) - R), yb = (int)(fmaxf(y0, y1) + R) + 1;
    xa = xa < 0 ? 0 : xa, ya = ya < 0 ? 0 : ya;
    xb = xb >= n ? n - 1 : xb, yb = yb >= n ? n - 1 : yb;
    for (int y = ya; y <= yb; y++) {
        for (int x = xa; x <= xb; x++) {
            float px = x - x0, py = y - y0, t = len2 > 0 ? (px * dx + py * dy) / len2 : 0;
            t = t < 0 ? 0 : t > 1 ? 1 : t;
            px -= t * dx, py -= t * dy;
            float d = (px * px + py * py) / (r * r);
            if (d > 7) continue;
            float v = a * expf(-d * 0.9f);
            float *g = &glow[y * n + x];
            if (v > *g) *g = v;
            lit[y >> 5][x >> 5] = 1;
        }
    }
}

static void draw_display(const tube_t *t, double tm) {
    static kh_seg seg[KH_G2_MAXSEG];
    static uint32_t n;
    int size = t->size - 24;
    if (size != glow_size) {
        glow_size = size;
        memset(glow, 0, sizeof(float) * H * H);
        memset(lit, 1, sizeof lit);
        g2_seen = 0;
        box(fb, W, t->x, t->y, t->size, t->size, 0x2c2d2b);
        box(fb, W, t->x + 3, t->y + 3, t->size - 6, t->size - 6, 0x151615);
    }
    for (int tries = 0; tries < 50; tries++) { /* one whole refresh */
        uint32_t s = g2->seq;
        if (s & 1) {
            usleep(50);
            continue;
        }
        __sync_synchronize();
        uint32_t k = g2->nseg;
        if (k > KH_G2_MAXSEG) k = 0;
        memcpy(seg, g2->seg, k * sizeof *seg);
        __sync_synchronize();
        if (g2->seq == s) {
            n = k;
            g2_seen = s;
            break;
        }
    }
    unsigned char was[CELLS][CELLS];
    memcpy(was, lit, sizeof was);
    for (int cy = 0; cy << 5 < size; cy++)
        for (int cx = 0; cx << 5 < size; cx++) {
            if (!lit[cy][cx]) continue;
            int any = 0;
            for (int y = cy << 5; y < (cy + 1) << 5 && y < size; y++)
                for (int x = cx << 5; x < (cx + 1) << 5 && x < size; x++) {
                    float *g = &glow[y * size + x];
                    *g = *g > 0.01f ? *g * decay : 0;
                    any |= *g > 0;
                }
            lit[cy][cx] = (unsigned char)any;
        }
    float k = (float)(size - 28) / 1024, r = size > 600 ? 1.5f : 0.85f;
    int dark = fmod(tm, 1.0) > 0.6;
    for (uint32_t i = 0; i < n; i++) {
        const kh_seg *g = &seg[i];
        if (g->blink && dark) continue;
        /* the beam does not leave the tube: what is off it stays off */
        if (g->x0 < 0 || g->x0 > 1023 || g->x1 < 0 || g->x1 > 1023 || g->y0 < 0 || g->y0 > 1023 || g->y1 < 0 || g->y1 > 1023)
            continue;
        beam(14 + g->x0 * k, 14 + (1023 - g->y0) * k, 14 + g->x1 * k, 14 + (1023 - g->y1) * k, r + g->level * 0.12f,
             0.55f + g->level * 0.15f);
    }
    for (int c = 0; c < CELLS * size; c++) { /* row by row, square by square */
        int y = c / CELLS, cx = c % CELLS;
        if (!(was[y >> 5][cx] | lit[y >> 5][cx])) continue;
        uint32_t *o = &fb[(t->y + 12 + y) * W + t->x + 12];
        for (int x = cx << 5; x < (cx + 1) << 5 && x < size; x++) {
            float v = glow[y * size + x];
            int R = 12 + (int)(v * 175), G = 17 + (int)(v * 238), B = 16 + (int)(v * 190);
            o[x] = (uint32_t)((R > 255 ? 255 : R) << 16 | (G > 255 ? 255 : G) << 8 | (B > 255 ? 255 : B));
        }
    }
}

/* ------------------------------------------------------------------ the operator's card */

static int game, on_scope, fast;

static void card(int x, int y, int w, int h, const char *const *lines) {
    box(fb, W, x, y, w, h, 0x11110f);
    box(fb, W, x + 2, y + 2, w - 4, h - 4, 0xe9e3d0);
    int ty = y + 16;
    for (; *lines; lines++) {
        const char *s = *lines;
        if (*s == '*') { /* a heading */
            text(x + 16, ty, s + 1, 9.6f, 15, 14, 1.35f, 0x8c2318);
            box(fb, W, x + 16, ty + 21, w - 32, 1, 0x8c2318);
            ty += 32;
        } else if (!*s) ty += 9;
        else {
            const char *tab = strchr(s, '|'); /* what to type | what it does */
            if (tab) {
                char left[40];
                snprintf(left, sizeof left, "%.*s", (int)(tab - s), s);
                text(x + 16, ty, left, 7.6f, 12.5f, 11, 1.25f, 0x17315e);
                text(x + (w > 420 ? 186 : 146), ty, tab + 1, 6.6f, 11.5f, 9.6f, 0.8f, 0x262420);
            } else text(x + 16, ty, s, 6.6f, 11.5f, 9.6f, 0.8f, 0x262420);
            ty += 21;
        }
    }
}

static const char *const unix_card[] = {
    "*UNIX, 1969. TYPE AT THE @",
    "ls|LIST YOUR FILES",
    "cat notes|PRINT A FILE",
    "date|THE MACHINE'S CLOCK",
    "st|SPACE TRAVEL, ON SCOPE",
    "ttt|TIC-TAC-TOE IN 3-D: 111",
    "moo|NAME, Y, Y, THEN 4 DIGITS",
    "cat s1.s|READ UNIX ITSELF",
    "",
    "*WRITE AND RUN A PROGRAM",
    "ed|THE EDITOR. THEN TYPE:",
    " r hello.b|READ THE FILE",
    " 1,$p|PRINT ALL ITS LINES",
    " 2s/he/ye/|CHANGE LINE 2",
    " w hello.b|WRITE THE FILE",
    " q|LEAVE THE EDITOR",
    "sh <make|COMPILE IT WITH B AND AS",
    "a.out|RUN IT",
    "",
    "*KEYS",
    "BACKSPACE|RUBS OUT, PRINTS #",
    "ESC|STOPS A PROGRAM",
    "PAGE UP|LOOK BACK ON THE PAPER",
    "F2|PRINT FASTER OR SLOWER",
    "TAB|TO THE SCOPE AND BACK",
    NULL,
};
static const char *const game_card[] = {
    "*SPACE TRAVEL",
    "KEN THOMPSON, 1969.",
    "YOUR SHIP IS WHERE THE LINES",
    "CROSS. YOU STAND ON THE EARTH",
    "AND AHEAD IS DOWN THE SCREEN.",
    "",
    "UP|THRUST AHEAD",
    "DOWN|THRUST BACK",
    "LEFT RIGHT|TURN",
    "+  -|SCALE",
    "R|NEW TRY",
    "Q|BACK TO UNIX",
    "",
    "THRUST GROWS WITH THE",
    "SCALE: PRESS + TO GO FAR,",
    "- TO COME CLOSE AND LAND.",
    "L: LANDED.  CL: CRASHED.",
    "DOT BELOW: DRIFT SIDEWAYS.",
    "ALL 9 PLANETS AND 22 MOONS.",
    NULL,
};

static void status_line(int x, int y, int w) {
    box(fb, W, x, y, w, 30, 0x1a1917);
    if (game) return;
    text(x + 10, y + 9, on_scope ? "KEYBOARD: THE SCOPE" : "KEYBOARD: THE TELETYPE", 6.6f, 11.5f, 9.6f, 0.9f, on_scope ? 0x9fe0b0 : 0xe0d8c0);
    text(x + w - 150, y + 9, fast ? "FAST PRINTING" : "", 6.6f, 11.5f, 9.6f, 0.9f, 0xe08a50);
}

/* ------------------------------------------------------------------ the machine */

static void on_signal(int s) {
    (void)s;
    quit = 1;
}

static int copy_file(const char *from, const char *to) {
    char b[65536];
    ssize_t n;
    int i = open(from, O_RDONLY), o = open(to, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (i < 0 || o < 0) return -1;
    while ((n = read(i, b, sizeof b)) > 0)
        if (write(o, b, (size_t)n) != n) return -1;
    close(i);
    return close(o);
}

static void start_machine(void) {
    char path[4096];
    snprintf(path, sizeof path, "%s/image.fs", a_work);
    if (copy_file(a_image, path)) {
        perror("pdp7-glass: disk image");
        exit(1);
    }
    snprintf(path, sizeof path, "%s/g2.shm", a_work);
    setenv("KH_G2_SHM", path, 1);
    if (!g2) {
        int f = open(path, O_RDWR | O_CREAT | O_TRUNC, 0600);
        if (f < 0 || ftruncate(f, sizeof *g2)) {
            perror("pdp7-glass: shared memory");
            exit(1);
        }
        g2 = mmap(NULL, sizeof *g2, PROT_READ | PROT_WRITE, MAP_SHARED, f, 0);
        close(f);
        if (g2 == MAP_FAILED) exit(1);
    } else memset((void *)g2, 0, sizeof *g2);
    g2->magic = KH_G2_MAGIC;
    struct winsize ws = {24, 80, 0, 0};
    sim_pid = forkpty(&pty_fd, NULL, NULL, &ws);
    if (sim_pid == 0) {
        if (chdir(a_work)) _exit(1);
        execl(a_sim, a_sim, a_script, (char *)NULL);
        _exit(127);
    }
    fcntl(pty_fd, F_SETFL, O_NONBLOCK);
}

static void tty_key(int c) {
    char b = (char)c;
    if (pty_fd >= 0 && write(pty_fd, &b, 1) < 0) return;
}

static void scope_key(int c) {
    if ((g2->lights & 02000) && g2->text) { /* a full page waits for button 7 */
        return;
    }
    if (c == '\r') c = '\n';
    if ((c & 0155) == 055) c ^= 020; /* the kernel swaps - and =, / and ? back: that keyboard had them so */
    g2->kbkey[g2->kbwrite & 63] = (uint32_t)c;
    __sync_synchronize();
    g2->kbwrite++;
}

/* Things the museum types by itself: the log-in, and the zoom at the start of the game. */
static char queue[128];
static double queue_at;
static uint32_t taps[64]; /* presses of the buttons that count, one after another */
static unsigned tap_in, tap_out;
static int tap_down;
static double tap_at;
static uint32_t held_buttons;
static int scope_logged;

static void type_soon(const char *s, double at) {
    snprintf(queue + strlen(queue), sizeof queue - strlen(queue), "%s", s);
    queue_at = at;
}

static int running; /* the first "login:" has come */

static void machine_output(void) {
    static char tail[16];
    char b[512];
    ssize_t n;
    if (!running) memset(tail, 0, sizeof tail - 9); /* nothing from before a restart */
    while ((n = read(pty_fd, b, sizeof b)) > 0)
        for (ssize_t i = 0; i < n; i++) {
            memmove(tail, tail + 1, sizeof tail - 2);
            tail[sizeof tail - 2] = b[i];
            if (running) print_char(b[i]);
            int login = !memcmp(tail + sizeof tail - 1 - 7, "login: ", 7);
            if (login) {
                if (!running)
                    for (const char *p = "login: "; *p; p++) print_char(*p);
                running = 1;
                type_soon("ken\r", now() + 0.25);
            }
            if (!memcmp(tail + sizeof tail - 1 - 10, "password: ", 10)) type_soon("ken\r", now() + 0.25);
        }
}

/* ------------------------------------------------------------------ keys */

static uint32_t button_of(KeySym k) {
    switch (k) {
    case XK_q: case XK_Q: return 0400000;
    case XK_r: case XK_R: return 0200000;
    case XK_Up: case XK_KP_Up: case XK_w: case XK_W: return 0100000;
    case XK_Down: case XK_KP_Down: case XK_s: case XK_S: return 0040000;
    case XK_Left: case XK_KP_Left: case XK_a: case XK_A: return 0020000;
    case XK_Right: case XK_KP_Right: case XK_d: case XK_D: return 0010000;
    case XK_plus: case XK_equal: case XK_KP_Add: case XK_Page_Up: return 0004000;
    case XK_minus: case XK_KP_Subtract: case XK_Page_Down: return 0002000;
    default: return 0;
    }
}

static int layout_dirty = 1;

/* A held key must reach the program even if it was only tapped: st looks about 30 times a second. */
static double down_at[18], up_at[18];

static void game_button(uint32_t b, int press, double t) {
    if (b & (0600000 | 06000)) { /* leave, new try, scale up and down: a press is a step */
        if (press && tap_in - tap_out < 12) taps[tap_in++ & 63] = b;
        return;
    }
    for (int i = 0; i < 18; i++)
        if (b >> i & 1) {
            if (press) held_buttons |= b, down_at[i] = t, up_at[i] = 0;
            else up_at[i] = t < down_at[i] + 0.15 ? down_at[i] + 0.15 : t;
        }
}

static void key(XKeyEvent *e, int press) {
    char s[8] = "";
    KeySym k;
    int n = XLookupString(e, s, sizeof s, &k, NULL);
    double t = now();
    uint32_t b = button_of(k);
    if (!press || game) {
        if (press && k == XK_Escape) tty_key(033); /* Unix's own way out of any program */
        if (b) game_button(b, press, t);
        return;
    }
    if (k == XK_F2) {
        fast = !fast;
        layout_dirty = 1;
        return;
    }
    if (k == XK_Tab) {
        on_scope = !on_scope;
        if (on_scope && !scope_logged) {
            for (const char *p = "ken\nken\n"; *p; p++) scope_key(*p);
            scope_logged = 1;
        }
        layout_dirty = 1;
        return;
    }
    if (k == XK_Page_Up || k == XK_Page_Down) {
        int most = row < KEEP - 60 ? row : KEEP - 60;
        view += k == XK_Page_Up ? 24 : -24;
        view = view < 0 ? 0 : view > most ? most : view;
        paper_all();
        return;
    }
    int c = n == 1 ? (unsigned char)s[0] : 0;
    if (k == XK_BackSpace || k == XK_Delete) c = '#';
    if (c == 025) c = '@'; /* Ctrl-U: forget the line */
    if (c == '\n') c = '\r';
    if (!(c == '\r' || c == 033 || c == 04 || (c >= 040 && c < 0177))) return;
    if (on_scope) scope_key(c);
    else tty_key(c);
}

/* ------------------------------------------------------------------ main */

static uint32_t sent[W * H]; /* what the server has */

/* Send what differs, as one rectangle: whoever watches the server then has one change to
 * look at for each picture, and no larger than it is. */
static void show(int all) {
    int x0 = W, x1 = -1, y0 = H, y1 = -1;
    for (int y = 0; y < H; y++) {
        const uint32_t *n = &fb[y * W], *o = &sent[y * W];
        if (!all && !memcmp(n, o, W * 4)) continue;
        int a = 0, b = W - 1;
        if (!all) {
            while (n[a] == o[a]) a++;
            while (n[b] == o[b]) b--;
        }
        x0 = a < x0 ? a : x0, x1 = b > x1 ? b : x1;
        y0 = y < y0 ? y : y0, y1 = y;
        memcpy(&sent[y * W], n, W * 4);
    }
    if (y1 >= 0) XPutImage(dpy, win, gc, img, x0, y0, x0, y0, (unsigned)(x1 - x0 + 1), (unsigned)(y1 - y0 + 1));
}

static void compose(int all) {
    if (!game) {
        if (all || paper_dirty) {
            for (int y = 0; y < BASE + 4; y++) memcpy(&fb[y * W], &paper[y * PW], PW * 4);
            mechanism();
        }
        if (all) {
            box(fb, W, PW, 0, SIDE, H, 0x1a1917);
            glow_size = 0;
            card(PW + 14, SIDE, SIDE - 28, H - SIDE - 40, unix_card);
            status_line(PW + 14, H - 34, SIDE - 28);
        }
    } else {
        int x = H + 6, w = W - x - 8;
        if (all) {
            box(fb, W, 0, 0, W, H, 0x1a1917);
            glow_size = 0;
            card(x, 8, w, 452, game_card);
        }
        if (all || paper_dirty) {
            int h = H - 476;
            for (int y = 0; y < h; y++) memcpy(&fb[(468 + y) * W + x], &paper[(BASE + 4 - h + y) * PW], (size_t)w * 4);
        }
    }
    paper_dirty = 0;
}

int main(int argc, char **argv) {
    if (argc != 5) {
        fprintf(stderr, "usage: pdp7-glass SIMULATOR SCRIPT IMAGE WORKDIR\n");
        return 2;
    }
    a_sim = argv[1], a_script = argv[2], a_image = argv[3], a_work = argv[4];
    int slow_us = getenv("PDP7_CPS") ? 1000000 / atoi(getenv("PDP7_CPS")) : 33333;
    int kips = getenv("PDP7_KIPS") ? atoi(getenv("PDP7_KIPS")) : 1200;
    int fps = getenv("PDP7_FPS") ? atoi(getenv("PDP7_FPS")) : 15; /* pictures a second */
    fps = fps < 5 ? 5 : fps > 60 ? 60 : fps;
    decay = powf(0.72f, 25.0f / (float)fps);
    int settled = 14 * fps / 25 + 2; /* pictures until the glow of the last change is gone */
    int zoom = getenv("PDP7_ZOOM") ? atoi(getenv("PDP7_ZOOM")) : 7;
    signal(SIGTERM, on_signal);
    signal(SIGINT, on_signal);
    signal(SIGPIPE, SIG_IGN);
    glow = calloc(H * H, sizeof *glow);
    dpy = XOpenDisplay(NULL);
    if (!dpy || !glow) {
        fprintf(stderr, "pdp7-glass: no display\n");
        return 1;
    }
    int scr = DefaultScreen(dpy);
    win = XCreateSimpleWindow(dpy, RootWindow(dpy, scr), 0, 0, W, H, 0, 0, 0);
    XStoreName(dpy, win, "PDP-7");
    XSelectInput(dpy, win, KeyPressMask | KeyReleaseMask | ExposureMask);
    XMapWindow(dpy, win);
    gc = DefaultGC(dpy, scr);
    img = XCreateImage(dpy, DefaultVisual(dpy, scr), 24, ZPixmap, 0, (char *)fb, W, H, 32, 0);
    start_machine();
    paper_all();

    double next = 0;
    while (!quit) {
        double t = now();
        struct pollfd p[2] = {{pty_fd, POLLIN, 0}, {ConnectionNumber(dpy), POLLIN, 0}};
        poll(p, 2, 15);
        g2->beat++;
        g2->tto_us = (uint32_t)(fast ? 4000 : slow_us);
        /* games at the speed of the real machine; Unix faster, for the compiler's sake */
        g2->kips = (uint32_t)(!running ? 0 : game ? 300 : kips);
        while (XPending(dpy)) {
            XEvent e;
            XNextEvent(dpy, &e);
            if (e.type == Expose) layout_dirty = 1;
            else if (e.type == KeyPress) key(&e.xkey, 1);
            else if (e.type == KeyRelease) {
                if (XPending(dpy)) { /* the server's own repeat: up and down at the same time */
                    XEvent f;
                    XPeekEvent(dpy, &f);
                    if (f.type == KeyPress && f.xkey.time == e.xkey.time && f.xkey.keycode == e.xkey.keycode) {
                        XNextEvent(dpy, &f);
                        if (!game) key(&f.xkey, 1);
                        continue;
                    }
                }
                key(&e.xkey, 0);
            }
        }
        machine_output();
        if (queue[0] && t >= queue_at) {
            tty_key(queue[0]);
            memmove(queue, queue + 1, sizeof queue - 1);
            queue_at = t + 0.07;
        }
        int st;
        if (waitpid(sim_pid, &st, WNOHANG) == sim_pid) { /* halted or lost: a fresh machine */
            close(pty_fd);
            usleep(300000);
            running = 0;
            queue[0] = 0;
            scope_logged = on_scope = 0;
            print_char('\r');
            line_feed();
            line_feed();
            start_machine();
        }
        int g = g2->frames > 0 && !g2->text;
        if (g != game) {
            game = g;
            layout_dirty = 1;
            held_buttons = 0;
            tap_in = tap_out = 0;
            tap_down = 0;
            memset(up_at, 0, sizeof up_at);
            for (int i = 0; g && i < zoom; i++) taps[tap_in++ & 63] = 02000; /* at scale 0 the Earth is a dot */
            tap_at = t + 0.8;
        }
        if (tap_in != tap_out && t >= tap_at) { /* st looks at the buttons between two groups of planets */
            tap_down = !tap_down;
            if (!tap_down) tap_out++;
            tap_at = t + 0.2;
        }
        for (int i = 0; i < 18; i++)
            if (up_at[i] > 0 && t >= up_at[i]) held_buttons &= ~(1u << i), up_at[i] = 0;
        uint32_t page = 0;
        if (!game && (g2->lights & 02000)) page = fmod(t, 3.0) > 2.8 ? 02000 : 0; /* turn a full page of the scope */
        g2->buttons = game ? held_buttons | (tap_down ? taps[tap_out & 63] : 0) : page;
        if (t >= next) { /* everything that changed goes out together */
            static int idle; /* pictures since the scope's last change */
            static uint32_t sum;
            int all = layout_dirty;
            layout_dirty = 0;
            int changed = all || paper_dirty;
            if (changed) compose(all);
            uint32_t s = g2->nseg * 31 + g2->text, blinks = 0;
            for (uint32_t i = 0; i < g2->nseg && i < KH_G2_MAXSEG; i++) {
                const kh_seg *q = &g2->seg[i];
                s = s * 33 + (uint32_t)(q->x0 * 5 + q->y0 * 3 + q->x1 * 7 + q->y1 + q->level * 11);
                blinks |= q->blink;
            }
            if (blinks && fmod(t, 1.0) > 0.6) s++;
            idle = s == sum && !all ? idle + 1 : 0;
            sum = s;
            if (idle < settled) { /* a still picture needs no drawing once its glow has settled */
                draw_display(game ? &large_tube : &small_tube, t);
                changed = 1;
            }
            if (changed) show(all);
            next = t + 1.0 / fps - 0.004;
        }
        XFlush(dpy);
    }
    kill(sim_pid, SIGKILL);
    waitpid(sim_pid, NULL, 0);
    return 0;
}
