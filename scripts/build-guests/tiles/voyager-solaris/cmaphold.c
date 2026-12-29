/*
 * cmaphold.c: keeps the greys of Gaim's windows in the colour map of voyager's 8-bit screen.
 *
 * All programs share 256 colour cells. Gaim (GTK+ 1.2) gives the cells of its greys back to the X server while its
 * windows still use them. HotJava then fills those cells with the colours of a page's pictures, and Gaim's windows
 * turn nearly black, with black text. A cell is free only when every client has given it back, so this client asks for
 * the same colours, read-only, before Gaim does, and never ends.
 *
 * The colours are GTK+ 1.2's defaults and the shades it makes of them, as read from the colour map of a good
 * session; Gaim needs no gtkrc. See docs/lab/retronet/STATION-voyager.md.
 *
 *   cmaphold &        hold the colours
 *   cmaphold fill &   for a test: take every cell that is or becomes free, as pictures do
 *
 * Solaris 2.6 has ld but no compiler and no crt1.o, so there is a _start here. cmaphold.sh builds it.
 */
typedef struct {
  unsigned long pixel;
  unsigned short red, green, blue;
  char flags, pad;
} XColor;
typedef struct _XDisplay Display;
extern Display *XOpenDisplay(const char *);
extern int XDefaultScreen(Display *), XFlush(Display *), XAllocColor(Display *, unsigned long, XColor *);
extern unsigned long XDefaultColormap(Display *, int);
extern int printf(const char *, ...), fflush(void *), pause(void), poll(void *, unsigned long, int);
extern void _exit(int);

char **_environ;
#pragma weak environ = _environ

__asm__(".globl _start\n_start:\n"
        "  mov %g0, %fp\n"
        "  ld [%sp + 64], %o0\n"
        "  add %sp, 68, %o1\n"
        "  sll %o0, 2, %o2\n"
        "  add %o2, 4, %o2\n"
        "  add %o1, %o2, %o2\n"
        "  call cmain\n"
        "  sub %sp, 32, %sp\n");

static Display *d;
static unsigned long map;
static int held, failed;

static void hold(unsigned r, unsigned g, unsigned b) {
  XColor c;
  c.red = r, c.green = g, c.blue = b, c.flags = 7;
  if (XAllocColor(d, map, &c))
    held++;
  else
    failed++;
}

/* 8 bits a colour, as the screen has them. Two of a kind: GTK+ makes a shade twice, one step apart */
static const unsigned char colours[][3] = {
    {0xd6, 0xd6, 0xd6}, {0x96, 0x96, 0x96}, {0xcb, 0xcb, 0xcb}, /* normal: background, dark, mid */
    {0xc3, 0xc3, 0xc3}, {0xfd, 0xfd, 0xfd}, {0xfe, 0xfe, 0xfe}, /* active: the same, and light */
    {0x88, 0x88, 0x88}, {0x89, 0x89, 0x89},                     /* active, dark */
    {0xea, 0xea, 0xea}, {0xa4, 0xa4, 0xa4}, {0xd2, 0xd2, 0xd2}, /* prelight */
    {0x00, 0x00, 0x9c}, {0x00, 0x00, 0xcb}, {0x10, 0x10, 0x5c}, /* selected */
    {0x10, 0x10, 0x5d}, {0x08, 0x08, 0x94}, {0x00, 0x05, 0x95},
    {0x75, 0x75, 0x75}, {0xff, 0xff, 0xff}, {0x00, 0x00, 0x00}, /* insensitive text, text areas, text */
};
#define COLOURS (sizeof colours / 3)

void cmain(int argc, char **argv, char **env) {
  static char done[COLOURS];
  int last = -1;
  unsigned n;
  _environ = env;
  d = XOpenDisplay(":0");
  if (!d)
    _exit(1);
  map = XDefaultColormap(d, XDefaultScreen(d));
  if (argc > 1) {
    unsigned i;
    for (i = 1;; i++) {
      failed = 0;
      while (failed < 8)
        i++, hold(i * 40503u & 0xffff, i * 25717u & 0xffff, i * 10007u & 0xffff);
      poll(0, 0, 50);
    }
  }
  /* what the map has no room for yet is tried again now and then */
  for (;;) {
    failed = 0;
    for (n = 0; n < COLOURS; n++)
      if (!done[n]) {
        int before = held;
        hold(colours[n][0] * 257u, colours[n][1] * 257u, colours[n][2] * 257u);
        done[n] = held > before;
      }
    if (failed != last)
      printf("held=%d failed=%d\n", held, last = failed), fflush(0);
    if (!failed)
      for (;;)
        pause();
    poll(0, 0, 10000);
  }
}
