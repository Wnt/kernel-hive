/*
 * glass.c - what a museum visitor sees of the BESM-6.
 *
 * It starts SIMH's besm6 with DISPAK and shows, in one window:
 *   - the job on the tape reader, to edit, or a Videoton-340 terminal;
 *   - the paper of the line printer, overstrikes and all;
 *   - the lamps of the desks and the operator's typewriter;
 *   - a short menu.
 * The visitor's keys go only to the editor and to the user terminal. The
 * simulator's own command line is reached by this program alone.
 *
 * usage: glass BESM6-BINARY DISPAK.INI DECKS-DIR      (in a work directory)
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

enum { W = 1280, H = 960 };
enum { TOP_Y = 28, TOP_H = 404, TERM_X = 12 };
enum { PAPER_Y = 440, PAPER_W = 1048, PAPER_ROWS = 30 };
enum { SIDE_X = 988, MENU_X = 1062 };

typedef uint16_t uc;
static uint32_t *fb;
static int fb_pitch, dirty = 1;
static const uint8_t *uni8[65536];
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

static void put (int x, int y, uc ch, uint32_t c)
{
    const uint8_t *g = uni8[ch];
    if (! g)
        return;
    for (int j = 0; j < 16; j++)
        for (int i = 0; i < 8; i++)
            if (g[j] >> (7 - i) & 1 && y + j >= 0 && y + j < H && x + i < W)
                fb[(y + j) * fb_pitch + x + i] = c;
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

static void text (int x, int y, uint32_t c, const char *fmt, ...)
{
    char b[400];
    const char *p = b;
    va_list ap;
    va_start (ap, fmt);
    vsnprintf (b, sizeof b, fmt, ap);
    va_end (ap);
    for (; *p; x += 8)
        put (x, y, u8get (&p), c);
}

/* -------------------------------------------------------------- telnet lines */

struct line {
    int port, fd, iac;
    int need, code;                     /* a UTF-8 character being put together */
    uc q[512];                          /* what is still to be typed */
    int qn;
    double next;
};
static struct line oper = { .fd = -1 }, user = { .fd = -1 }, sim = { .fd = -1 };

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

/* DISPAK takes a character per tick of its slow clock: type like a person. */
static void line_pump (struct line *l, double t, double gap)
{
    char b[4];
    int n = 0, c;
    if (l->fd < 0 || ! l->qn || t < l->next)
        return;
    c = l->q[0];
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
static float glow[11][48], glow_pc[16];
static uint32_t lamps_seen;
static pid_t cpu_pid;
static const char *besm6, *ini, *decks;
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
        while ((s = strstr (b, "@PORT"))) {     /* @PORT0, @PORT1, @PORT2 */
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
    sim.port = base + 2;
    started = now ();
}

static int lamps_poll (void)
{
    static float sum[11][48], spc[16];
    uint32_t h, n;
    int i, k, changed = 0;

    if (! lamps) {
        struct stat st;
        int fd = open ("lamps.bin", O_RDWR);
        if (fd < 0)
            return 0;
        if (fstat (fd, &st) == 0 && st.st_size >= (off_t) sizeof *lamps) {
            lamps = mmap (0, sizeof *lamps, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
            if (lamps == MAP_FAILED)
                lamps = NULL;
        }
        close (fd);
        lamps_seen = 0;
        return 0;
    }
    h = lamps->head;
    n = h - lamps_seen;
    if (! n)
        return 0;
    if (n > 60)
        n = 60;
    memset (sum, 0, sizeof sum);
    memset (spc, 0, sizeof spc);
    for (uint32_t s = h - n; s != h; s++) {
        const uint64_t *w = lamps->w[s % 64];
        for (i = 0; i < 11; i++)
            for (k = 0; k < 48; k++)
                sum[i][k] += w[i] >> (47 - k) & 1;
        for (k = 0; k < 16; k++)
            spc[k] += w[11] >> (15 - k) & 1;
    }
    lamps_seen = h;
    for (i = 0; i < 11 * 48 + 16; i++) {
        float *g = i < 11 * 48 ? &glow[0][0] + i : glow_pc + i - 11 * 48;
        float v = (i < 11 * 48 ? (&sum[0][0])[i] : spc[i - 11 * 48]) / n, o = *g;
        *g = o + (v - o) * 0.55f;               /* a filament is slow */
        if ((int) (o * 15) != (int) (*g * 15))
            changed = 1;
    }
    return changed;
}

/* ---------------------------------------------------------------- the paper */

struct pline { uc *s; short n; };               /* '\r' starts an overstrike */
static struct pline *paper;
static int paper_n, paper_cap, paper_shown, paper_view = -1, job_paper;
static int paper_fd = -1;
static uc pl[1024];
static int pl_n;
static struct line pdec;                        /* only for its UTF-8 state */
static double paper_next;

static void paper_reset (void)
{
    for (int i = 0; i < paper_n; i++)
        free (paper[i].s);
    paper_n = paper_shown = pl_n = 0;
    paper_view = -1;
    if (paper_fd >= 0)
        close (paper_fd);
    paper_fd = -1;
    memset (&pdec, 0, sizeof pdec);
}

static void paper_line (void)
{
    if (paper_n == paper_cap)
        paper = realloc (paper, (paper_cap = paper_cap ? 2 * paper_cap : 512) * sizeof *paper);
    paper[paper_n].s = malloc ((pl_n + 1) * sizeof (uc));
    memcpy (paper[paper_n].s, pl, pl_n * sizeof (uc));
    paper[paper_n++].n = pl_n;
    pl_n = 0;
}

static void paper_poll (void)
{
    int c;
    if (paper_fd < 0 && (paper_fd = open ("output.txt", O_RDONLY | O_CLOEXEC)) < 0)
        return;
    if (paper_n > 12000) {                      /* tear off the oldest paper */
        const int cut = 6000;
        for (int i = 0; i < cut; i++)
            free (paper[i].s);
        memmove (paper, paper + cut, (paper_n - cut) * sizeof *paper);
        paper_n -= cut;
        paper_shown = paper_shown > cut ? paper_shown - cut : 0;
        job_paper = job_paper > cut ? job_paper - cut : 0;
        if (paper_view >= 0)
            paper_view = paper_view > cut ? paper_view - cut : 0;
    }
    for (int i = 0; i < 20000 && paper_n - paper_shown < 2000; i++) {
        pdec.fd = paper_fd;
        c = line_get (&pdec);
        if (c <= 0)
            break;
        if (c == '\n' || c == '\f') {
            /* DISPAK feeds blank paper freely: keep three lines of a gap */
            int blank = pl_n == 0;
            for (int k = 1; blank && k <= 3; k++)
                blank = paper_n >= k && paper[paper_n - k].n == 0;
            if (! blank)
                paper_line ();
            pl_n = 0;
        } else if (pl_n < 1023)
            pl[pl_n++] = c;
    }
}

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

enum { TR = 16, TC = 80 };
static uc scr[TR][TC];
static int cx, cy, esc, par[4], npar, dim;
static uc tail[64];                             /* the last characters, to look for words */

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
    memmove (tail, tail + 1, sizeof tail - sizeof (uc));
    tail[63] = c;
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

enum { OR = 9, OC = 35 };
static uc op[OR][OC];
static int ox, op_quiet;

static uc ol[128], ow[128];                      /* the line being typed, the last whole one */
static int on;

static void oper_feed (void)
{
    memmove (op[0], op[1], sizeof op[0] * (OR - 1));
    memset (op[OR - 1], 0, sizeof op[0]);
    ox = 0;
}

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
    if (c == '\r') { ox = 0; return; }
    if (c == '\n') {
        memcpy (ow, ol, sizeof ow);
        memset (ol, 0, sizeof ol);
        if (on)
            oper_feed ();
        on = 0;
        return;
    }
    if (c < ' ')
        return;
    if (on < 127)
        ol[on++] = c;
    if (ox == OC)
        oper_feed ();
    op[OR - 1][ox++] = c;
}

/* -------------------------------------------------------------- the job editor */

enum { MAXL = 300, MAXC = 80, ED_ROWS = 24 };
static uc ed[MAXL][MAXC + 1];                   /* zero-ended */
static int ed_n, ed_lock_top, ed_lock_end, ex, ey, etop;
static char ed_name[64];

static int ulen (const uc *s) { int n = 0; while (s[n]) n++; return n; }

static void deck_load (const char *name)
{
    char path[512], b[1024];
    FILE *f;
    snprintf (path, sizeof path, "%s/%s.deck", decks, name);
    if (! (f = fopen (path, "r"))) { perror (path); return; }
    memset (ed, 0, sizeof ed);
    ed_n = ed_lock_top = 0;
    while (ed_n < MAXL - 50 && fgets (b, sizeof b, f)) {
        const char *p = b;
        int n = 0, c;
        while (*p) {
            c = u8get (&p);
            if (c == '\t')
                do ed[ed_n][n++] = ' '; while (n % 8 && n < MAXC);
            else if (c >= ' ' && n < MAXC)
                ed[ed_n][n++] = c;
        }
        ed_n++;
        if (! ed_lock_top && has (ed[ed_n - 1], n, "В1А3"))
            ed_lock_top = ed_n;
    }
    fclose (f);
    ed_lock_end = 2;                            /* *END FILE and ЕКОНЕЦ */
    ex = etop = 0;
    ey = ed_lock_top;
    while (ey < ed_n - 3 && (ed[ey][0] == '*' || ed[ey][0] == 'C' || ed[ey][0] == '('))
        ey++;
}

static int deck_save (const char *path)
{
    FILE *f = fopen (path, "w");
    if (! f)
        return 0;
    for (int i = 0; i < ed_n; i++) {
        /* a group separator turns the reader's card image mode on and off */
        if (i == ed_lock_top || i == ed_n - 1)
            fputc (035, f);
        for (const uc *p = ed[i]; *p; p++) {
            if (*p < 0x80) fputc (*p, f);
            else if (*p < 0x800) fprintf (f, "%c%c", 0xC0 | *p >> 6, 0x80 | (*p & 63));
            else fprintf (f, "%c%c%c", 0xE0 | *p >> 12, 0x80 | (*p >> 6 & 63), 0x80 | (*p & 63));
        }
        fputc ('\n', f);
    }
    return fclose (f) == 0;
}

static int editable (int y) { return y >= ed_lock_top && y < ed_n - ed_lock_end; }

static void ed_clip (void)
{
    if (ey < ed_lock_top) ey = ed_lock_top;
    if (ey > ed_n - ed_lock_end - 1) ey = ed_n - ed_lock_end - 1;
    if (ex > ulen (ed[ey])) ex = ulen (ed[ey]);
    if (ex < 0) ex = 0;
    if (ey < etop) etop = ey;
    if (ey == ed_lock_top) etop = 0;
    if (ey >= etop + ED_ROWS - 1) etop = ey - ED_ROWS + 2;
}

static void ed_insert_line (int at)
{
    memmove (ed[at + 1], ed[at], (ed_n - at) * sizeof ed[0]);
    memset (ed[at], 0, sizeof ed[0]);
    ed_n++;
}

static void ed_delete_line (int at)
{
    memmove (ed[at], ed[at + 1], (ed_n - at - 1) * sizeof ed[0]);
    ed_n--;
}

static void ed_char (int c)
{
    int n = ulen (ed[ey]);
    if (n >= MAXC)
        return;
    memmove (&ed[ey][ex + 1], &ed[ey][ex], (n - ex + 1) * sizeof (uc));
    ed[ey][ex++] = c;
}

static void ed_key (SDL_Keycode k)
{
    int n = ulen (ed[ey]), m;
    switch (k) {
    case SDLK_LEFT:  if (ex) ex--; else if (editable (ey - 1)) ex = ulen (ed[--ey]); break;
    case SDLK_RIGHT: if (ex < n) ex++; else if (editable (ey + 1)) { ey++; ex = 0; } break;
    case SDLK_UP:    if (editable (ey - 1)) ey--; break;
    case SDLK_DOWN:  if (editable (ey + 1)) ey++; break;
    case SDLK_HOME:  ex = 0; break;
    case SDLK_END:   ex = n; break;
    case SDLK_RETURN: case SDLK_KP_ENTER:
        if (ed_n >= MAXL - 1)
            break;
        ed_insert_line (ey + 1);
        memcpy (ed[ey + 1], &ed[ey][ex], (n - ex) * sizeof (uc));
        memset (&ed[ey][ex], 0, (MAXC + 1 - ex) * sizeof (uc));
        for (m = 0; m < ex && ed[ey][m] == ' '; m++) {}     /* keep the indent */
        if (m < 5 && ex > 6 && ed[ey][m] >= '0' && ed[ey][m] <= '9' && ed[ey][5] == ' ')
            m = 6;                              /* after a Fortran label: column 7 */
        ey++;
        ex = 0;
        if (m + ulen (ed[ey]) < MAXC)
            while (ex < m)
                ed_char (' ');
        break;
    case SDLK_DELETE:
        if (ex < n)
            memmove (&ed[ey][ex], &ed[ey][ex + 1], (n - ex) * sizeof (uc));
        else if (editable (ey + 1) && n + ulen (ed[ey + 1]) <= MAXC) {
            memcpy (&ed[ey][n], ed[ey + 1], (ulen (ed[ey + 1]) + 1) * sizeof (uc));
            ed_delete_line (ey + 1);
        }
        break;
    case SDLK_BACKSPACE:
        if (ex) {
            ex--;
            memmove (&ed[ey][ex], &ed[ey][ex + 1], (n - ex) * sizeof (uc));
        } else if (editable (ey - 1) && (m = ulen (ed[ey - 1])) + n <= MAXC) {
            memcpy (&ed[ey - 1][m], ed[ey], (n + 1) * sizeof (uc));
            ed_delete_line (ey--);
            ex = m;
        }
        break;
    }
    ed_clip ();
}

/* ------------------------------------------------------------------ the desk */

enum { MENU, EDIT, TERM };
static int focus = MENU, back = EDIT, show = EDIT, rus, sel;
enum { DOWN, BOOT, READY } state = DOWN;
enum { J_NONE, J_WAIT, J_READ, J_RUN, J_PRINT, J_DONE } job = J_NONE;
static int job_no, job_try, job_queued, fs_typed, game_on, leaving, user_ready;
static double job_t, op_t, user_t;

static const struct { const char *label, *deck; } menu[] = {
    { "Fortran: a dying wave",     "fortran" },
    { "Fortran: shades of grey",   "shades" },
    { "Pascal: eight queens",      "pascal" },
    { "Algol: prime numbers",      "algol" },
    { "Madlen assembler: hello",   "madlen" },
    { "Bemsh assembler: hello",    "bemsh" },
    { "Write your own program",    "own" },
    { "Fox and hounds, a game",    NULL },
    { "The terminal",              NULL },
};
enum { MENU_N = sizeof menu / sizeof menu[0], M_GAME = 7, M_TERM = 8 };

static void run_job (void)
{
    if (job != J_NONE && job != J_DONE) {
        job_queued = job != J_WAIT;             /* one at a time: this one is next */
        return;
    }
    job_queued = 0;
    job = J_WAIT;
    job_try = 0;
    job_t = now ();
    paper_view = -1;
}

static void pick (int i)
{
    sel = i;
    if (menu[i].deck) {
        snprintf (ed_name, sizeof ed_name, "%s", menu[i].label);
        deck_load (menu[i].deck);
        show = focus = EDIT;
        rus = 0;
        if (i != 6)
            run_job ();
        return;
    }
    show = focus = TERM;
    rus = 1;
    if (! user_ready)
        return;
    if (i == M_GAME && ! game_on) {
        term_clear ();
        memset (tail, 0, sizeof tail);
        type_text (&user, "ИГРА 419999\r");
        game_on = 1;
    } else if (game_on && (i == M_TERM || has (tail + 58, 6, "==*"))) {
        type_text (&user, "КОНЕЦ\r");         /* out of the game, or back into it */
        leaving = 1;
    }
}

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
        if (focus == MENU) {
            if (c >= '1' && c < '1' + MENU_N)
                pick (c - '1');
            continue;
        }
        if (rus && c < 0x80)
            c = phonetic (c);
        if (c >= 0x430 && c < 0x450)
            c -= 0x20;
        if (c < ' ' || (c >= 0x7F && ! (c >= 0x410 && c < 0x430)))
            continue;
        if (focus == EDIT) {
            if (c < 0x80 && strchr ("?@#&\\~{}`", c))
                continue;                       /* not in the machine's code */
            ed_char (c);
            ed_clip ();
        } else if (user_ready && c < 0x7F + 0x400)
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
        job_t += lost;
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

static void on_key (SDL_Keycode k, int mod)
{
    int last = paper_shown - PAPER_ROWS;
    if (last < 0)
        last = 0;
    switch (k) {
    case SDLK_PAGEUP:
        paper_view = (paper_view < 0 ? last : paper_view) - PAPER_ROWS + 3;
        if (paper_view < 0)
            paper_view = 0;
        return;
    case SDLK_PAGEDOWN:
        if (paper_view >= 0 && (paper_view += PAPER_ROWS - 3) >= last)
            paper_view = last;
        return;
    case SDLK_F1: case SDLK_ESCAPE:
        if (focus == MENU)
            focus = back;
        else {
            back = focus;
            focus = MENU;
        }
        return;
    case SDLK_F2:
        show = focus = EDIT;
        run_job ();
        return;
    case SDLK_F5:
        generator (now ());
        return;
    case SDLK_F6:
        to_zero ();
        return;
    case SDLK_F7:
        if (lamps && state == READY)
            lamps->request = 1;                 /* the emulator takes it and clears it */
        return;
    case SDLK_TAB:
        if (focus != MENU)
            rus = ! rus;
        return;
    }
    if (focus == MENU) {
        if (k == SDLK_UP)   sel = (sel + MENU_N - 1) % MENU_N;
        if (k == SDLK_DOWN) sel = (sel + 1) % MENU_N;
        if (k == SDLK_RETURN || k == SDLK_KP_ENTER) pick (sel);
    } else if (focus == EDIT) {
        if (mod & KMOD_CTRL && k == SDLK_RETURN)
            run_job ();
        else
            ed_key (k);
    } else if (user_ready) {
        if (k == SDLK_RETURN || k == SDLK_KP_ENTER) type_uc (&user, '\r');
        if (k == SDLK_BACKSPACE) type_uc (&user, 0x7F);
    }
}

/* Where the program's own output starts: after the last *EXECUTE of the job. */
static int results_at (void)
{
    int at = -1, err = -1;
    for (int i = job_paper; i < paper_n; i++) {
        if (has (paper[i].s, paper[i].n, "*ЕХЕСUТЕ"))
            at = i;
        if (err < 0 && at < 0 && has (paper[i].s, paper[i].n, "*NАМЕ"))
            err = i;
    }
    if (at < 0)
        at = err;                               /* no run: the listing with its errors */
    if (at < 0)
        at = job_paper;
    if (at > paper_n - PAPER_ROWS)
        at = paper_n - PAPER_ROWS;
    return at < 0 ? 0 : at;
}

/* DISPAK signs every listing with the printer's name. */
static int paper_ended (void)
{
    for (int i = paper_n - 1; i >= job_paper; i--)
        if (has (paper[i].s, paper[i].n, "*АЦПУ-0"))
            return 1;
    return 0;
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
    if (cpu_pid > 0 && state != READY && t - started > 25) {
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
        line_close (&sim);
        paper_reset ();
        term_clear ();
        memset (op, 0, sizeof op);
        on = ox = 0;
        if (oper_paper)
            fclose (oper_paper);
        oper_paper = NULL;
        unlink ("consul.txt");
        state = DOWN;
        user_ready = game_on = leaving = 0;
        halted = 0;
        if (job != J_NONE)
            job = J_WAIT;
        cpu_start ();
        dirty = 1;
    }

    if (state == DOWN && line_open (&oper)) {
        state = BOOT;
        op_t = t;
        op_quiet = 0;
    }
    while ((c = line_get (&oper)) > 0) {
        oper_put (c);
        op_t = t;
        dirty = 1;
        if (state == BOOT && c == '\n' && has (ow, 127, "СМ1П:"))
            op_quiet = 1;                       /* the last line of DISPAK's start */
        if (c == '\n') {
            if (job == J_READ && has (ow, 127, "Л075")) {
                job = J_RUN;
                job_t = t;
            } else if (job == J_READ && has (ow, 127, "Л0 000000") && job_try < 3) {
                job = J_WAIT;                   /* the first tapes after a start may misread */
                op_t = t + 1;
            } else if (job == J_READ && has (ow, 127, "Л0 ")) {
                job = J_DONE;                   /* the job card was refused */
                job_t = t;
            } else if (job == J_RUN && (has (ow, 127, "KЗ(") || has (ow, 127, "ОЗ("))) {
                job = J_PRINT;
                job_t = t;
            }
        }
    }
    if (state == BOOT && op_quiet && t - op_t > 0.15 && line_open (&sim) && line_open (&user)) {
        state = READY;
        memset (op, 0, sizeof op);              /* noise from before the clock settled */
        oper_paper = fopen ("consul.txt", "w");
        type_text (&oper, "ДАЙ А0\r");         /* give the machine printer 0 */
        user_t = t;
        fprintf (stderr, "glass: DISPAK is up %.1f s after the start\n", t - started);
    }

    while ((c = line_get (&user)) > 0) {
        if (! user_ready)
            continue;                           /* the simulator's greeting */
        term_put (c);
        if (has (tail, 64, "КОНЕЦ СЕАНСА") || has (tail, 64, "ЭВМ-3,Т002"))
            game_on = 0;
        if (leaving && has (tail + 61, 3, "==*"))
            type_text (&user, "КОНЕЦ\r");
        if (leaving && ! game_on) {
            leaving = 0;
            term_clear ();
            memset (tail, 0, sizeof tail);
            type_text (&user, "\r");
            if (sel == M_GAME)
                pick (M_GAME);
        }
        dirty = 1;
    }
    if (state == READY && ! user_ready && t - user_t > 1.0) {
        user_ready = 1;
        type_text (&user, "\r");
        if (show == TERM && sel == M_GAME)
            pick (M_GAME);
    }
    while ((c = line_get (&sim)) > 0)
        if (c == '>' && job == J_READ && ! fs_typed) {
            fs_typed = 1;                       /* the simulator took the command: the tape is on */
            type_text (&oper, "FS8\r");         /* read the tape on reader 0 */
            oper.next = t + 0.15;
        }

    if (job == J_WAIT && user_ready && ! oper.qn && t - op_t > 0.4) {
        char name[64], cmd[128];
        snprintf (name, sizeof name, "job%d.txt", ++job_no);
        if (deck_save (name)) {
            snprintf (cmd, sizeof cmd, "attach -t fs0 %s\r", name);
            if (write (sim.fd, cmd, strlen (cmd)) < 0) {}
            fs_typed = 0;
            job = J_READ;
            job_try++;
            job_t = t;
            job_paper = paper_n;
            if (job_no > 2) {
                snprintf (name, sizeof name, "job%d.txt", job_no - 2);
                unlink (name);
            }
        }
    }
    if ((job == J_READ && t - job_t > 25) || (job == J_RUN && t - job_t > 150))
        job = J_DONE;
    if (job == J_DONE && job_queued)
        run_job ();
    line_pump (&oper, t, 0.05);
    line_pump (&user, t, 0.05);

    paper_poll ();
    if (paper_shown < paper_n && t >= paper_next) {
        /* the drum printer's pace, four times over; a long listing goes by in leaps */
        paper_shown += 1 + (paper_n - paper_shown) / 200;
        paper_next = t + 0.025;
        dirty = 1;
        if (job == J_PRINT)
            job_t = t;
    }
    if (job == J_PRINT && paper_shown == paper_n
        && (t - job_t > 12 || (t - job_t > 0.3 && paper_ended ()))) {
        job = J_DONE;
        fprintf (stderr, "glass: job %d printed %.1f s after the start\n", job_no, t - started);
        paper_view = results_at ();
        dirty = 1;
    }
}

/* --------------------------------------------------------------- the picture */

static void lamp (int x, int y, float v)
{
    int r = 60 + 195 * v, g = 38 + 150 * v, b = 26 + 44 * v;
    uint32_t c = r << 16 | g << 8 | b;
    rect (x, y + 1, 5, 5, c);
    rect (x + 1, y, 3, 7, c);
    if (v > 0.5f)
        rect (x + 1, y + 2, 2, 2, 0xFFF2C8);
}

static void draw_lamps (void)
{
    static const char *name[] = { "АККУМУЛЯТОР  accumulator", "РМР  low bits", "ГРП  interrupts" };
    const uint32_t ink = 0x9A968A;
    int y = TOP_Y, x = SIDE_X;

    rect (SIDE_X - 6, 0, W - SIDE_X + 6, 212, 0x23262A);
    text (x, 6, ink, "БРЗ 0-7  write buffers, 48 bits");
    for (int i = 0; i < 11; i++) {
        if (i >= 8) {
            text (x, y + 1, ink, "%s", name[i - 8]);
            y += 18;
        }
        for (int k = 0; k < 48; k++)
            lamp (x + k * 6, y, glow[i][k]);
        y += i < 8 ? 10 : 11;
    }
    text (x, y + 1, ink, "СчАС  program counter");
    for (int k = 0; k < 16; k++)
        lamp (x + 192 + k * 6, y + 5, glow_pc[k]);
}

static void draw_oper (void)
{
    int y = 214;
    rect (SIDE_X - 6, y, W - SIDE_X + 6, TOP_Y + TOP_H - y, 0xE4DCC6);
    text (SIDE_X, y + 4, 0x7A5A3A, "THE OPERATOR'S TYPEWRITER");
    for (int i = 0; i < OR; i++)
        for (int k = 0; k < OC; k++)
            if (op[i][k] > ' ')
                put (SIDE_X + k * 8, y + 26 + i * 20, op[i][k], 0x2A2A38);
}

static void draw_term (double t)
{
    const uint32_t on = 0x8CF0B0, soft = 0x2B6A48;
    int x0 = TERM_X, y0 = TOP_Y;
    rect (0, 0, SIDE_X - 6, TOP_Y + TOP_H, 0x2E3134);
    text (12, 6, 0xC8C4B4, "VIDEOTON-340 terminal T002     typing %s, Tab changes",
          rus ? "РУССКИЕ буквы" : "LATIN letters");
    rect (x0 - 6, y0 - 2, 960 + 12, TOP_H - 2, 0x0A1610);
    for (int r = 0; r < TR; r++)
        for (int c = 0; c < TC; c++) {
            int x = x0 + c * 12, y = y0 + 1 + r * 25;
            const uint8_t *g = scr[r][c] ? vt57[fold (scr[r][c])] : NULL;
            if (scr[r][c] && ! g)
                g = vt57[scr[r][c]];
            if (g)
                for (int j = 0; j < 7; j++)
                    for (int i = 0; i < 7; i++)
                        if (g[j] >> (6 - i) & 1) {
                            rect (x + i * 2 - 2, y + 1 + j * 3, 3, 3, soft);
                            rect (x + i * 2 - 2, y + 1 + j * 3, 2, 2, on);
                        }
            if (r == cy && c == cx && (focus != TERM || (int) (t * 2) % 2))
                rect (x, y + 22, 10, 2, on);
        }
    if (! user_ready)
        text (x0 + 380, y0 + 190, on, "THE MACHINE IS STARTING");
}

static void draw_edit (double t)
{
    const uint32_t ink = 0x22222C, grey = 0x9A8F78;
    const char *f = ed_name;
    int y0 = TOP_Y, hx = 700;
    rect (0, 0, SIDE_X - 6, TOP_Y + TOP_H, 0x2E3134);
    text (12, 6, 0xC8C4B4, "THE JOB ON THE TAPE READER   %s", f);
    rect (6, y0 - 2, SIDE_X - 18, TOP_H - 2, 0xEFE6CB);
    for (int r = 0; r < ED_ROWS && etop + r < ed_n; r++) {
        int l = etop + r, y = y0 + 4 + r * 16;
        if (l == ey && focus == EDIT)
            rect (40, y, 648, 16, 0xF9F3DF);
        text (12, y, grey, "%3d", l + 1);
        for (int c = 0; ed[l][c]; c++)
            put (44 + c * 8, y, ed[l][c], editable (l) ? ink : grey);
        if (l == ey && focus == EDIT && (int) (t * 2) % 2)
            rect (44 + ex * 8, y + 13, 8, 2, 0xB02020);
    }
    rect (692, y0 + 6, 1, TOP_H - 20, 0xC9BE9E);
    text (hx, y0 + 6, 0xB02020, "F2 runs this job");
    text (hx, y0 + 30, ink, "Change what is in black. The grey");
    text (hx, y0 + 46, ink, "lines tell the system who you are");
    text (hx, y0 + 62, ink, "and how much the job may use.");
    text (hx, y0 + 90, ink, "The machine has 48-bit words, but");
    text (hx, y0 + 106, ink, "capital letters only. Russian А");
    text (hx, y0 + 122, ink, "and Latin A are one letter to it.");
    text (hx, y0 + 150, ink, "Tab: %s", rus ? "now РУССКИЕ, press for Latin" : "now LATIN, press for Russian");
    if (rus) {
        text (hx, y0 + 178, grey, "A А  B Б  C Ц  D Д  E Е  F Ф  G Г");
        text (hx, y0 + 194, grey, "H Х  I И  J Й  K К  L Л  M М  N Н");
        text (hx, y0 + 210, grey, "O О  P П  Q Я  R Р  S С  T Т  U У");
        text (hx, y0 + 226, grey, "V В  W Ж  X Ь  Y Ы  Z З");
        text (hx, y0 + 242, grey, "[ Ш  ] Щ  \\ Э  ` Ю  ; Ч  ' Ъ");
    }
    {
        static const char *say[] = { "", "Waiting for the machine", "Reading the tape",
                                     "The job is running", "Printing", "Done: see the paper below" };
        text (hx, y0 + 340, 0xB02020, "%s", job_queued ? "After the job before it" : say[job]);
        if (job == J_DONE)
            text (hx, y0 + 358, ink, "PgUp and PgDn turn the paper");
    }
}

static void draw_paper (void)
{
    int bot = H - 26, first = paper_view >= 0 ? paper_view : paper_shown - PAPER_ROWS;
    rect (0, TOP_Y + TOP_H, PAPER_W + 8, bot - TOP_Y - TOP_H, 0x1C1E20);
    rect (4, PAPER_Y - 4, PAPER_W, bot - PAPER_Y + 2, 0xF4F1E6);
    for (int r = -1; r < PAPER_ROWS; r++) {
        int i = first + r, y = PAPER_Y + r * 16;
        if (r < 0)
            continue;
        if (((i + 300000) / 3) % 2)
            rect (16, y, PAPER_W - 24, 16, 0xE4EEE2);
        if ((i + 300000) % 2) {                 /* the sprocket holes */
            rect (7, y + 5, 6, 6, 0x1C1E20);
            rect (PAPER_W - 5, y + 5, 6, 6, 0x1C1E20);
        }
        if (i < 0 || i >= paper_shown)
            continue;
        for (int k = 0, c = 0; k < paper[i].n; k++) {
            uc u = paper[i].s[k];
            if (u == '\r') { c = 0; continue; }
            if (u > ' ' && c < 128) {
                /* a hammer hits a turning drum: letters stand a little high or low */
                int w = (c * 7 + i * 13 + u) % 11;
                put (18 + c * 8, y + (w == 0) - (w == 1), u, 0x26262E);
            }
            c++;
        }
    }
    if (paper_view >= 0 && paper_view + PAPER_ROWS < paper_shown)
        text (PAPER_W - 130, bot - 18, 0xB02020, "PgDn: more");
}

static void draw_menu (void)
{
    int x = MENU_X, y = PAPER_Y - 4, bot = H - 26;
    const uint32_t ink = 0xD8D4C4, lo = 0x96928A, hi = 0xF0C060;
    rect (PAPER_W + 8, TOP_Y + TOP_H, W, bot - TOP_Y - TOP_H, 0x1C1E20);
    text (x, y, hi, "БЭСМ-6   Moscow, 1968");
    text (x, y + 24, focus == MENU ? hi : lo, focus == MENU ? "Press a number:" : "Esc, then a number:");
    for (int i = 0; i < MENU_N; i++) {
        int yy = y + 48 + i * 20;
        if (focus == MENU && i == sel)
            rect (x - 4, yy - 1, W - x, 18, 0x4A4636);
        text (x, yy, focus == MENU ? ink : lo, "%d %s", i + 1, menu[i].label);
    }
    y += 248;
    if (show == TERM && sel == M_GAME) {
        static const char *s[] = { "FOX AND HOUNDS", "",
            "It asks: need the rules?", "Want to play white (ББ)?", "ДА  yes: type DA, Enter",
            "НЕТ no:  type NET, Enter", "", "Three whites try to pin", "the black one (ЧЧ) and may",
            "not step back. A move, by", "the numbers:  0-2  Enter", "", "СДАЮСЬ: give up (SDAUSX)",
            "КОНЕЦ:  the end (KONEC)" };
        for (unsigned i = 0; i < sizeof s / sizeof s[0]; i++)
            text (x, y + i * 18, i ? ink : hi, "%s", s[i]);
    } else if (show == TERM) {
        static const char *s[] = { "THE TERMINAL", "",
            "Type and press Enter:", "ВРЕ   (VRE)   the time", "ДАТ   (DAT)   the date",
            "ВЦПП  (VCPP)  jobs now", "КРАБ  (KRAB)  the archive", "", 
            "With Tab on РУССКИЕ your", "keys give the Russian", "letter that sounds alike." };
        for (unsigned i = 0; i < sizeof s / sizeof s[0]; i++)
            text (x, y + i * 18, i ? ink : hi, "%s", s[i]);
    } else {
        static const char *s[] = { "WHAT YOU SEE", "",
            "A tape is read, the DISPAK", "system runs the job, the", "printer lists it: program,",
            "results, and then the bill", "for seconds and paper.", "",
            "Works here as it did then,", "only about 4 times faster." };
        for (unsigned i = 0; i < sizeof s / sizeof s[0]; i++)
            text (x, y + i * 18, i ? ink : hi, "%s", s[i]);
    }
}

static void draw (double t)
{
    static const char *help[] = {
        "1-9 choose    arrows and Enter also    PgUp PgDn turn the paper    Esc back",
        "F2 run the job    arrows, Enter, Backspace edit    Tab Russian or Latin    PgUp PgDn paper    Esc menu",
        "type, then Enter    Tab Russian or Latin letters    PgUp PgDn paper    Esc menu" };
    if (show == TERM) draw_term (t); else draw_edit (t);
    draw_lamps ();
    draw_oper ();
    draw_paper ();
    draw_menu ();
    rect (0, H - 24, W, 24, 0x3A3222);
    text (12, H - 20, 0xF0E0B0, "%s", halted ? "The clock generator is off: F5 turns it on again" : help[focus]);
    text (W - 316, H - 20, 0xC8B888, "F5 generator  F6 to zero  F7 request");
}

int main (int argc, char **argv)
{
    SDL_Window *win;
    double last = 0;
    int blink = 0;
    unsigned frame = 0;

    if (argc != 4) {
        fprintf (stderr, "usage: glass BESM6 DISPAK.INI DECKS\n");
        return 2;
    }
    besm6 = argv[1];
    ini = argv[2];
    decks = argv[3];
    signal (SIGPIPE, SIG_IGN);
    for (unsigned i = 0; i < sizeof vtfont / sizeof vtfont[0]; i++)
        vt57[vtfont[i].code] = vtfont[i].row;
    for (unsigned i = 0; i < sizeof unifont / sizeof unifont[0]; i++)
        uni8[unifont[i].code] = unifont[i].row;

    /* plain X images: the default goes through OpenGL, here done by the processor */
    SDL_SetHint (SDL_HINT_FRAMEBUFFER_ACCELERATION, "0");
    if (SDL_Init (SDL_INIT_VIDEO) < 0
        || ! (win = SDL_CreateWindow ("BESM-6", 0, 0, W, H, SDL_WINDOW_BORDERLESS))) {
        fprintf (stderr, "glass: %s\n", SDL_GetError ());
        return 1;
    }
    SDL_ShowCursor (SDL_DISABLE);
    SDL_StartTextInput ();

    pick (0);                                   /* something on the paper at once */
    focus = MENU;
    for (;;) {
        SDL_Event e;
        double t;
        while (SDL_PollEvent (&e)) {
            if (e.type == SDL_QUIT) {
                if (cpu_pid > 0)
                    kill (cpu_pid, SIGKILL);
                return 0;
            }
            if (e.type == SDL_KEYDOWN) { on_key (e.key.keysym.sym, e.key.keysym.mod); dirty = 1; }
            if (e.type == SDL_TEXTINPUT) { on_text (e.text.text); dirty = 1; }
            if (e.type == SDL_WINDOWEVENT) dirty = 1;
        }
        t = now ();
        step (t);
        if (t - last >= 0.04) {
            int lit = (++frame & 1) && lamps_poll ();
            if ((int) (t * 2) % 2 != blink) {
                blink = ! blink;
                dirty = 1;
            }
            if (dirty || lit) {
                SDL_Surface *s = SDL_GetWindowSurface (win);
                if (s) {
                    fb = s->pixels;
                    fb_pitch = s->pitch / 4;
                    if (dirty) {
                        draw (t);
                        SDL_UpdateWindowSurface (win);
                    } else {
                        SDL_Rect a = { SIDE_X - 6, 0, W - SIDE_X + 6, 212 };
                        draw_lamps ();
                        SDL_UpdateWindowSurfaceRects (win, &a, 1);
                    }
                }
                dirty = 0;
            }
            last = t;
        }
        SDL_Delay (8);
    }
}
