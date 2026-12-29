/* iconv for the KolibriOS build of NetSurf 3.4. The program's own one counts characters, not bytes, never moves the caller's
 * pointers and stops at the first letter outside ASCII, so a Latin-1 page ended there and every form field went out empty.
 * Linked at a fixed address over the old one by netsurf-fix.py. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
extern int *kh_errno(void);
enum { UTF8, L1252, L9, C1251, KOI8, C866, ISO5, ISO2 };
#include "tables.h"
u32 kh_iconv_open(const char *, const char *); int kh_iconv_close(u32); u32 kh_iconv(u32, const u8 **, u32 *, u8 **, u32 *);
__attribute__((section(".entry"), used)) const void *const entry[3] = { kh_iconv_open, kh_iconv_close, kh_iconv };
static const u16 *const tab[] = { 0, 0, 0, t_cp1251, t_koi8_r, t_cp866, 0, t_iso8859_2 };
static const struct { char n[13]; u8 e; } names[] = {
  {"utf8", UTF8}, {"iso885915", L9}, {"windows1251", C1251}, {"cp1251", C1251}, {"koi8r", KOI8}, {"koi8ru", KOI8}, {"koi8u", KOI8},
  {"cp866", C866}, {"ibm866", C866}, {"iso88595", ISO5}, {"iso88592", ISO2}, {"windows1250", ISO2} };
/* anything not listed, ASCII and ISO-8859-1 among them, is read as windows-1252: better odd accents than no page */
static u32 find(const char *s) {
  char b[13]; u32 n = 0, i, j;
  for (; *s && !(s[0] == '/' && s[1] == '/') && n < 12; s++) {
    u8 c = *s; if (c >= 'A' && c <= 'Z') c += 32;
    if (c != '-' && c != '_') b[n++] = c;
  }
  b[n] = 0;
  for (i = 0; i < sizeof names / sizeof *names; i++) {
    for (j = 0; names[i].n[j] == b[j]; j++) if (!b[j]) return names[i].e;
  }
  return L1252;
}
static u32 up(u32 e, u32 c) { /* a byte of an 8-bit set to Unicode */
  if (c < 128) return c;
  if (tab[e]) return tab[e][c - 128];
  if (e == ISO5) return c <= 0xa0 || c == 0xad ? c : c == 0xf0 ? 0x2116 : c == 0xfd ? 0xa7 : c + 0x360;
  if (e == L9) switch (c) { case 0xa4: return 0x20ac; case 0xa6: return 0x160; case 0xa8: return 0x161; case 0xb4: return 0x17d;
    case 0xb8: return 0x17e; case 0xbc: return 0x152; case 0xbd: return 0x153; case 0xbe: return 0x178; }
  return c < 0xa0 ? t_cp1252[c - 128] : c;
}
u32 kh_iconv_open(const char *to, const char *from) { return 0x100 | find(to) << 4 | find(from); }
int kh_iconv_close(u32 cd) { return 0; }
u32 kh_iconv(u32 cd, const u8 **in, u32 *inl, u8 **out, u32 *outl) {
  u32 f = cd & 15, t = cd >> 4 & 15, bad = 0;
  if (!in || !*in) return 0;
  while (*inl) {
    const u8 *p = *in; u32 c = *p, n = 1, m, i; u8 b[4];
    if (f != UTF8) c = up(f, c);
    else if (c >= 128) {
      if (c < 0xc2 || c > 0xf4) { bad = 138; break; }
      n = c < 0xe0 ? 2 : c < 0xf0 ? 3 : 4; c &= 0x7f >> n;
      for (i = 1; i < n && i < *inl; i++) { if ((p[i] & 0xc0) != 0x80) break; c = c << 6 | (p[i] & 63); }
      if (i < n) { bad = i == *inl ? 22 : 138; break; }
      if ((n == 3 && c < 0x800) || (n == 4 && (c < 0x10000 || c > 0x10ffff)) || c >> 11 == 27) { bad = 138; break; }
    }
    if (t != UTF8) { m = 1; b[0] = '?'; for (i = 0; i < 256; i++) if (up(t, i) == c) { b[0] = i; break; } }
    else if (c < 0x80) { m = 1; b[0] = c; }
    else if (c < 0x800) { m = 2; b[0] = 0xc0 | c >> 6; b[1] = 0x80 | (c & 63); }
    else if (c < 0x10000) { m = 3; b[0] = 0xe0 | c >> 12; b[1] = 0x80 | (c >> 6 & 63); b[2] = 0x80 | (c & 63); }
    else { m = 4; b[0] = 0xf0 | c >> 18; b[1] = 0x80 | (c >> 12 & 63); b[2] = 0x80 | (c >> 6 & 63); b[3] = 0x80 | (c & 63); }
    if (m > *outl) { bad = 7; break; }
    for (i = 0; i < m; i++) (*out)[i] = b[i];
    *out += m; *outl -= m; *in += n; *inl -= n;
  }
  if (!bad) return 0;
  *kh_errno() = bad; return -1;
}
