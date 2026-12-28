/* The museum's PDP-1: one X11 window with the Type 30 display and, beside it,
 * the paper of the console typewriter, around the processor of the PiDP-1
 * project (Angelo Papenhoff's blincolnlights/pdp1/pdp1.c, MIT) with a plain
 * Type 30 (pdp1-type30.patch).
 *
 * It replaces that project's panel driver, network services, OpenGL display
 * and telnet typewriter: no GPIO, no GPU, no sockets, one thread.  The machine
 * runs in slices of one picture, so that the picture and the machine keep
 * step, also after the process was stopped for a while.
 *
 * The operator's console is not drawn: it stands in the museum's 3D hall, whose
 * model shows its lamps (PDP1_LAMPS) and sends its switches (onswitch).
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
	PAPER = 832,	/* the sheet at its right, 216 mm of letter paper */
	WIDE = WIN + PAPER,
};

static PDP1 machine, *pdp = &machine;
static const char *assets = "/opt/pdp1";
static int fps = 30;
static u32 *screen;	/* WIDE x WIN, 0x00rrggbb */
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec*1e-9; }

/* --------------------------------------------------------------- programs */
enum { SPACEWAR, MINSKYTRON, SNOWFLAKE, TYPEWRITER, NPROG };
static const struct Program {
	const char *name, *tape;
	int start;		/* address the tape starts at, set on the ADDRESS switches */
	int tw;
} programs[NPROG] = {
	{ "Spacewar!", "spacewar48.rim", 4, 0 },	/* MIT, 1962 */
	{ "Minskytron", "minskytron.rim", 0500, 0677721 },	/* Marvin Minsky */
	{ "Snowflake", "snowflake_sa-100.bin", 0100, 0 },
	{ "Expensive Typewriter", "et.rim", 0, 0 },	/* Steve Piner, 1961 */
};
static int prog;
static bool consoleopen;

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

/* ------------------------------------------------------------------ letters */
static inline void blend(u32 *d, int r, int g, int b, int a)
{
	int R = *d>>16 & 255, G = *d>>8 & 255, B = *d & 255;
	R += (r-R)*a/255, G += (g-G)*a/255, B += (b-B)*a/255;
	*d = R<<16 | G<<8 | B;
}

static void fill(int x, int y, int w, int h, u32 c)
{
	for(int j = y; j < y+h; j++)
		for(int i = x; i < x+w; i++)
			screen[j*WIDE+i] = c;
}

typedef struct { int w, h, left, top; u8 *px; } Glyph;
static FT_Face face;
static struct { int size; int adv; Glyph g[0x2300]; } fonts[1];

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
			if(px >= 0 && px < WIDE && py >= 0 && py < WIN)
				blend(&screen[py*WIDE+px], col>>16, col>>8 & 255, col & 255, g->px[j*g->w+i]*a/255);
		}
}

/* ------------------------------------------------------ the operator's console */
/* The switches, in the order in which they are numbered for onswitch. */
enum { EXTEND = 0, ADDRESS = 1, WORD = 17, POWER = 35, STEP = 36, INST = 37, SENSE = 38, NSWITCH = 44 };
static u8 sw[NSWITCH];
/* The levers of the ledge, after them.  They spring back: each counts the
 * pictures for which it is still held. */
enum { START, STOP, CONTINUE, EXAMINE, DEPOSIT, READIN, NLEVER };
static u8 held[NLEVER];
static bool readinkey;

static void setsw(int at, int n, int v) { for(int i = 0; i < n; i++) sw[at+i] = v>>(n-1-i) & 1; }
static int getsw(int at, int n) { int v = 0; for(int i = 0; i < n; i++) v = v<<1 | sw[at+i]; return v; }

/* The lamps for a front end outside: PDP1_LAMPS names a file, a ring of
 * samples of what the lamps show, 250 a second of the machine's time.  The
 * reader averages the samples of one picture, as a lamp's filament did.  The
 * same layout as the BESM-6's. */
enum { LAMP_RING = 64, LAMP_WORDS = 16, LAMP_NS = 4*1000*1000 };
static struct Lamps { u32 head, pad; u64 w[LAMP_RING][LAMP_WORDS]; } *lamps;
static u64 lampdue;
static u32 strikes;

/* The words of a sample, in order: the lamps' names in the model, and what
 * they show.  The first name or number of a word is its bit 2^0.  All 168
 * lamps of the console and of the in-out panel over it, each from the
 * flip-flop that the project's own panel1.c gives it.  Then what are no lamps:
 * `typewriter' and `console' say where the visitor looks, `lever_...' how the
 * switches stand, and `strikes' counts what the typewriter prints, for its sound. */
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
	X("defer_2+ov_2+typewriter+console+lever_extend+lever_single_step+lever_single_inst+lever_sense:6-1+lever_tw:17-0+lever_ad:17-2+strikes:0-3", \
	  ONE(p->df2, p->ov2, prog == TYPEWRITER, consoleopen, sw[EXTEND], sw[STEP], sw[INST]) \
	  | (u64)getsw(SENSE, 6)<<7 | (u64)getsw(WORD, 18)<<13 | (u64)getsw(ADDRESS, 16)<<31 \
	  | (u64)(strikes & 017)<<47)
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

void updatelights(PDP1 *p, Panel *unused)
{
	(void)unused;
	if(lamps && p->simtime >= lampdue && !fast) samplelamps(p);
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
	if(u) strikes++;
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

/* What the visitor strikes while the machine writes waits until it is done, or
 * the letters of both would stand among each other.  A Return may make it
 * write, so what comes after one waits a moment too. */
static struct { u16 u[64]; int n; double quiet; } waiting;

static void typewaiting(void)
{
	int i = 0;
	while(i < waiting.n && now() > waiting.quiet) {
		typeuni(waiting.u[i]);
		if(waiting.u[i++] == '\n') waiting.quiet = now() + 0.3;
	}
	waiting.n -= i;
	memmove(waiting.u, waiting.u+i, waiting.n*sizeof waiting.u[0]);
}

static void typeoutput(void)
{
	char c;
	while(read(typfd, &c, 1) == 1)
		if(waiting.quiet = now() + 0.3, (c & 077) == 060) red = c>>6 & 1;	/* only the ribbon moved */
		else strike(c & 0177);
}

/* What of the typewriter one would see change. */
static u32 papernow(void)
{
	return paper[curline].n<<20 ^ curline<<12 ^ carriage<<1 ^ red ^ prog<<28;
}

static void drawpaper(void)
{
	enum { STEP_Y = 24, LEFT = WIN + 20 };
	fill(WIN, 0, PAPER, WIN, 0xd6cfba);
	glyph(0, 'x');
	for(int r = 0; r < WIN/STEP_Y-1 && r < LINES; r++) {
		int l = (curline+LINES-r)%LINES, y = WIN - 20 - r*STEP_Y;
		for(int i = 0; i < paper[l].n; i++)
			putch(0, paper[l].s[i].ch, LEFT+paper[l].s[i].col*fonts[0].adv, y,
				paper[l].s[i].red ? 0xa01818 : 0x201c18, 235);
	}
	fill(LEFT + carriage*fonts[0].adv, WIN-15, fonts[0].adv, 3, red ? 0xa01818 : 0x605848);	/* the type guide */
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
	int ta = getsw(ADDRESS, 16);
	pdp->extend_sw = sw[EXTEND];
	pdp->eta = ta & EXTMASK;
	pdp->ta = ta & ADDRMASK;
	pdp->tw = getsw(WORD, 18);
	pdp->ss = getsw(SENSE, 6);
	pdp->power_sw = sw[POWER];
	pdp->single_cyc_sw = sw[STEP];
	pdp->single_inst_sw = sw[INST];
	pdp->start_sw = !!held[START];
	pdp->stop_sw = !!held[STOP];
	pdp->continue_sw = !!held[CONTINUE];
	pdp->examine_sw = !!held[EXAMINE];
	pdp->deposit_sw = !!held[DEPOSIT];
	pdp->readin_sw = !!held[READIN] || readinkey;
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
	consoleopen = false;
	memset(ship, 0, sizeof ship);
	memset(sw, 0, sizeof sw);
	memset(held, 0, sizeof held);
	sw[POWER] = 1;
	setsw(ADDRESS, 16, programs[n].start);
	setsw(WORD, 18, programs[n].tw);

	char c;
	while(typfd >= 0 && read(typfd, &c, 1) == 1) ;
	while(typfd >= 0 && read(pdp->typ_fd.fd, &c, 1) == 1) ;
	typpending = 0;
	waiting.n = 0;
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
	win = XCreateSimpleWindow(dpy, RootWindow(dpy, s), 0, 0, WIDE, WIN, 0, 0, 0);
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
		image = XShmCreateImage(dpy, v, depth, ZPixmap, nil, &shm, WIDE, WIN);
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
		image = XCreateImage(dpy, v, depth, ZPixmap, 0, calloc(WIDE*WIN, 4), WIDE, WIN, 32, 0);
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

static void copytube(int x, int y, int w, int h)
{
	for(int j = y; j < y+h; j++) memcpy(screen+j*WIDE+x, tube+j*WIN+x, w*4);
}

/* Nothing of the museum's own is written on the glass: which key does what
 * stands on the paper guide beside the machine. */
static void compose(bool all)
{
	static u8 changed[NT*NT];

	agetube(changed);
	static u32 typed;
	if(all || typed != papernow()) {
		typed = papernow();
		drawpaper();
		if(!all) put(WIN, 0, PAPER, WIN);
	}
	if(all) {
		copytube(0, 0, WIN, WIN);
		put(0, 0, WIDE, WIN);
		return;
	}
	for(int r = 0; r < NT; r++)
		for(int c = 0; c < NT; c++) {
			if(!changed[r*NT+c]) continue;
			int from = c;
			while(c < NT && changed[r*NT+c]) c++;
			copytube(from*TILE, r*TILE, (c-from)*TILE, TILE);
			put(from*TILE, r*TILE, (c-from)*TILE, TILE);
		}
}

/* ---------------------------------------------------------------------- input */
static bool redraw = true;
static void act(int i) { loadprogram(i); redraw = true; }

/* The switches of the model in the hall.  A click on one arrives as two of the
 * keys F5 to F12, the digits of its number to the base of 8. */
enum { HOLD = 5 };	/* pictures for which a lever is held */
static void onswitch(int digit)
{
	static int first = -1;
	static double when;
	if(first < 0 || now()-when > 1) { first = digit; when = now(); return; }
	int n = first*8 + digit;
	first = -1;
	if(n < NSWITCH) { if(n != POWER) sw[n] ^= 1; }
	else if(n < NSWITCH+NLEVER) held[n-NSWITCH] = HOLD;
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
	if(!repeat)
		for(int i = 0; i < (int)nelem(controls); i++)
			if(controls[i].k == k) {
				int *n = &ship[controls[i].ship][controls[i].what];
				*n = down ? 1<<i | *n : *n & ~(1<<i);
			}
	if(!down || repeat && prog != TYPEWRITER) return;
	if(k >= XK_F1 && k < XK_F1+NPROG) { act(k-XK_F1); return; }
	if(k >= XK_F5 && k <= XK_F12) { onswitch(k-XK_F5); return; }
	if(k == XK_Escape) { consoleopen = false; return; }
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
		if(waiting.n < (int)nelem(waiting.u) && u < 0x2300) waiting.u[waiting.n++] = u;
		return;
	}
	if(k >= XK_1 && k < XK_1+NPROG) act(k-XK_1);
	else if(k == XK_c) consoleopen = !consoleopen;	/* the hall takes the visitor there */
	else if(k == XK_space && prog == MINSKYTRON) {
		static const int nice[] = { 0677721, 0776655, 0776633, 0676767, 0667733, 0777777, 0466722, 0772277, 0557722, 0457654 };
		static int i;
		i = (i+1) % nelem(nice);
		setsw(WORD, 18, nice[i]);
		held[START] = 1;	/* START again: the program looks at the switches only then */
	} else if(k == XK_space && prog == SNOWFLAKE)
		sw[SENSE+1] ^= 1;
}

static void onbutton(int x, int y, bool down)
{
	/* the light pen */
	pdp->penx = x-MARGIN, pdp->peny = 1023-(y-MARGIN);
	pdp->pendown = down && x < WIN;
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
	fonts[0].size = 20;

	initlamps();
	inittube();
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
		typewaiting();
		frameend = pdp->simtime/1000 + slice/1000;
		dpytime = pdp->dpy[0].last/1000;
		run(slice);
		flushdpy(&pdp->dpy[0]);
		for(int i = 0; i < NLEVER; i++) if(held[i]) held[i]--;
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
