/*
 * glass.c - the Videoton-340 terminal of the museum's BESM-6.
 *
 * It starts SIMH's besm6 with DISPAK and shows the screen of the user terminal T002:
 * 16 lines of 80 characters, and nothing that the glass of a real one would not show.
 * The visitor's keys go to that terminal. The operator's typewriter is a line of its
 * own: what it types goes to consul.txt, which the 3D hall lays on the Consul's paper.
 * F5, F6 and F7 are buttons on the operator's desk.
 *
 * usage: glass BESM6-BINARY DISPAK.INI      (in a work directory)
 */
#include <SDL2/SDL.h>
#include <arpa/inet.h>
#include <ctype.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#ifdef __linux__
#include <sys/prctl.h>
#endif
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#include "font.h"

/* The tube's picture is 4:3. A character is 5 x 7 dots in a cell of 7 x 16. */
enum { W = 1280, H = 960, TR = 16, TC = 80 };
enum { DOT_W = 2, DOT_H = 3, CELL_W = 7 * DOT_W, CELL_H = 16 * DOT_H };
enum { LEFT = (W - TC * CELL_W) / 2, TOP = (H - TR * CELL_H) / 2 };

typedef uint16_t uc;
static uint32_t *fb;
static int fb_pitch, dirty = 1;
static const uint8_t *vt57[65536];

static double now (void) { return SDL_GetPerformanceCounter () / (double) SDL_GetPerformanceFrequency (); }

/* ---------------------------------------------------------------- drawing */

static void rect (int x, int y, int w, int h, uint32_t c)
{
    for (int j = y; j < y + h; j++)
        if (j >= 0 && j < H)
            for (int i = x; i < x + w; i++)
                if (i >= 0 && i < W)
                    fb[j * fb_pitch + i] = c;
}

static int u8get (const char **p)
{
    const unsigned char *s = (const unsigned char *) *p;
    int c = *s++;
    if (c >= 0xE0 && s[0] && s[1]) { c = (c & 15) << 12 | (s[0] & 63) << 6 | (s[1] & 63); s += 2; }
    else if (c >= 0xC0 && s[0])    { c = (c & 31) << 6 | (s[0] & 63); s++; }
    *p = (const char *) s;
    return c;
}

/* -------------------------------------------------------------- telnet lines */

struct line {
    int port, fd, iac;
    int need, code;                     /* a UTF-8 character being put together */
    uc q[512];                          /* what is still to be typed */
    int qn;
    double next, heard, asked;              /* when it last wrote; when Return was pressed, or 0 */
};
static struct line oper = { .fd = -1 }, user = { .fd = -1 };

static int line_open (struct line *l)
{
    struct sockaddr_in a = { .sin_family = AF_INET, .sin_port = htons (l->port),
                             .sin_addr.s_addr = htonl (INADDR_LOOPBACK) };
    int fd = socket (AF_INET, SOCK_STREAM, 0);
    fcntl (fd, F_SETFD, FD_CLOEXEC);
    if (connect (fd, (struct sockaddr *) &a, sizeof a) < 0) {
        close (fd);
        return 0;
    }
    fcntl (fd, F_SETFL, O_NONBLOCK);
    l->fd = fd;
    l->iac = l->need = l->qn = 0;
    l->asked = 0;
    return 1;
}

static void line_close (struct line *l)
{
    if (l->fd >= 0)
        close (l->fd);
    l->fd = -1;
    l->qn = 0;
}

/* The next character of the line, 0 when there is none now, -1 when it is cut. */
static int line_get (struct line *l)
{
    unsigned char b;
    for (;;) {
        ssize_t n = l->fd < 0 ? -1 : read (l->fd, &b, 1);
        if (n == 0)
            return -1;
        if (n < 0)
            return l->fd < 0 || errno == EAGAIN || errno == EINTR ? 0 : -1;
        if (l->iac == 1) { l->iac = b >= 251 && b <= 254 ? 2 : 0; continue; }
        if (l->iac == 2) { l->iac = 0; continue; }
        if (b == 255)    { l->iac = 1; continue; }
        if (b >= 0xE0)   { l->need = 2; l->code = b & 15; continue; }
        if (b >= 0xC0)   { l->need = 1; l->code = b & 31; continue; }
        if (b >= 0x80 && l->need) {
            l->code = l->code << 6 | (b & 63);
            if (--l->need)
                continue;
            return l->code;
        }
        if (b && b < 0x80)
            return b;
    }
}

static void type_uc (struct line *l, uc c)
{
    if (l->qn < (int) (sizeof l->q / sizeof l->q[0]))
        l->q[l->qn++] = c;
}

static void type_text (struct line *l, const char *s)
{
    while (*s)
        type_uc (l, u8get (&s));
}

/* DISPAK takes a character per tick of its slow clock: type like a person. After Return
 * wait for the answer: what is typed into it is lost. */
static void line_pump (struct line *l, double t, double gap)
{
    char b[4];
    int n = 0, c;
    if (l->fd < 0 || ! l->qn || t < l->next)
        return;
    if (l->asked && t - l->asked < 20 && (t - l->asked < 0.4 || t - l->heard < 0.4))
        return;
    c = l->q[0];
    l->asked = c == '\r' ? t : 0;
    memmove (l->q, l->q + 1, --l->qn * sizeof l->q[0]);
    if (c < 0x80) b[n++] = c;
    else if (c < 0x800) { b[n++] = 0xC0 | c >> 6; b[n++] = 0x80 | (c & 63); }
    else { b[n++] = 0xE0 | c >> 12; b[n++] = 0x80 | (c >> 6 & 63); b[n++] = 0x80 | (c & 63); }
    if (write (l->fd, b, n) < 0) {}
    l->next = t + gap;
}

/* ------------------------------------------------------------ the simulator */

struct lamps { volatile uint32_t head, request; uint64_t w[64][16]; };
static struct lamps *lamps;
static pid_t cpu_pid;
static const char *besm6, *ini;
static double started;

static void cpu_start (void)
{
    /* new ports each time: the old ones stay taken for a minute after a kill */
    static int round;
    int base = 20000 + 10 * ((getpid () + time (0) + 7 * round++) % 1000), p[2], fd;
    char b[4096], *s;
    FILE *in, *out;

    unlink ("lamps.bin");
    unlink ("output.txt");
    fd = open ("lamps.bin", O_RDWR | O_CREAT, 0600);
    if (fd < 0 || ftruncate (fd, sizeof *lamps) < 0) { perror ("lamps.bin"); exit (1); }
    if (lamps)
        munmap (lamps, sizeof *lamps);
    close (fd);
    lamps = NULL;

    in = fopen (ini, "r");
    out = fopen ("run.ini", "w");
    if (! in || ! out) { perror (ini); exit (1); }
    while (fgets (b, sizeof b, in)) {
        while ((s = strstr (b, "@PORT"))) {     /* @PORT0, @PORT1 */
            char t[4096];
            snprintf (t, sizeof t, "%.*s%d%s", (int) (s - b), b, base + s[5] - '0', s + 6);
            strcpy (b, t);
        }
        fputs (b, out);
    }
    fclose (in);
    fclose (out);

    if (pipe (p) < 0) { perror ("pipe"); exit (1); }
    cpu_pid = fork ();
    if (cpu_pid == 0) {
#ifdef __linux__
        prctl (PR_SET_PDEATHSIG, SIGKILL);
#endif
        dup2 (p[0], 0);                         /* never an end of file */
        fd = open ("besm6.log", O_WRONLY | O_CREAT | O_TRUNC, 0644);
        dup2 (fd, 1);
        dup2 (fd, 2);
        setenv ("BESM6_LAMPS", "lamps.bin", 1);
        execl (besm6, "besm6", "run.ini", (char *) 0);
        _exit (127);
    }
    close (p[0]);
    close (p[1]);
    oper.port = base;
    user.port = base + 1;
    started = now ();
}

/* The daemon reads the lamps of this file; here only the operator's request is written, and
 * the count of its steps tells when the machine runs. */
static void lamps_open (void)
{
    struct stat st;
    int fd;
    if (lamps || (fd = open ("lamps.bin", O_RDWR)) < 0)
        return;
    if (fstat (fd, &st) == 0 && st.st_size >= (off_t) sizeof *lamps) {
        lamps = mmap (0, sizeof *lamps, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
        if (lamps == MAP_FAILED)
            lamps = NULL;
    }
    close (fd);
}

/* ----------------------------------------------------------------- letters */

/* The BESM-6 has one code for letters that look alike: compare them so. */
static int fold (int c)
{
    static const char *cyr = "АВЕКМНОРСТХУ", *lat = "ABEKMHOPCTXY";
    const char *p = cyr;
    for (int i = 0; lat[i]; i++)
        if (u8get (&p) == c)
            return lat[i];
    return c;
}

static int has (const uc *s, int n, const char *what)
{
    int w[64], m = 0, i, k;
    while (*what && m < 64)
        w[m++] = fold (u8get (&what));
    for (i = 0; i + m <= n; i++) {
        for (k = 0; k < m && fold (s[i + k]) == w[k]; k++) {}
        if (k == m)
            return 1;
    }
    return 0;
}

/* ------------------------------------------------------------- the terminal */

static uc scr[TR][TC];
static int cx, cy, esc, par[4], npar, dim;

static void term_clear (void)
{
    memset (scr, 0, sizeof scr);
    cx = cy = 0;
}

static void term_down (void)
{
    if (cy < TR - 1) {
        cy++;
        return;
    }
    memmove (scr[0], scr[1], sizeof scr[0] * (TR - 1));
    memset (scr[TR - 1], 0, sizeof scr[0]);
}

static void term_put (int c)
{
    if (esc == 1) {
        esc = c == '[' ? 2 : 0;
        npar = 0;
        memset (par, 0, sizeof par);
        return;
    }
    if (esc == 2) {
        if (isdigit (c)) { par[npar] = par[npar] * 10 + c - '0'; return; }
        if (c == ';') { if (npar < 3) npar++; return; }
        esc = 0;
        switch (c) {
        case 'A': cy = cy ? cy - 1 : TR - 1; break;     /* the Videoton wraps around */
        case 'B': cy = (cy + 1) % TR; break;
        case 'C': if (++cx == TC) { cx = 0; cy = (cy + 1) % TR; } break;
        case 'D': if (cx) cx--; else { cx = TC - 1; cy = cy ? cy - 1 : TR - 1; } break;
        case 'H': cy = par[0] ? par[0] - 1 : 0; cx = par[1] ? par[1] - 1 : 0;
                  if (cy >= TR) cy = TR - 1;
                  if (cx >= TC) cx = TC - 1;
                  break;
        case 'J': memset (&scr[cy][cx], 0, sizeof (uc) * (TR * TC - cy * TC - cx)); break;
        case 'K': memset (&scr[cy][cx], 0, sizeof (uc) * (TC - cx)); break;
        case 'm': dim = par[0] == 2; break;
        }
        return;
    }
    switch (c) {
    case 27: esc = 1; return;
    case '\r': cx = 0; return;
    case '\n': term_down (); return;
    case '\b': if (cx) cx--; return;
    }
    if (c < ' ' || dim)
        return;
    if (cx == TC) { cx = 0; term_down (); }
    scr[cy][cx++] = c;
    if (cx == TC) { cx = 0; term_down (); }
}

/* --------------------------------------------------- the operator's typewriter */

static uc ol[128], ow[128];                      /* the line being typed, the last whole one */
static int on;

/* What it types, from the start of DISPAK on: the typewriter in the 3D hall shows it. */
static FILE *oper_paper;

static void oper_type (int c)
{
    if (! oper_paper || (c < ' ' && c != '\n' && c != '\r'))
        return;
    if (c < 0x80) fputc (c, oper_paper);
    else if (c < 0x800) fprintf (oper_paper, "%c%c", 0xC0 | c >> 6, 0x80 | (c & 63));
    else fprintf (oper_paper, "%c%c%c", 0xE0 | c >> 12, 0x80 | (c >> 6 & 63), 0x80 | (c & 63));
    if (c == '\n')
        fflush (oper_paper);
}

static void oper_put (int c)
{
    oper_type (c);
    if (c == '\n') {
        memcpy (ow, ol, sizeof ow);
        memset (ol, 0, sizeof ol);
        on = 0;
        return;
    }
    if (c < ' ')
        return;
    if (on < 127)
        ol[on++] = c;
}

/* ------------------------------------------------------------------ the desk */

enum { DOWN, BOOT, READY } state = DOWN;
static int rus = 1, user_ready, op_quiet;       /* the terminal starts with Russian letters */
static double op_t, user_t;
static uc said[128];                            /* a line of the terminal before the picture begins */
static int sn;

/* Cyrillic from the Latin letter that sounds or looks like it. */
static int phonetic (int c)
{
    static const char *from = "ABCDEFGHIJKLMNOPQRSTUVWXYZ[]\\`;'";
    static const char *to   = "АБЦДЕФГХИЙКЛМНОПЯРСТУВЖЬЫЗШЩЭЮЧЪ";
    const char *p = to;
    for (int i = 0; from[i]; i++) {
        int u = u8get (&p);
        if (from[i] == c)
            return u;
    }
    return c;
}

static void on_text (const char *s)
{
    while (*s) {
        int c = u8get (&s);
        if (c < 0x80)
            c = toupper (c);
        if (rus && c < 0x80)
            c = phonetic (c);
        if (c >= 0x430 && c < 0x450)
            c -= 0x20;
        if (c < ' ' || (c >= 0x7F && ! (c >= 0x410 && c < 0x430)))
            continue;
        if (user_ready)
            type_uc (&user, c);
    }
}

/* The keys of the desk that work: the clock generator on and off, all to zero, a request. */
static double halted, halt_next;                /* since when the generator is off */

static void generator (double t)
{
    if (cpu_pid <= 0)
        return;
    if (halted) {                               /* no time has passed for the machine */
        double lost = t - halted;
        started += lost;
        op_t += lost;
        user_t += lost;
        kill (cpu_pid, SIGCONT);
        halted = 0;
    } else
        halted = t;
    halt_next = 0;
}

static void to_zero (void)
{
    if (cpu_pid > 0)
        kill (cpu_pid, SIGKILL);                /* step() loads DISPAK again */
    halted = 0;
}

static void on_key (SDL_Keycode k)
{
    switch (k) {
    case SDLK_F5: generator (now ()); return;
    case SDLK_F6: to_zero (); return;
    case SDLK_F7:
        if (lamps && state == READY)
            lamps->request = 1;                 /* the emulator takes it and clears it */
        return;
    case SDLK_TAB: rus = ! rus; return;
    }
    if (! user_ready)
        return;
    if (k == SDLK_RETURN || k == SDLK_KP_ENTER) type_uc (&user, '\r');
    if (k == SDLK_BACKSPACE) type_uc (&user, 0x7F);
}

static void step (double t)
{
    int c, st;

    if (cpu_pid > 0 && waitpid (cpu_pid, &st, WNOHANG) == cpu_pid) {
        fprintf (stderr, "glass: besm6 ended, status %x\n", st);
        cpu_pid = 0;
    }
    if (halted && cpu_pid > 0) {
        if (t - halted > 60) {                  /* whoever turned it off has gone */
            generator (t);
            dirty = 1;
        } else if (t >= halt_next) {            /* a pause of the station ends with a CONT */
            kill (cpu_pid, SIGSTOP);
            halt_next = t + 0.5;
        }
        return;
    }
    /* A start that says nothing in 25 s has failed; try again. */
    if (cpu_pid > 0 && ! user_ready && t - started > 25) {
        fprintf (stderr, "glass: no answer from DISPAK, starting again\n");
        kill (cpu_pid, SIGKILL);
        waitpid (cpu_pid, &st, 0);
        cpu_pid = 0;
    }
    if (cpu_pid <= 0) {
        if (started && t - started < 1)
            return;
        line_close (&oper);
        line_close (&user);
        term_clear ();
        on = 0;
        if (oper_paper)
            fclose (oper_paper);
        oper_paper = NULL;
        unlink ("consul.txt");
        state = DOWN;
        user_ready = sn = 0;
        halted = 0;
        cpu_start ();
        dirty = 1;
    }

    /* A line that is opened early in the start stays dumb. The lamps step 250 times a second. */
    lamps_open ();
    if (state == DOWN && lamps && lamps->head > 500 && line_open (&oper)) {
        state = BOOT;
        op_t = t;
        op_quiet = 0;
    }
    while ((c = line_get (&oper)) > 0) {
        oper_put (c);
        op_t = t;
        if (state == BOOT && c == '\n' && has (ow, 127, "СМ1П:"))
            op_quiet = 1;                       /* the last line of DISPAK's start */
    }
    if (state == BOOT && op_quiet && t - op_t > 0.15 && line_open (&user)) {
        state = READY;
        oper_paper = fopen ("consul.txt", "w");
        type_text (&oper, "ДАЙ А0\r");         /* give the machine printer 0 */
        user_t = t;
        fprintf (stderr, "glass: DISPAK is up %.1f s after the start\n", t - started);
    }

    while ((c = line_get (&user)) > 0) {
        user.heard = t;
        if (user_ready) {
            term_put (c);
            dirty = 1;
        } else if (c == '\n') {
            /* First come the simulator's greeting and noise. Then DISPAK answers a Return with
             * the names of the machine and the terminal: with that line the picture begins. */
            if (has (said, sn, "ЭВМ-3,Т002")) {
                time_t at = time (0);
                user_ready = 1;
                if (lamps && localtime (&at)->tm_hour == 0)
                    lamps->request = 1;         /* DISPAK was told 01 for its start: set the clock right */
                for (int i = 0; i < sn; i++)
                    term_put (said[i]);
                term_put ('\r');
                term_put ('\n');
                dirty = 1;
            }
            sn = 0;
        } else if (c >= ' ' && sn < 127)
            said[sn++] = c;
    }
    if (state == READY && ! user_ready && t - user_t > 1.0) {
        sn = 0;
        type_text (&user, "\r");
        user_t = t + 1;                         /* and again if it went into the noise */
    }
    line_pump (&oper, t, 0.05);
    line_pump (&user, t, 0.05);
}

/* --------------------------------------------------------------- the picture */

static void draw (double t)
{
    const uint32_t lit = 0x8CF0B0, soft = 0x2B6A48;
    rect (0, 0, W, H, 0x0A1610);
    for (int r = 0; r < TR; r++)
        for (int c = 0; c < TC; c++) {
            int x = LEFT + c * CELL_W, y = TOP + r * CELL_H;
            const uint8_t *g = scr[r][c] ? vt57[fold (scr[r][c])] : NULL;
            if (scr[r][c] && ! g)
                g = vt57[scr[r][c]];
            if (g)
                for (int j = 0; j < 7; j++)
                    for (int i = 0; i < 7; i++)
                        if (g[j] >> (6 - i) & 1) {
                            rect (x + i * DOT_W, y + j * DOT_H, DOT_W + 1, DOT_H, soft);
                            rect (x + i * DOT_W, y + j * DOT_H, DOT_W, DOT_H - 1, lit);
                        }
            if (r == cy && c == cx && (int) (t * 2) % 2)
                rect (x, y + 9 * DOT_H, 6 * DOT_W, DOT_H - 1, lit);
        }
}

int main (int argc, char **argv)
{
    SDL_Window *win;
    double last = 0;
    int blink = 0;

    if (argc != 3) {
        fprintf (stderr, "usage: glass BESM6 DISPAK.INI\n");
        return 2;
    }
    besm6 = argv[1];
    ini = argv[2];
    signal (SIGPIPE, SIG_IGN);
    for (unsigned i = 0; i < sizeof vtfont / sizeof vtfont[0]; i++)
        vt57[vtfont[i].code] = vtfont[i].row;

    /* plain X images: the default goes through OpenGL, here done by the processor */
    SDL_SetHint (SDL_HINT_FRAMEBUFFER_ACCELERATION, "0");
    if (SDL_Init (SDL_INIT_VIDEO) < 0
        || ! (win = SDL_CreateWindow ("BESM-6", 0, 0, W, H, SDL_WINDOW_BORDERLESS))) {
        fprintf (stderr, "glass: %s\n", SDL_GetError ());
        return 1;
    }
    SDL_ShowCursor (SDL_DISABLE);
    SDL_StartTextInput ();

    for (;;) {
        SDL_Event e;
        double t;
        while (SDL_PollEvent (&e)) {
            if (e.type == SDL_QUIT) {
                if (cpu_pid > 0)
                    kill (cpu_pid, SIGKILL);
                return 0;
            }
            if (e.type == SDL_KEYDOWN) { on_key (e.key.keysym.sym); }
            if (e.type == SDL_TEXTINPUT) on_text (e.text.text);
            if (e.type == SDL_WINDOWEVENT) dirty = 1;
        }
        t = now ();
        step (t);
        if (t - last >= 0.04) {
            if ((int) (t * 2) % 2 != blink) {
                blink = ! blink;
                dirty = 1;
            }
            if (dirty) {
                SDL_Surface *s = SDL_GetWindowSurface (win);
                if (s) {
                    fb = s->pixels;
                    fb_pitch = s->pitch / 4;
                    draw (t);
                    SDL_UpdateWindowSurface (win);
                }
                dirty = 0;
            }
            last = t;
        }
        SDL_Delay (8);
    }
}
