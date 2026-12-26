/* The museum's PDP-1: one X11 window with the Type 30 display, the console
 * typewriter and the operator's console, around the processor of the PiDP-1
 * project (Angelo Papenhoff's blincolnlights/pdp1/pdp1.c, MIT) with a plain
 * Type 30 (pdp1-type30.patch).
 *
 * It replaces that project's panel driver, network services, OpenGL display
 * and telnet typewriter: no GPIO, no GPU, no sockets, one thread.  The machine
 * runs in slices of one picture, so that the picture and the machine keep
 * step, also after the process was stopped for a while.
 *
 * usage: pdp1view   (PDP1_ASSETS: folder with tapes/ and font.ttf;
 *                    PDP1_LAMPS: file for the lamps of the museum's 3D model)
 *        pdp1view -lamps   prints the station's line SH_REGISTER_LAMPS
 */
#include <fcntl.h>
#include <math.h>
#include <signal.h>
#include <sys/ipc.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/shm.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#include <X11/Xlib.h>
#include <X11/XKBlib.h>
#include <X11/Xutil.h>
#include <X11/extensions/XShm.h>
#include <X11/keysym.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <png.h>
#ifdef __SSE2__
#include <emmintrin.h>
#endif

#include "common.h"
#include "pdp1.h"
#include "panel_pidp1.h"

#include <stdarg.h>

void panic(const char *fmt, ...)
{
	va_list ap;
	va_start(ap, fmt);
	fprintf(stderr, "pdp1view: ");
	vfprintf(stderr, fmt, ap);
	fprintf(stderr, "\n");
	exit(1);
}

/* ------------------------------------------------------------------ sizes */
enum {
	WIN = 1088,	/* the glass one sees: 251 mm, and 235 mm of it are the raster */
	MARGIN = 32,
	TILE = 32,
	NT = WIN/TILE,
	STRIP = WIN - 30,	/* the line of programs at the bottom */
	PANELW = 800, PANELH = 448, PANELX = (WIN-PANELW)/2,
	SMALL = WIN/2,	/* the tube beside the open console */
	SMALLY = 16,
	PANELY = SMALLY + SMALL + 14,
	PAPERX = 74, PAPERW = WIN - 2*PAPERX, PAPERY = 556, PAPERH = STRIP - 6 - PAPERY,
};

static PDP1 machine, *pdp = &machine;
static const char *assets = "/opt/pdp1";
static int fps = 30;
static u32 *screen;	/* WIN x WIN, 0x00rrggbb */
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec*1e-9; }

/* --------------------------------------------------------------- programs */
enum { SPACEWAR, MINSKYTRON, SNOWFLAKE, TYPEWRITER, NPROG };
static const struct Program {
	const char *name, *tape, *about;
	int start;		/* address the tape starts at, set on the ADDRESS switches */
	int tw;
	const char *card[2];	/* how it is played, shown while nobody does */
} programs[NPROG] = {
	{ "Spacewar!", "spacewar48.rim", "MIT, 1962. Two ships, two players, one keyboard.", 4, 0,
	  { "NEEDLE, upper right   A D turn   W thrust   S fire   Q hyperspace",
	    "WEDGE, lower left   J L or arrows turn   I thrust   K fire   U hyperspace" } },
	{ "Minskytron", "minskytron.rim", "Marvin Minsky. Three circles that disturb each other.", 0500, 0677721,
	  { "SPACE  a new pattern on the TEST WORD switches",
	    "C  opens the console: set the 18 switches yourself" } },
	{ "Snowflake", "snowflake_sa-100.bin", "Moving dots, mirrored and turned into a snow crystal.", 0100, 0,
	  { "SPACE  flips sense switch 2: it grows from the corners",
	    "C  opens the console with its lamps and switches" } },
	{ "Expensive Typewriter", "et.rim", "Steve Piner, 1961. One of the first text editors.", 0, 0,
	  { "", "" } },
};
static int prog;
static bool consoleopen, menuopen;
static int menusel;
static double lastinput = -1000;

/* ---------------------------------------- what pdp1.c wants from the others */
int doaudio, testmode, dbg_anywp;
void dbg_readmem(PDP1 *p, Addr a, Word v) { (void)p; (void)a; (void)v; }
void dbg_writemem(PDP1 *p, Addr a, Word v) { (void)p; (void)a; (void)v; }
u64 gettime(void) { return 0; }
int hasinput(int fd) { (void)fd; return 0; }
int dial(const char *h, int p) { (void)h; (void)p; return -1; }
char **split(char *l, int *n) { (void)l; *n = 0; return calloc(1, sizeof(char*)); }
NetConn *netsvc_adopt(NetSvc *s, int fd) { (void)s; (void)fd; return nil; }

/* ----------------------------------------------------------- the P7 screen */
static u16 blue[WIN*WIN] __attribute__((aligned(64)));	/* the flash */
static u16 glow[WIN*WIN] __attribute__((aligned(64)));	/* the afterglow */
static u32 tube[WIN*WIN];		/* both as colours */
static u8 lit[NT*NT];
static u32 bluelut[256], glowlut[256];
static u16 spot[8][7][7];
static u16 bluekeep, glowkeep, glowloss;
static u32 dpytime;			/* µs, of the last point */
static u32 frameend;
static unsigned long npoints;
static bool fast;			/* reading a tape at full speed: nothing to see */

static u32 rgb(double r, double g, double b)
{
	double c[3] = { r, g, b };
	u32 v = 0;
	for(int i = 0; i < 3; i++)
		v = v<<8 | (u32)(fmin(1, fmax(0, c[i]))*255 + 0.5);
	return v;
}

/* Colours, spot sizes and decay are those of the project's p7sim, brighter by
 * GAIN: there the picture fills a dark room, here it hangs in a lit hall. */
#define GAIN 1.45
static void inittube(void)
{
	for(int i = 0; i < 256; i++) {
		double w = i/255.0, y = i/255.0;
		bluelut[i] = rgb(GAIN*0.24*w, GAIN*0.667*w, GAIN*0.969*w);
		double p1[4] = { 0.9*0.475, 0.9*0.8, 0.9*0.243, 0.9 };
		double p2[4] = { 0.975*0.494, 0.975*0.729, 0.975*0.118, 0 };
		double m[4];
		for(int k = 0; k < 4; k++)
			m[k] = p2[k]*(1-y) + p1[k]*y;
		double a = 0.663*(m[3] + (1-cos(M_PI*m[3]))/2)/2;
		glowlut[i] = rgb(GAIN*m[0]*a, GAIN*m[1]*a, GAIN*m[2]*a);
	}
	for(int i = 0; i < 8; i++) {
		double r = 512*(0.0018 + (0.0055-0.0018)*i/7), br = 0.25 + 0.75*i/7;
		for(int y = 0; y < 7; y++)
			for(int x = 0; x < 7; x++) {
				double d = ((x-3)*(x-3) + (y-3)*(y-3))/(r*r);
				spot[i][y][x] = d < 1 ? (1-d)*br*65535 : 0;
			}
	}
	bluekeep = 65535*pow(0.5, 1000.0/fps/50);
	glowkeep = 65535*pow(0.987, 30.0/fps);
	glowloss = 130*30/fps;
}

static void plot(int x, int y, int in)
{
	int age = frameend - dpytime;	/* µs until the picture is taken */
	double fade = pow(0.5, age > 0 ? age/50000.0 : 0);
	u32 f = fade*65535;
	int cx = x + MARGIN, cy = 1023 - y + MARGIN;
	npoints++;
	for(int j = 0; j < 7; j++) {
		int o = (cy+j-3)*WIN + cx - 3;
		for(int i = 0; i < 7; i++) {
			u32 s = spot[in][j][i], b = s*(u64)f >> 16;
			if(b > blue[o+i]) blue[o+i] = b;
			if(s > glow[o+i]) glow[o+i] = s;
		}
	}
	for(int j = -3; j <= 3; j += 6)
		for(int i = -3; i <= 3; i += 6)
			lit[(cy+j)/TILE*NT + (cx+i)/TILE] = 1;
}

int netsvc_nconn(NetSvc *svc) { return svc != nil; }	/* display 0 has a client, display 1 none */
void netsvc_broadcast(NetSvc *svc, const void *buf, int n)
{
	static int esc;
	const u32 *cmd = buf;
	(void)svc;
	for(n /= 4; n > 0; n--, cmd++) {
		u32 dt = *cmd>>23;
		if(esc) { esc = 0; dpytime += *cmd; }
		else if(dt == 511) esc = 1;
		else {
			dpytime += dt;
			if(!fast)
				plot(*cmd & 1023, *cmd>>10 & 1023, *cmd>>20 & 7);
		}
	}
}
void flushdpy(DispCon *d);

/* c[] += d[] for the 32 colours of a row, each channel up to 255 */
static inline void addrow(u32 *c, const u32 *d)
{
	for(int x = 0; x < TILE; x += 4) {
#ifdef __SSE2__
		__m128i a = _mm_loadu_si128((__m128i*)(c+x)), b = _mm_loadu_si128((__m128i*)(d+x));
		_mm_storeu_si128((__m128i*)(c+x), _mm_adds_epu8(a, b));
#else
		u8 *a = (u8*)(c+x);
		const u8 *b = (const u8*)(d+x);
		for(int k = 0; k < 16; k++) a[k] = a[k]+b[k] > 255 ? 255 : a[k]+b[k];
#endif
	}
}

/* One picture later.  Returns through `changed' the tiles that were drawn. */
static void agetube(u8 *changed)
{
	memset(changed, 0, NT*NT);
	for(int t = 0; t < NT*NT; t++) {
		if(!lit[t]) continue;
		int o = (t/NT*WIN + t%NT)*TILE;
		u32 any = 0;
		for(int y = 0; y < TILE; y++, o += WIN) {
			u16 *b = blue+o, *g = glow+o;
			u32 *p = tube+o;
			u32 row = 0, flash = 0;
			for(int x = 0; x < TILE; x++) row |= g[x], flash |= b[x];
			if(!(row | flash)) { memset(p, 0, TILE*4); continue; }
			for(int x = 0; x < TILE; x++) p[x] = glowlut[g[x]>>8];
			if(flash>>8) {
				u32 d[TILE];
				for(int x = 0; x < TILE; x++) d[x] = bluelut[b[x]>>8];
				addrow(p, d);
			}
			for(int x = 0; x < TILE; x++) {
				u16 v = (u32)g[x]*glowkeep >> 16;
				g[x] = v > glowloss ? v-glowloss : 0;
				b[x] = (u32)b[x]*bluekeep >> 16;
				any |= g[x] | b[x]>>8;
			}
		}
		changed[t] = 1;
		if(!any) lit[t] = 0;
	}
}

static void cleartube(void)
{
	memset(blue, 0, sizeof blue);
	memset(glow, 0, sizeof glow);
	memset(tube, 0, sizeof tube);
	memset(lit, 0, sizeof lit);
}

/* ----------------------------------------------------- pictures and letters */
typedef struct { int w, h; u8 *px; } Image;	/* rgba */

static Image loadpng(const void *mem, size_t len)
{
	png_image p = { .version = PNG_IMAGE_VERSION };
	Image m = { 0 };
	if(!png_image_begin_read_from_memory(&p, mem, len)) panic("bad picture");
	p.format = PNG_FORMAT_RGBA;
	m.w = p.width, m.h = p.height;
	m.px = malloc(PNG_IMAGE_SIZE(p));
	if(!png_image_finish_read(&p, nil, m.px, 0, nil)) panic("bad picture");
	return m;
}

static inline void blend(u32 *d, int r, int g, int b, int a)
{
	int R = *d>>16 & 255, G = *d>>8 & 255, B = *d & 255;
	R += (r-R)*a/255, G += (g-G)*a/255, B += (b-B)*a/255;
	*d = R<<16 | G<<8 | B;
}

static void drawimage(Image *m, int x, int y, int alpha)
{
	for(int j = 0; j < m->h; j++)
		for(int i = 0; i < m->w; i++) {
			u8 *p = m->px + 4*(j*m->w + i);
			if(p[3]) blend(&screen[(y+j)*WIN + x+i], p[0], p[1], p[2], p[3]*alpha/255);
		}
}

static void fill(int x, int y, int w, int h, u32 c, int a)
{
	for(int j = y; j < y+h; j++)
		for(int i = x; i < x+w; i++)
			if(a == 255) screen[j*WIN+i] = c;
			else blend(&screen[j*WIN+i], c>>16, c>>8 & 255, c & 255, a);
}

typedef struct { int w, h, left, top; u8 *px; } Glyph;
static FT_Face face;
static struct { int size; int adv; Glyph g[0x2300]; } fonts[3];

static Glyph *glyph(int f, int c)
{
	Glyph *g = &fonts[f].g[c];
	if(!g->px) {
		FT_Set_Pixel_Sizes(face, 0, fonts[f].size);
		if(FT_Load_Char(face, c, FT_LOAD_RENDER)) return nil;
		FT_Bitmap *b = &face->glyph->bitmap;
		g->w = b->width, g->h = b->rows;
		g->left = face->glyph->bitmap_left, g->top = face->glyph->bitmap_top;
		g->px = malloc(g->w*g->h + 1);
		for(int y = 0; y < g->h; y++) memcpy(g->px + y*g->w, b->buffer + y*b->pitch, g->w);
		fonts[f].adv = face->glyph->advance.x>>6;
	}
	return g;
}

static void putch(int f, int c, int x, int y, u32 col, int a)
{
	Glyph *g = glyph(f, c);
	if(!g) return;
	for(int j = 0; j < g->h; j++)
		for(int i = 0; i < g->w; i++) {
			int px = x+g->left+i, py = y-g->top+j;
			if(px >= 0 && px < WIN && py >= 0 && py < WIN)
				blend(&screen[py*WIN+px], col>>16, col>>8 & 255, col & 255, g->px[j*g->w+i]*a/255);
		}
}

static int textw(int f, const char *s) { glyph(f, 'x'); return strlen(s)*fonts[f].adv; }
static int text(int f, const char *s, int x, int y, u32 col, int a)
{
	glyph(f, 'x');
	for(; *s; s++, x += fonts[f].adv) putch(f, (u8)*s, x, y, col, a);
	return x;
}
static void center(int f, const char *s, int y, u32 col, int a) { text(f, s, (WIN-textw(f, s))/2, y, col, a); }

/* ------------------------------------------------------ the operator's console */
#define SDL_Texture Image	/* the project's table of lamps and switches */
typedef struct { int x, y, w, h; } SDL_Rect;
typedef struct Grid { float xoff, yoff, xscl, yscl; } Grid;
typedef struct Element Element;
struct Element { SDL_Texture *tex; Grid *grid; float x, y; int state, active; SDL_Rect r; };
#include "art/panelart.inc"
#include "art/pdp1art.inc"
static Image paneltex, lamptex[2], switchtex[2], hswitchtex[2], keytex[3];
static Grid grid1, grid2;
#include "vpanel_pdp1/elements.inc"
static Element *extsw, *tasw, *twsw, *miscsw, *sssw;
static u32 lampsum[nelem(lights)], lampn;
static bool readinkey;

static void initconsole(void)
{
#define LOAD(t, n) t = loadpng(n##_png, n##_png_len)
	LOAD(paneltex, pdp1_panel);
	LOAD(lamptex[0], lamp_off); LOAD(lamptex[1], lamp_on);
	LOAD(switchtex[0], switch_d); LOAD(switchtex[1], switch_u);
	LOAD(hswitchtex[0], switch_r); LOAD(hswitchtex[1], switch_l);
	LOAD(keytex[0], key_n); LOAD(keytex[1], key_d); LOAD(keytex[2], key_u);
	float scl = 800.0/500.0;	/* mm to pixels */
	grid1 = (Grid){ 4.5*scl + 12.95*scl/2, 2.56*scl, 12.95*scl, 12.9*scl };
	grid2 = grid1;
	grid2.xoff = 1.05*scl + grid2.xscl/2;
	Element *of[] = { lights, switches, keys };
	int n[] = { nelem(lights), nelem(switches), nelem(keys) };
	for(int k = 0; k < 3; k++)
		for(int i = 0; i < n[k]; i++) {
			Element *e = &of[k][i];
			e->r = (SDL_Rect){ e->grid->xoff - e->tex->w/2 + e->grid->xscl*e->x,
				e->grid->yoff - e->tex->h/2 + e->grid->yscl*e->y, e->tex->w, e->tex->h };
		}
	extsw = switches, tasw = extsw+1, twsw = tasw+16, miscsw = twsw+18, sssw = miscsw+3;
}

static void setsw(Element *e, int n, int v) { for(int i = 0; i < n; i++) e[i].state = v>>(n-1-i) & 1; }
static int getsw(Element *e, int n) { int v = 0; for(int i = 0; i < n; i++) v = v<<1 | e[i].state; return v; }

/* The lamps for a front end outside: PDP1_LAMPS names a file, a ring of
 * samples of what the lamps show, 250 a second of the machine's time.  The
 * reader averages the samples of one picture, as a lamp's filament did.  The
 * same layout as the BESM-6's. */
enum { LAMP_RING = 64, LAMP_WORDS = 16, LAMP_NS = 4*1000*1000 };
static struct Lamps { u32 head, pad; u64 w[LAMP_RING][LAMP_WORDS]; } *lamps;
static u64 lampdue;

/* The words of a sample, in order: the lamps' names in the model, and what
 * they show.  The first name or number of a word is its bit 2^0.  All 168
 * lamps of the console and of the in-out panel over it, each from the
 * flip-flop that the project's own panel1.c gives it. */
#define ONE(...) bits((int[]){ __VA_ARGS__ }, sizeof (int[]){ __VA_ARGS__ }/sizeof(int))
#define LAMPTABLE(X) \
	X("ac:17-0", p->ac) \
	X("io:17-0", p->io) \
	X("mb:17-0", p->mb) \
	X("pc:17-2", p->epc | p->pc) \
	X("ma:17-2", p->ema | p->ma) \
	X("ir:4-0", p->ir) \
	X("sense:6-1", p->ss) \
	X("flag:6-1", p->pf) \
	X("run+cycle+defer+hs_cycle+brk_ctr_1+brk_ctr_2+overflow+read_in+seq_break+extend+io_halt+io_comds+io_sync", \
	  ONE(p->run, p->cyc, p->df1, p->hsc, p->bc & 1, p->bc & 2, p->ov1, p->rim, p->sbm, p->exd, p->ioh, p->ioc, p->ios)) \
	X("power+single_step+single_inst", ONE(p->power_sw, p->single_cyc_sw, p->single_inst_sw)) \
	X("ptr_buffer:17-0", p->rb) \
	X("ptr_binary+ptr_nac+ptr_rc_1+ptr_rc_2+ptr_clutch", ONE(p->rby, p->rcp, p->rc & 1, p->rc & 2, p->rcl)) \
	X("mem_read+mem_strobe+mem_inhibit+mem_write", ONE(p->r, p->rs, p->i, p->w)) \
	X("tyi_buffer:17-12+tyi_status+tyo_black+tyo+tyo_nac", \
	  p->tb & 077 | ONE(p->tbs, !p->tbb, p->tyo, p->tcp)<<6)	/* TBB set is red */ \
	X("ptp_buffer:8-1+ptp_on+ptp_nac", p->pb & 0377 | ONE(p->punon, p->pcp)<<8) \
	X("defer_2+ov_2", ONE(p->df2, p->ov2))
static u64 bits(const int *on, int n) { u64 v = 0; while(n--) v = v<<1 | !!on[n]; return v; }
#define NAMEOF(name, value) name,
#define VALUEOF(name, value) value,
static const char *const lampnames[] = { LAMPTABLE(NAMEOF) };
_Static_assert(nelem(lampnames) <= LAMP_WORDS, "a sample has 16 words");

static void initlamps(void)
{
	const char *name = getenv("PDP1_LAMPS");
	if(!name) return;
	int fd = open(name, O_RDWR|O_CREAT|O_TRUNC, 0644);
	if(fd >= 0 && ftruncate(fd, sizeof *lamps) == 0) {
		void *m = mmap(nil, sizeof *lamps, PROT_READ|PROT_WRITE, MAP_SHARED, fd, 0);
		if(m != MAP_FAILED) lamps = m;
	}
	if(!lamps) perror(name);
	if(fd >= 0) close(fd);
}

/* One sample in every 4 ms, at a random moment of them: a program's loop
 * must not keep step with it. */
static void samplelamps(PDP1 *p)
{
	static u32 rnd = 1;
	rnd = rnd*1664525 + 1013904223;
	lampdue = (p->simtime/LAMP_NS + 1)*LAMP_NS + (u64)(rnd>>16)*LAMP_NS/65536;
	u64 now[LAMP_WORDS] = { LAMPTABLE(VALUEOF) };
	if(!p->power_sw) memset(now, 0, sizeof now);
	memcpy(lamps->w[lamps->head % LAMP_RING], now, sizeof now);
	__atomic_store_n(&lamps->head, lamps->head + 1, __ATOMIC_RELEASE);
}

/* The machine shows its lamps at a random moment of every cycle; what one
 * sees is how long each was on.  Every 16th look is enough. */
void updatelights(PDP1 *p, Panel *unused)
{
	static u32 skip;
	(void)unused;
	if(lamps && p->simtime >= lampdue && !fast) samplelamps(p);
	if(!(consoleopen || prog == TYPEWRITER) || fast || p->run && skip++ & 15) return;
	u32 *s = lampsum;
#define LAMPS(v, n) for(int i = n-1; i >= 0; i--) *s++ += (v)>>i & 1
	LAMPS(p->epc | p->pc, 16);
	LAMPS(p->ema | p->ma, 16);
	LAMPS(p->mb, 18);
	LAMPS(p->ac, 18);
	LAMPS(p->io, 18);
	*s++ += !!p->run; *s++ += !!p->cyc; *s++ += !!p->df1; *s++ += !!p->hsc;
	*s++ += p->bc & 1; *s++ += p->bc>>1 & 1; *s++ += !!p->ov1; *s++ += !!p->rim;
	*s++ += !!p->sbm; *s++ += !!p->exd; *s++ += !!p->ioh; *s++ += !!p->ioc; *s++ += !!p->ios;
	*s++ += p->power_sw; *s++ += p->single_cyc_sw; *s++ += p->single_inst_sw;
	LAMPS(p->ss, 6);
	LAMPS(p->pf, 6);
	LAMPS(p->ir, 5);
	lampn++;
}

static void drawconsole(int y)
{
	static u8 level[nelem(lights)];
	static u32 sheet[PANELW*PANELH];	/* the panel without what moves */
	if(!sheet[0])
		for(int i = 0; i < PANELW*PANELH; i++) {
			u8 *p = paneltex.px + 4*i;
			blend(&sheet[i], p[0], p[1], p[2], p[3]*215/255);	/* paint, no lamp */
		}
	for(int i = 0; i < PANELH; i++)
		memcpy(&screen[(y+i)*WIN + PANELX], &sheet[i*PANELW], PANELW*4);
	for(int i = 0; i < (int)nelem(lights); i++) {
		Element *e = &lights[i];
		int v = lampn ? 255*sqrt((double)lampsum[i]/lampn) : 0;
		level[i] = (level[i] + v)/2;	/* a filament is slower than a picture */
		drawimage(&lamptex[0], PANELX+e->r.x, y+e->r.y, 255);
		drawimage(&lamptex[1], PANELX+e->r.x, y+e->r.y, level[i]);
	}
	memset(lampsum, 0, sizeof lampsum);
	lampn = 0;
	for(int i = 0; i < (int)nelem(switches); i++)
		drawimage(&switches[i].tex[switches[i].state], PANELX+switches[i].r.x, y+switches[i].r.y, 255);
	for(int i = 0; i < (int)nelem(keys); i++)
		drawimage(&keys[i].tex[keys[i].state], PANELX+keys[i].r.x, y+keys[i].r.y, 255);
}

static bool over(Element *e, int x, int y)
{
	return x >= e->r.x-2 && x < e->r.x+e->r.w+2 && y >= e->r.y-2 && y < e->r.y+e->r.h+2;
}

static void consolemouse(int x, int y, int down)
{
	for(int i = 0; i < (int)nelem(keys); i++)	/* the keys spring back; DEPOSIT is lifted */
		keys[i].state = down && over(&keys[i], x, y) ? i == 4 ? 2 : 1 : 0;
	if(down)
		for(int i = 0; i < (int)nelem(switches); i++)
			if(over(&switches[i], x, y)) { switches[i].state ^= 1; break; }
}

/* ------------------------------------------------------------- the typewriter */
#define XXX 0
/* FIO-DEC to Unicode, lower and upper case (typtelnet.c) */
static const u16 fio2uni[128] = {
	' ','1','2','3','4','5','6','7','8','9',0,0,0,0,0,0,
	'0','/','s','t','u','v','w','x','y','z',0,',',0,0,'\t',0,
	0xb7,'j','k','l','m','n','o','p','q','r',0,0,'-',')',0x203e,'(',
	0,'a','b','c','d','e','f','g','h','i',0,'.',0,'\b',0,'\n',
	' ','"','\'','~',0x2283,0x2228,0x2227,'<','>',0x2191,0,0,0,0,0,0,
	0x2192,'?','S','T','U','V','W','X','Y','Z',0,'=',0,0,'\t',0,
	'_','J','K','L','M','N','O','P','Q','R',0,0,'+',']','|','[',
	0,'A','B','C','D','E','F','G','H','I',0,0xd7,0,'\b',0,'\n',
};
enum { LINES = 64, COLS = 66, STRIKES = 160 };
static struct { u8 n; struct { u8 col, red; u16 ch; } s[STRIKES]; } paper[LINES];
static int curline, carriage, upper, red;
static int typfd = -1, typpending;
static double struck;

static void strike(int c)
{
	int u;
	red = c>>6 & 1;
	c &= 077;
	if(c == 072) { upper = 0; return; }
	if(c == 074) { upper = 1; return; }
	u = fio2uni[upper<<6 | c];
	struck = now();
	switch(u) {
	case 0: return;
	case '\n': curline = (curline+1)%LINES; paper[curline].n = 0; carriage = 0; return;
	case '\b': if(carriage) carriage--; return;
	case '\t': carriage = (carriage+8) & ~7; break;
	default:
		if(paper[curline].n < STRIKES) {
			int i = paper[curline].n++;
			paper[curline].s[i].col = carriage;
			paper[curline].s[i].red = red;
			paper[curline].s[i].ch = u;
		}
		/* these four do not move the carriage */
		if(u != 0xb7 && u != 0x203e && u != '|' && u != '_') carriage++;
	}
	if(carriage >= COLS) carriage = COLS-1;
}

void waitfd(FD *fd) { if(typpending) typpending--; fd->ready = typpending > 0; }
void closefd(FD *fd) { fd->ready = 0; }

/* A key struck by the visitor: it prints, and the machine gets its code. */
static void typekey(int code)
{
	char c = code;
	if(write(typfd, &c, 1) != 1) return;
	typpending++;
	pdp->typ_fd.ready = 1;
	strike(red<<6 | code);
}

static void typeuni(int u)
{
	for(int i = 0; i < 128; i++) {
		if(fio2uni[i] != u || !u) continue;
		int plain = fio2uni[i&077] == fio2uni[(i&077)|0100];
		if(!plain && upper != i>>6) typekey(i>>6 ? 074 : 072);
		typekey(i & 077);
		return;
	}
}

static void typeoutput(void)
{
	char c;
	while(read(typfd, &c, 1) == 1)
		if((c & 077) == 060) red = c>>6 & 1;	/* only the ribbon moved */
		else strike(c & 0177);
}

static void drawpaper(void)
{
	int step = 23, rows = (PAPERH-30)/step;
	fill(PAPERX, PAPERY, PAPERW, PAPERH, 0xd6cfba, 255);
	for(int r = 0; r < rows && r < LINES; r++) {
		int l = (curline+LINES-r)%LINES, y = PAPERY + PAPERH - 22 - r*step;
		glyph(0, 'x');
		for(int i = 0; i < paper[l].n; i++)
			putch(0, paper[l].s[i].ch, PAPERX+26+paper[l].s[i].col*fonts[0].adv, y,
				paper[l].s[i].red ? 0xa01818 : 0x201c18, 235);
	}
	int x = PAPERX + 26 + carriage*fonts[0].adv, y = PAPERY + PAPERH - 17;
	fill(x, y, fonts[0].adv, 3, red ? 0xa01818 : 0x605848, 255);	/* the type guide */
}

/* ----------------------------------------------------------------- the machine */
static u8 key[256];		/* held keys, by the ships' tables below */
enum { CCW = 010, CW = 004, THRUST = 002, FIRE = 001 };
static int ship[2][8];		/* counts of held keys for each control */

static void mounttape(void)
{
	char path[512];
	snprintf(path, sizeof path, "%s/tapes/%s", assets, programs[prog].tape);
	if(pdp->r_fd >= 0) close(pdp->r_fd);
	pdp->r_fd = open(path, O_RDONLY);
	if(pdp->r_fd < 0) panic("no tape %s", path);
}

static int control(int s)
{
	int c = 0;
	if(ship[s][0]) c |= CCW;
	if(ship[s][1]) c |= CW;
	if(ship[s][2]) c |= THRUST;
	if(ship[s][3]) c |= FIRE;
	if(ship[s][4]) c |= CCW|CW;	/* hyperspace: both ways at once */
	return c;
}

static void switchesin(void)
{
	int ta = getsw(tasw, 16);
	pdp->extend_sw = extsw->state;
	pdp->eta = ta & EXTMASK;
	pdp->ta = ta & ADDRMASK;
	pdp->tw = getsw(twsw, 18);
	pdp->ss = getsw(sssw, 6);
	pdp->power_sw = miscsw[0].state;
	pdp->single_cyc_sw = miscsw[1].state;
	pdp->single_inst_sw = miscsw[2].state;
	pdp->start_sw = !!keys[0].state;
	pdp->stop_sw = !!keys[1].state;
	pdp->continue_sw = !!keys[2].state;
	pdp->examine_sw = !!keys[3].state;
	pdp->deposit_sw = !!keys[4].state;
	pdp->readin_sw = !!keys[5].state || readinkey;
	pdp->tape_feed = !!keys[7].state;
	pdp->spcwar1 = control(0);
	pdp->spcwar2 = control(1);
}

/* The machine for ns of its own time: the loop of the project's main.c
 * without its panel, its network and its clock. */
static void run(u64 ns)
{
	static bool was[6];
	u64 end = pdp->simtime + ns;
	switchesin();
	while(pdp->simtime < end) {
		if(pdp->power_sw) {
			bool is[6] = { pdp->start_sw, pdp->continue_sw, pdp->examine_sw, pdp->deposit_sw,
				pdp->stop_sw, pdp->readin_sw };
			if(is[0] && !was[0] || is[1] && !was[1] || is[2] && !was[2] || is[3] && !was[3]) {
				spec(pdp);
				cycle(pdp);
			}
			if(is[4] && !was[4]) pdp->run_enable = 0;
			if(is[5] && !was[5]) { mounttape(); start_readin(pdp); }
			memcpy(was, is, sizeof was);

			if(pdp->rim_cycle) readin1(pdp);
			if(pdp->rim_return && --pdp->rim_return == 0 && pdp->rim) {
				if(pdp->ir == 0 && !pdp->stop_sw)
					readin2(pdp);
				else if(pdp->ir == 015) {
					cycle(pdp);
					pdp->rim_cycle = 1;
				}
			}
			if(pdp->run) cycle(pdp);
			else updatelights(pdp, nil);
			handleio(pdp);
		} else {
			pwrclr(pdp);
			for(; lamps && !fast && pdp->simtime < end; pdp->simtime += LAMP_NS)
				samplelamps(pdp);	/* all dark */
			pdp->simtime = end;
			memset(was, 0, sizeof was);
			return;
		}
		pdp->simtime += 5000;
		agedisplay(pdp, 0);
	}
}

static void typeahead(const char *s)
{
	for(; *s; s++) {
		typeuni((u8)*s);
		run(40*1000*1000);	/* the reader of its keys takes one in 25 ms */
		typeoutput();
	}
}

static NetSvc thetube;
static bool reloaded;

static void loadprogram(int n)
{
	double t0 = now();
	prog = n;
	consoleopen = menuopen = false;
	memset(ship, 0, sizeof ship);
	setsw(switches, nelem(switches), 0);
	for(int i = 0; i < (int)nelem(keys); i++) keys[i].state = 0;
	miscsw[0].state = 1;
	setsw(tasw, 16, programs[n].start);
	setsw(twsw, 18, programs[n].tw);

	char c;
	while(typfd >= 0 && read(typfd, &c, 1) == 1) ;
	while(typfd >= 0 && read(pdp->typ_fd.fd, &c, 1) == 1) ;
	typpending = 0;
	pdp->typ_fd.ready = 0;
	memset(paper, 0, sizeof paper);
	curline = carriage = upper = red = 0;

	memset(pdp->core, 0, sizeof pdp->core);
	testmode = 1;		/* comes up with every flip-flop cleared */
	pwrclr(pdp);
	pdp->muldiv_sw = 1;
	pdp->lps = 0;

	/* The tape goes through the reader as always, only at full speed:
	 * done when it is at its end, or the program has let it stand. */
	fast = true;
	run(1000*1000);
	readinkey = true;
	run(1000*1000);
	readinkey = false;
	for(int i = 0, still = 0; i < 1200 && still < 4; i++) {
		off_t at = pdp->r_fd < 0 ? -1 : lseek(pdp->r_fd, 0, SEEK_CUR);
		run(50*1000*1000);
		still = pdp->run && (pdp->r_fd < 0 || lseek(pdp->r_fd, 0, SEEK_CUR) == at) ? still+1 : 0;
	}
	typeoutput();
	if(n == TYPEWRITER) {
		/* a text to start from, typed by the visitor before; then the
		 * machine is told to write it, which one sees */
		typeahead("a\n"
			"dear visitor,\n"
			"these lines are in the core memory of a PDP-1.\n"
			"the computer writes them on its own typewriter,\n"
			"ten characters a second.  now it is your turn.\n"
			"\b");
		curline = carriage = 0;
		memset(paper, 0, sizeof paper);
		typeahead("w\n");
	}
	flushdpy(&pdp->dpy[0]);
	fast = false;
	cleartube();
	lastinput = -1000;
	reloaded = true;
	fprintf(stderr, "pdp1view: %s in %.0f ms, pc %04o\n", programs[n].name, (now()-t0)*1000, pdp->pc);
}

/* ------------------------------------------------------------------- the window */
static Display *dpy;
static Window win;
static GC gc;
static XImage *image;
static XShmSegmentInfo shm;
static bool useshm = true;

static int shmfailed(Display *d, XErrorEvent *e) { (void)d; (void)e; useshm = false; return 0; }

static void openwindow(void)
{
	dpy = XOpenDisplay(nil);
	if(!dpy) panic("no X display");
	int s = DefaultScreen(dpy);
	win = XCreateSimpleWindow(dpy, RootWindow(dpy, s), 0, 0, WIN, WIN, 0, 0, 0);
	XStoreName(dpy, win, "DEC PDP-1");
	XSelectInput(dpy, win, KeyPressMask|KeyReleaseMask|ButtonPressMask|ButtonReleaseMask|PointerMotionMask|
		ExposureMask|StructureNotifyMask);
	XkbSetDetectableAutoRepeat(dpy, True, nil);
	gc = XCreateGC(dpy, win, 0, nil);
	Visual *v = DefaultVisual(dpy, s);
	int depth = DefaultDepth(dpy, s);
	if(depth != 24) panic("the display must be 24 bits deep");
	useshm = XShmQueryExtension(dpy) && !getenv("PDP1_NOSHM");
	if(useshm) {
		image = XShmCreateImage(dpy, v, depth, ZPixmap, nil, &shm, WIN, WIN);
		shm.shmid = shmget(IPC_PRIVATE, image->bytes_per_line*WIN, IPC_CREAT|0600);
		if(shm.shmid < 0) useshm = false;
		else {
			shm.shmaddr = image->data = shmat(shm.shmid, nil, 0);
			XSync(dpy, False);
			XErrorHandler old = XSetErrorHandler(shmfailed);
			XShmAttach(dpy, &shm);
			XSync(dpy, False);
			XSetErrorHandler(old);
			shmctl(shm.shmid, IPC_RMID, nil);
		}
	}
	if(!useshm)
		image = XCreateImage(dpy, v, depth, ZPixmap, 0, calloc(WIN*WIN, 4), WIN, WIN, 32, 0);
	screen = (u32*)image->data;
	XMapWindow(dpy, win);
	XEvent e;
	do XNextEvent(dpy, &e); while(e.type != MapNotify);
	/* no window manager in the station: take the keys */
	XSetInputFocus(dpy, win, RevertToPointerRoot, CurrentTime);
}

static void put(int x, int y, int w, int h)
{
	if(useshm) XShmPutImage(dpy, win, gc, image, x, y, x, y, w, h, False);
	else XPutImage(dpy, win, gc, image, x, y, x, y, w, h);
}

/* The line at the bottom: a click or a key takes the visitor to a program. */
static struct { int x0, x1, act; } strip[NPROG+2];
static bool stripdirty = true;

static void drawstrip(bool bright)
{
	static const char *label[NPROG+2] = { "1 Spacewar!", "2 Minskytron", "3 Snowflake", "4 Typewriter", "C Console", "Esc Menu" };
	int gap = 26, w = -gap;
	fill(0, STRIP, WIN, WIN-STRIP, 0, 255);
	for(int i = 0; i < NPROG+2; i++) w += textw(1, label[i]) + gap;
	for(int i = 0, x = (WIN-w)/2; i < NPROG+2; i++) {
		bool on = i == prog || i == NPROG && (consoleopen || prog == TYPEWRITER);
		strip[i].x0 = x - gap/2, strip[i].act = i;
		x = text(1, label[i], x, STRIP+20, on ? 0x9fc46a : 0x7d8a78, bright ? 255 : on ? 170 : 110);
		strip[i].x1 = x + gap/2;
		x += gap;
	}
}

enum { MENUX = 170, MENUY = 270, MENUW = WIN-2*MENUX, ROW = 92 };
static void drawmenu(void)
{
	fill(MENUX, MENUY, MENUW, 100+NPROG*ROW+44, 0x10140f, 250);
	center(0, "DEC PDP-1   the paper tapes", MENUY+48, 0xc8dca8, 255);
	for(int i = 0; i < NPROG; i++) {
		int y = MENUY + 80 + i*ROW;
		char s[80];
		if(i == menusel) fill(MENUX+16, y, MENUW-32, ROW-10, 0x3c5a2c, 200);
		snprintf(s, sizeof s, "%d  %s", i+1, programs[i].name);
		text(0, s, MENUX+36, y+34, i == menusel ? 0xf0ffd8 : 0xb8c8a0, 255);
		text(2, programs[i].about, MENUX+80, y+62, 0x93a184, 255);
	}
	center(2, "1 to 4, or the arrows and Enter, or a click.  Esc goes back.", MENUY+100+NPROG*ROW+18, 0x93a184, 255);
}

static void copytube(int x, int y, int w, int h)
{
	for(int j = y; j < y+h; j++) memcpy(screen+j*WIN+x, tube+j*WIN+x, w*4);
}

static void compose(bool all)
{
	static u8 changed[NT*NT];
	static bool hadcard, wasbright;
	double idle = now() - lastinput;
	bool bright = idle < 8 || menuopen;
	bool card = !menuopen && idle > 20 && !consoleopen && prog != TYPEWRITER;

	agetube(changed);
	if(bright != wasbright) stripdirty = true;
	wasbright = bright;
	if(menuopen || consoleopen || prog == TYPEWRITER) {
		static int skip;
		if(!all && fps > 30 && skip++ & 1) return;
		memset(screen, 0, WIN*STRIP*4);
		if(prog == TYPEWRITER) {
			drawconsole(18);
			drawpaper();
		} else if(consoleopen) {
			/* the brightest of four points: a mean would lose the stars */
			for(int y = 0; y < SMALL; y++)
				for(int x = 0; x < SMALL; x++) {
					u32 *a = tube + 2*y*WIN + 2*x, m = a[0], c;
					c = a[1]; if((c & 0xff00) > (m & 0xff00)) m = c;
					c = a[WIN]; if((c & 0xff00) > (m & 0xff00)) m = c;
					c = a[WIN+1]; if((c & 0xff00) > (m & 0xff00)) m = c;
					screen[(y+SMALLY)*WIN + (WIN-SMALL)/2 + x] = m;
				}
			drawconsole(PANELY);
		} else
			copytube(0, 0, WIN, STRIP);
		if(menuopen) drawmenu();
		if(prog == TYPEWRITER && !menuopen) {
			static const char *help[] = {
				"w Enter    the computer writes its whole text      2l Enter   only line 2",
				"a Enter    add lines, as many as you like; Enter, then Backspace ends it",
				"2d Enter   delete line 2       2c Enter   change it       k Enter   all gone",
			};
			for(int i = 0; i < 3; i++) text(2, help[i], PAPERX+26, 492+i*24, 0xa8b890, 255);
		}
		drawstrip(bright);
		put(0, 0, WIN, WIN);
		stripdirty = false;
		hadcard = false;
		return;
	}
	if(all || hadcard != card) {
		copytube(0, 0, WIN, STRIP);
		put(0, 0, WIN, STRIP);
	}
	hadcard = card;
	for(int r = 0; r < NT; r++)
		for(int c = 0; c < NT; c++) {
			if(!changed[r*NT+c]) continue;
			int from = c;
			while(c < NT && changed[r*NT+c]) c++;
			int y = r*TILE, h = y+TILE > STRIP ? STRIP-y : TILE;
			copytube(from*TILE, y, (c-from)*TILE, h);
			if(card && y+TILE > STRIP-64) continue;	/* goes out with the card */
			put(from*TILE, y, (c-from)*TILE, h);
		}
	if(card) {
		copytube(0, STRIP-64, WIN, 64);
		fill(0, STRIP-60, WIN, 60, 0, 150);
		center(2, programs[prog].card[0], STRIP-36, 0xb4c890, 235);
		center(2, programs[prog].card[1], STRIP-12, 0xb4c890, 235);
		put(0, STRIP-96, WIN, 96);
	}
	if(all || stripdirty) {
		drawstrip(bright);
		put(0, STRIP, WIN, WIN-STRIP);
		stripdirty = false;
	}
}

/* ---------------------------------------------------------------------- input */
static bool redraw = true;
static void openconsole(bool on) { if(prog != TYPEWRITER) consoleopen = on; redraw = true; }
static void act(int i)
{
	if(i < NPROG) loadprogram(i);
	else if(i == NPROG) { menuopen = false; openconsole(!consoleopen); }
	else { menuopen = !menuopen; menusel = prog; }
	redraw = true;
}

static const struct { KeySym k; u8 ship, what; } controls[] = {
	{ XK_a, 0, 0 }, { XK_d, 0, 1 }, { XK_w, 0, 2 }, { XK_s, 0, 3 }, { XK_q, 0, 4 },
	{ XK_j, 1, 0 }, { XK_l, 1, 1 }, { XK_i, 1, 2 }, { XK_k, 1, 3 }, { XK_u, 1, 4 },
	{ XK_Left, 1, 0 }, { XK_Right, 1, 1 }, { XK_Up, 1, 2 }, { XK_Down, 1, 3 }, { XK_slash, 1, 4 }, { XK_minus, 1, 4 },
};

static void onkey(XKeyEvent *e, bool down)
{
	KeySym k = XkbKeycodeToKeysym(dpy, e->keycode, 0, 0), full;
	char s[8] = "";
	bool repeat = down && key[e->keycode & 255];
	XLookupString(e, s, sizeof s, &full, nil);
	key[e->keycode & 255] = down;
	if(down) lastinput = now();
	if(!repeat)
		for(int i = 0; i < (int)nelem(controls); i++)
			if(controls[i].k == k) {
				int *n = &ship[controls[i].ship][controls[i].what];
				*n = down && !menuopen ? 1<<i | *n : *n & ~(1<<i);
			}
	if(!down || repeat && prog != TYPEWRITER && !menuopen) return;
	if(k >= XK_F1 && k < XK_F1+NPROG) { act(k-XK_F1); return; }
	if(k == XK_Escape) { act(NPROG+1); return; }
	if(menuopen) {
		if(k >= XK_1 && k < XK_1+NPROG) act(k-XK_1);
		else if(k >= XK_KP_1 && k < XK_KP_1+NPROG) act(k-XK_KP_1);
		else if(k == XK_Up) menusel = (menusel+NPROG-1)%NPROG;
		else if(k == XK_Down) menusel = (menusel+1)%NPROG;
		else if(k == XK_Return || k == XK_KP_Enter) act(menusel);
		return;
	}
	if(prog == TYPEWRITER) {
		int u = (u8)s[0] >= ' ' && (u8)s[0] < 127 ? (u8)s[0] : full;
		switch(full) {
		case XK_Return: case XK_KP_Enter: u = '\n'; break;
		case XK_BackSpace: u = '\b'; break;
		case XK_Tab: u = '\t'; break;
		/* signs of this typewriter that a keyboard of today has not */
		case XK_asterisk: u = 0xd7; break;
		case XK_backslash: u = 0x2192; break;
		case XK_asciicircum: case XK_dead_circumflex: u = 0x2191; break;
		case XK_at: u = 0xb7; break;
		case XK_numbersign: u = 0x2283; break;
		case XK_exclam: u = 0x2228; break;
		case XK_ampersand: u = 0x2227; break;
		case XK_semicolon: u = ','; break;
		case XK_colon: u = '.'; break;
		}
		if(typpending < 64 && u < 0x2300) typeuni(u);
		return;
	}
	if(k >= XK_1 && k < XK_1+NPROG) act(k-XK_1);
	else if(k == XK_c) openconsole(!consoleopen);
	else if(k == XK_space && prog == MINSKYTRON) {
		static const int nice[] = { 0677721, 0776655, 0776633, 0676767, 0667733, 0777777, 0466722, 0772277, 0557722, 0457654 };
		static int i;
		i = (i+1) % nelem(nice);
		setsw(twsw, 18, nice[i]);
		keys[0].state = 1;	/* START again: the program looks at the switches only then */
	} else if(k == XK_space && prog == SNOWFLAKE)
		sssw[1].state ^= 1;
}

static void onbutton(int x, int y, bool down)
{
	lastinput = now();
	if(down && y >= STRIP) {
		for(int i = 0; i < NPROG+2; i++)
			if(x >= strip[i].x0 && x < strip[i].x1) { act(strip[i].act); return; }
	}
	if(menuopen) {
		int row = (y - MENUY - 80)/ROW;
		if(!down) return;
		if(x > MENUX && x < WIN-MENUX && y > MENUY+80 && row < NPROG) act(row);
		else act(NPROG+1);
		return;
	}
	if(consoleopen || prog == TYPEWRITER) {
		consolemouse(x-PANELX, y-(prog == TYPEWRITER ? 18 : PANELY), down);
	} else {
		/* the light pen */
		pdp->penx = x-MARGIN, pdp->peny = 1023-(y-MARGIN);
		pdp->pendown = down;
	}
}

static void events(void)
{
	XEvent e;
	while(XPending(dpy)) {
		XNextEvent(dpy, &e);
		switch(e.type) {
		case KeyPress: onkey(&e.xkey, true); break;
		case KeyRelease: onkey(&e.xkey, false); break;
		case ButtonPress: if(e.xbutton.button == 1) onbutton(e.xbutton.x, e.xbutton.y, true); break;
		case ButtonRelease: if(e.xbutton.button == 1) onbutton(e.xbutton.x, e.xbutton.y, false); break;
		case MotionNotify:
			if(e.xmotion.y >= STRIP-60) lastinput = fmax(lastinput, now()-19);
			if(pdp->pendown) pdp->penx = e.xmotion.x-MARGIN, pdp->peny = 1023-(e.xmotion.y-MARGIN);
			break;
		case Expose: redraw = true; break;
		}
	}
}

int main(int argc, char **argv)
{
	if(argc > 1 && !strcmp(argv[1], "-lamps")) {
		for(int i = 0; i < (int)nelem(lampnames); i++)
			printf("%s%s", i ? "," : "SH_REGISTER_LAMPS=", lampnames[i]);
		printf("\n");
		return 0;
	}
	int fd[2];
	if(getenv("PDP1_ASSETS")) assets = getenv("PDP1_ASSETS");
	if(getenv("PDP1_FPS")) fps = atoi(getenv("PDP1_FPS"));
	if(fps < 10 || fps > 60) fps = 30;
	bool stats = getenv("PDP1_STATS") != nil;
	signal(SIGPIPE, SIG_IGN);
	setvbuf(stdout, nil, _IOLBF, 0);

	char path[512];
	FT_Library ft;
	snprintf(path, sizeof path, "%s/font.ttf", assets);
	if(FT_Init_FreeType(&ft) || FT_New_Face(ft, path, 0, &face)) panic("no font %s", path);
	fonts[0].size = 22, fonts[1].size = 17, fonts[2].size = 18;

	initlamps();
	inittube();
	initconsole();
	socketpair(AF_UNIX, SOCK_STREAM|SOCK_NONBLOCK, 0, fd);
	pdp->r_fd = pdp->p_fd = -1;
	pdp->penr = 5;
	pdp->typ_fd.fd = fd[0];
	typfd = fd[1];
	pdp->dpy[0].svc = &thetube;
	pdp->dpy[0].agetime = 50*1000;
	openwindow();
	loadprogram(SPACEWAR);

	u64 slice = 1000000000ull/fps;
	double period = 1.0/fps, next = now(), t0 = next, busy = 0;
	u64 sim0 = pdp->simtime;
	unsigned long frames = 0, p0 = 0, late = 0;
	struct rusage u0;
	getrusage(RUSAGE_SELF, &u0);
	for(;;) {
		double a = now();
		events();
		frameend = pdp->simtime/1000 + slice/1000;
		dpytime = pdp->dpy[0].last/1000;
		run(slice);
		flushdpy(&pdp->dpy[0]);
		if(prog == MINSKYTRON && keys[0].state == 1 && !consoleopen) keys[0].state = 0;
		typeoutput();
		compose(redraw);
		redraw = false;
		XFlush(dpy);
		double b = now();
		busy += b-a;
		frames++;
		next += period;
		if(b > next + 0.2) { next = b; late++; }	/* was stopped, or too slow: time does not catch up */
		if(b < next) {
			struct timespec ts = { 0, (next-b)*1e9 };
			nanosleep(&ts, nil);
		}
		if(reloaded) {		/* reading a tape is not part of the speed */
			reloaded = false;
			next = t0 = now(), sim0 = pdp->simtime, frames = 0, p0 = npoints, busy = 0;
			getrusage(RUSAGE_SELF, &u0);
		}
		if(stats && now()-t0 >= 5) {
			struct rusage u;
			double t = now()-t0;
			getrusage(RUSAGE_SELF, &u);
#define SEC(r) (r.ru_utime.tv_sec+r.ru_stime.tv_sec + (r.ru_utime.tv_usec+r.ru_stime.tv_usec)*1e-6)
			fprintf(stderr, "stats: %-20s speed %.3f  fps %.1f  cpu %.1f%%  points/s %.0f  frame %.2f ms  late %lu  rss %ld kB\n",
				programs[prog].name, (pdp->simtime-sim0)*1e-9/t, frames/t, 100*(SEC(u)-SEC(u0))/t,
				(npoints-p0)/t, 1000*busy/frames, late, u.ru_maxrss);
			t0 = now(), sim0 = pdp->simtime, frames = 0, p0 = npoints, busy = 0, u0 = u;
		}
	}
}
