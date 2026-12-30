/* The outlines of letters, read from Type 1 and TrueType font files. No AppKit here. */
#include "outline.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned char Byte;

typedef struct {
    char name[32];
    const Byte *code; /* Type 1: the program that draws it */
    int len;          /* Type 1: the program's length; TrueType: the number of the glyph */
} Glyph;

typedef struct {
    int left, right, by;
} Kern;

struct Font {
    Byte *file, *plain; /* plain: the decrypted half of a Type 1 font, or a TrueType font out of its clothes */
    int plain_len;
    Glyph *glyph;
    int glyphs;
    const Byte **subr;
    int *subr_len;
    int subrs;
    float slant; /* of the font's matrix */
    int truetype, units, long_loca, wide, num_glyphs;
    const Byte *cmap, *glyf, *loca, *hmtx, *end;
    Kern *kern;
    int kerns;
    float ascent, descent;
};

/* ---- the names of characters ---- */

static const char *const ascii[95] = {
    "space", "exclam", "quotedbl", "numbersign", "dollar", "percent", "ampersand", "quotesingle", "parenleft",
    "parenright", "asterisk", "plus", "comma", "hyphen", "period", "slash", "zero", "one", "two", "three", "four",
    "five", "six", "seven", "eight", "nine", "colon", "semicolon", "less", "equal", "greater", "question", "at", "A",
    "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X",
    "Y", "Z", "bracketleft", "backslash", "bracketright", "asciicircum", "underscore", "grave", "a", "b", "c", "d",
    "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "braceleft", "bar", "braceright", "asciitilde"};

static const char *const latin[96] = {
    "space", "exclamdown", "cent", "sterling", "currency", "yen", "brokenbar", "section", "dieresis", "copyright",
    "ordfeminine", "guillemotleft", "logicalnot", "hyphen", "registered", "macron", "degree", "plusminus",
    "twosuperior", "threesuperior", "acute", "mu", "paragraph", "periodcentered", "cedilla", "onesuperior",
    "ordmasculine", "guillemotright", "onequarter", "onehalf", "threequarters", "questiondown", "Agrave", "Aacute",
    "Acircumflex", "Atilde", "Adieresis", "Aring", "AE", "Ccedilla", "Egrave", "Eacute", "Ecircumflex", "Edieresis",
    "Igrave", "Iacute", "Icircumflex", "Idieresis", "Eth", "Ntilde", "Ograve", "Oacute", "Ocircumflex", "Otilde",
    "Odieresis", "multiply", "Oslash", "Ugrave", "Uacute", "Ucircumflex", "Udieresis", "Yacute", "Thorn",
    "germandbls", "agrave", "aacute", "acircumflex", "atilde", "adieresis", "aring", "ae", "ccedilla", "egrave",
    "eacute", "ecircumflex", "edieresis", "igrave", "iacute", "icircumflex", "idieresis", "eth", "ntilde", "ograve",
    "oacute", "ocircumflex", "otilde", "odieresis", "divide", "oslash", "ugrave", "uacute", "ucircumflex",
    "udieresis", "yacute", "thorn", "ydieresis"};

static const struct {
    int unicode;
    const char *name;
} others[] = {{0x131, "dotlessi"},     {0x152, "OE"},          {0x153, "oe"},         {0x192, "florin"},
              {0x2013, "endash"},      {0x2014, "emdash"},     {0x2018, "quoteleft"}, {0x2019, "quoteright"},
              {0x201c, "quotedblleft"}, {0x201d, "quotedblright"}, {0x2020, "dagger"}, {0x2022, "bullet"},
              {0x2026, "ellipsis"},    {0x2122, "trademark"},  {0xfb01, "fi"},        {0xfb02, "fl"}};

/* The accents of Adobe's standard encoding, which accented letters are put together from. */
static const struct {
    int code;
    const char *name;
} accents[] = {{193, "grave"},     {194, "acute"},        {195, "circumflex"}, {196, "tilde"},  {197, "macron"},
               {198, "breve"},     {199, "dotaccent"},    {200, "dieresis"},   {202, "ring"},   {203, "cedilla"},
               {205, "hungarumlaut"}, {206, "ogonek"},    {207, "caron"},      {245, "dotlessi"}};

static const char *name_of(int unicode)
{
    int i;
    if (unicode >= 32 && unicode < 127)
        return ascii[unicode - 32];
    if (unicode >= 160 && unicode < 256)
        return latin[unicode - 160];
    for (i = 0; i < (int)(sizeof others / sizeof *others); i++)
        if (others[i].unicode == unicode)
            return others[i].name;
    return 0;
}

static const char *standard_name(int code)
{
    int i;
    for (i = 0; i < (int)(sizeof accents / sizeof *accents); i++)
        if (accents[i].code == code)
            return accents[i].name;
    return code >= 32 && code < 127 ? ascii[code - 32] : 0;
}

static int by_name(const void *a, const void *b)
{
    return strcmp(((const Glyph *)a)->name, ((const Glyph *)b)->name);
}

static Glyph *find(Font *f, const char *name)
{
    Glyph key;
    if (!name)
        return 0;
    strncpy(key.name, name, sizeof key.name - 1);
    key.name[sizeof key.name - 1] = 0;
    return (Glyph *)bsearch(&key, f->glyph, f->glyphs, sizeof(Glyph), by_name);
}

static Glyph *new_glyph(Font *f, const char *name, int n)
{
    Glyph *g;
    if (f->glyphs % 128 == 0)
        f->glyph = (Glyph *)realloc(f->glyph, (f->glyphs + 128) * sizeof(Glyph));
    g = &f->glyph[f->glyphs++];
    memset(g, 0, sizeof *g);
    memcpy(g->name, name, n < 31 ? n : 31);
    return g;
}

/* ---- reading a file ---- */

static Byte *read_file(const char *path, int *len)
{
    FILE *in = fopen(path, "rb");
    Byte *b;
    long n;
    if (!in)
        return 0;
    fseek(in, 0, SEEK_END);
    n = ftell(in);
    rewind(in);
    b = n > 0 ? (Byte *)malloc(n + 1) : 0;
    if (b && fread(b, 1, n, in) != (size_t)n) {
        free(b);
        b = 0;
    }
    fclose(in);
    if (b)
        b[n] = 0;
    *len = n;
    return b;
}

static const Byte *look_for(const Byte *b, const Byte *end, const char *what)
{
    int n = strlen(what);
    for (; b + n <= end; b++)
        if (*b == (Byte)*what && !memcmp(b, what, n))
            return b;
    return 0;
}

static int hex(int c)
{
    return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1;
}

/* ---- Type 1 ---- */

static void decrypt(Byte *out, const Byte *in, int n, unsigned r)
{
    int i;
    for (i = 0; i < n; i++) {
        Byte c = in[i];
        out[i] = c ^ (r >> 8);
        r = ((c + r) * 52845 + 22719) & 0xffff;
    }
}

/* At "12 34 RD " and bytes: takes the last number for the length. Returns the bytes, decrypted in place. */
static Byte *program(Byte *p, Byte *end, int skip, int *len)
{
    int n = strtol((char *)p, (char **)&p, 10);
    while (p < end && *p == ' ')
        p++;
    while (p < end && *p != ' ') /* RD or -| */
        p++;
    p++;
    if (n < skip || p + n > end)
        return 0;
    decrypt(p, p, n, 4330);
    *len = n - skip;
    return p + skip;
}

static int open_type1(Font *f, int file_len)
{
    const Byte *end = f->file + file_len, *b = look_for(f->file, end, "eexec"), *m;
    Byte *p, *stop;
    int n = 0, skip = 4, i;
    if (!b)
        return 0;
    m = look_for(f->file, b, "/FontMatrix");
    if (m && (m = (const Byte *)strchr((const char *)m, '['))) {
        char *q = (char *)m + 1;
        double a = strtod(q, &q), c;
        strtod(q, &q);
        c = strtod(q, &q);
        if (a)
            f->slant = c / a;
    }
    for (b += 5; b < end && (*b == ' ' || *b == '\n' || *b == '\r' || *b == '\t'); b++)
        ;
    f->plain = (Byte *)malloc(end - b + 1);
    if (hex(b[0]) >= 0 && hex(b[1]) >= 0 && hex(b[2]) >= 0 && hex(b[3]) >= 0) {
        int high = -1, h;
        for (; b < end; b++)
            if ((h = hex(*b)) >= 0) {
                if (high < 0)
                    high = h;
                else {
                    f->plain[n++] = high << 4 | h;
                    high = -1;
                }
            }
    } else {
        n = end - b;
        memcpy(f->plain, b, n);
    }
    decrypt(f->plain, f->plain, n, 55665);
    f->plain[n] = 0;
    stop = f->plain + n;
    if ((b = look_for(f->plain, stop, "/lenIV")))
        skip = atoi((const char *)b + 6);
    if ((b = look_for(f->plain, stop, "/Subrs"))) {
        p = (Byte *)b + 6;
        f->subrs = atoi((char *)p);
        if (f->subrs < 0 || f->subrs > 10000)
            return 0;
        f->subr = (const Byte **)calloc(f->subrs + 1, sizeof(Byte *));
        f->subr_len = (int *)calloc(f->subrs + 1, sizeof(int));
        for (;;) {
            Byte *c, *d;
            int len;
            for (c = p; c < stop - 4 && memcmp(c, "dup ", 4); c++)
                if (*c == '/')
                    break;
            if (c >= stop - 4 || *c == '/')
                break;
            i = strtol((char *)c + 4, (char **)&d, 10);
            if (!(d = program(d, stop, skip, &len)) || i < 0 || i >= f->subrs)
                break;
            f->subr[i] = d;
            f->subr_len[i] = len;
            p = d + len;
        }
    }
    if (!(b = look_for(f->plain, stop, "/CharStrings")))
        return 0;
    for (p = (Byte *)b + 12; p < stop;) {
        Byte *name, *d;
        int len;
        Glyph *g;
        while (p < stop && *p != '/' && memcmp(p, "end", 3))
            p++;
        if (p >= stop || *p != '/')
            break;
        name = ++p;
        while (p < stop && *p != ' ')
            p++;
        if (!(d = program(p, stop, skip, &len)))
            break;
        g = new_glyph(f, (char *)name, p - name);
        g->code = d;
        g->len = len;
        p = d + len;
    }
    f->units = 1000;
    return f->glyphs > 0;
}

typedef struct {
    Font *f;
    Shape *to;
    float x, y, scale, at_x, at_y; /* x and y in the font's units */
    float side, width;
    float stack[48], ps[24];
    Pt flex[8];
    int n, ps_n, flexing, flexes, depth, done;
} Pen;

static Pt put(Pen *p, float x, float y)
{
    Pt o;
    o.x = p->at_x + (x + y * p->f->slant) * p->scale;
    o.y = p->at_y - y * p->scale;
    return o;
}

static void move_by(Pen *p, float dx, float dy)
{
    p->x += dx;
    p->y += dy;
    if (p->flexing) {
        if (p->flexes < 8) {
            p->flex[p->flexes].x = p->x;
            p->flex[p->flexes++].y = p->y;
        }
    } else if (p->to) {
        Pt o = put(p, p->x, p->y);
        shape_move(p->to, o.x, o.y);
    }
}

static void line_by(Pen *p, float dx, float dy)
{
    Pt o = put(p, p->x += dx, p->y += dy);
    if (p->to)
        shape_line(p->to, o.x, o.y);
}

static void curve_by(Pen *p, float a, float b, float c, float d, float e, float f)
{
    Pt k = put(p, p->x + a, p->y + b), l = put(p, p->x + a + c, p->y + b + d);
    p->x += a + c + e;
    p->y += b + d + f;
    if (p->to)
        shape_curve(p->to, k, l, put(p, p->x, p->y), .1);
}

static void run(Pen *p, const Byte *c, int len);

static void draw_part(Pen *p, int code, float x, float y)
{
    Glyph *g = find(p->f, standard_name(code));
    Pen part = *p;
    if (!g || p->depth > 8)
        return;
    part.n = part.ps_n = part.flexing = part.done = 0;
    part.depth++;
    part.at_x += (x + y * p->f->slant) * p->scale;
    part.at_y -= y * p->scale;
    run(&part, g->code, g->len);
}

static void run(Pen *p, const Byte *c, int len)
{
    const Byte *end = c + len;
    float *s = p->stack;
    if (++p->depth > 12)
        return;
    while (c < end && !p->done) {
        int v = *c++, n = p->n;
        if (v >= 32) {
            float x;
            if (v < 247)
                x = v - 139;
            else if (v < 251)
                x = (v - 247) * 256 + *c++ + 108;
            else if (v < 255)
                x = -(v - 251) * 256 - *c++ - 108;
            else {
                x = (int)((unsigned)c[0] << 24 | c[1] << 16 | c[2] << 8 | c[3]);
                c += 4;
            }
            if (p->n < 48)
                s[p->n++] = x;
            continue;
        }
        if (v == 12)
            v = 32 + *c++;
        p->n = 0;
        switch (v) {
        case 13: /* hsbw */
            p->side = p->x = s[0];
            p->y = 0;
            p->width = s[1];
            break;
        case 32 + 7: /* sbw */
            p->side = p->x = s[0];
            p->y = s[1];
            p->width = s[2];
            break;
        case 21: move_by(p, s[0], s[1]); break;
        case 22: move_by(p, s[0], 0); break;
        case 4: move_by(p, 0, s[0]); break;
        case 5: line_by(p, s[0], s[1]); break;
        case 6: line_by(p, s[0], 0); break;
        case 7: line_by(p, 0, s[0]); break;
        case 8: curve_by(p, s[0], s[1], s[2], s[3], s[4], s[5]); break;
        case 30: curve_by(p, 0, s[0], s[1], s[2], s[3], 0); break;
        case 31: curve_by(p, s[0], 0, s[1], s[2], 0, s[3]); break;
        case 10: /* callsubr */
            if (n > 0) {
                int i = (int)s[n - 1];
                p->n = n - 1;
                if (i >= 0 && i < p->f->subrs && p->f->subr[i])
                    run(p, p->f->subr[i], p->f->subr_len[i]);
            }
            break;
        case 11: /* return */
            p->n = n;
            p->depth--;
            return;
        case 14: p->done = 1; break;
        case 32 + 12: /* div */
            if (n > 1) {
                s[n - 2] /= s[n - 1];
                p->n = n - 1;
            }
            break;
        case 32 + 6: { /* seac: a letter and its accent */
            float side = p->side;
            draw_part(p, (int)s[3], 0, 0);
            draw_part(p, (int)s[4], side - s[0] + s[1], s[2]);
            p->done = 1;
            break;
        }
        case 32 + 16: { /* callothersubr */
            int which, count, i;
            if (n < 2)
                break;
            which = (int)s[n - 1];
            count = (int)s[n - 2];
            if (count < 0 || count > n - 2)
                count = 0;
            p->n = n - 2 - count;
            p->ps_n = 0;
            if (which == 1) {
                p->flexing = 1;
                p->flexes = 0;
            } else if (which == 0 && p->flexes >= 7) {
                Pt *q = p->flex;
                p->flexing = 0;
                if (p->to) {
                    shape_curve(p->to, put(p, q[1].x, q[1].y), put(p, q[2].x, q[2].y), put(p, q[3].x, q[3].y), .1);
                    shape_curve(p->to, put(p, q[4].x, q[4].y), put(p, q[5].x, q[5].y), put(p, q[6].x, q[6].y), .1);
                }
                p->ps[p->ps_n++] = p->y;
                p->ps[p->ps_n++] = p->x;
            } else if (which == 3)
                p->ps[p->ps_n++] = 3;
            else if (which != 2)
                for (i = 0; i < count && i < 24; i++)
                    p->ps[p->ps_n++] = s[n - 3 - i];
            break;
        }
        case 32 + 17: /* pop */
            p->n = n;
            if (p->n < 48)
                s[p->n++] = p->ps_n ? p->ps[--p->ps_n] : 0;
            break;
        default: break; /* closepath and hints; setcurrentpoint says where the pen is already */
        }
    }
    p->depth--;
}

/* ---- TrueType ---- */

static int u16(const Byte *b)
{
    return b[0] << 8 | b[1];
}

static int s16(const Byte *b)
{
    return (short)u16(b);
}

static unsigned u32(const Byte *b)
{
    return (unsigned)u16(b) << 16 | u16(b + 2);
}

static const Byte *table(const Byte *b, int len, const char *tag)
{
    int i, n = u16(b + 4);
    for (i = 0; i < n && 28 + 16 * i <= len; i++)
        if (!memcmp(b + 12 + 16 * i, tag, 4)) {
            unsigned at = u32(b + 12 + 16 * i + 8);
            return at < (unsigned)len ? b + at : 0;
        }
    return 0;
}

static int open_truetype(Font *f, const Byte *b, int len)
{
    const Byte *head = table(b, len, "head"), *maxp = table(b, len, "maxp"), *hhea = table(b, len, "hhea");
    f->glyf = table(b, len, "glyf");
    f->loca = table(b, len, "loca");
    f->hmtx = table(b, len, "hmtx");
    f->end = b + len;
    if (!head || !maxp || !hhea || !f->glyf || !f->loca || !f->hmtx)
        return 0;
    f->truetype = 1;
    f->units = u16(head + 18);
    f->long_loca = u16(head + 50);
    f->num_glyphs = u16(maxp + 4);
    f->wide = u16(hhea + 34);
    f->ascent = (float)s16(hhea + 4) / f->units;
    f->descent = -(float)s16(hhea + 6) / f->units;
    if ((b = table(b, len, "cmap"))) {
        int i, n = u16(b + 2);
        for (i = 0; i < n; i++) {
            const Byte *t = b + u32(b + 4 + 8 * i + 4);
            if (t + 16 < f->end && u16(t) == 4 && u16(b + 4 + 8 * i) != 1)
                f->cmap = t;
        }
    }
    return f->units > 0 && f->wide > 0;
}

/* Charcoal: a list of glyph numbers by name, and the TrueType font as hexadecimal strings. */
static int open_dressed(Font *f, int file_len)
{
    const Byte *end = f->file + file_len, *b = look_for(f->file, end, "/CharStrings"), *t;
    int n = 0, high = -1, h;
    if (!b)
        return 0;
    while (b < end && !(*b == '\n' && b[1] == '/'))
        b++;
    while (b + 2 < end && *b == '\n' && b[1] == '/') {
        const Byte *name = b + 2;
        for (b = name; b < end && *b != ' '; b++)
            ;
        new_glyph(f, (const char *)name, b - name)->len = atoi((const char *)b);
        while (b < end && *b != '\n')
            b++;
    }
    if (!(b = look_for(f->file, end, "/sfnts")))
        return 0;
    f->plain = (Byte *)malloc((end - b) / 2 + 1);
    for (; b < end && *b != ']'; b++) {
        if (*b != '<')
            continue;
        for (t = b + 1; t < end && *t != '>'; t++)
            if ((h = hex(*t)) >= 0) {
                if (high < 0)
                    high = h;
                else {
                    f->plain[n++] = high << 4 | h;
                    high = -1;
                }
            }
        if (n & 1) /* each string has a byte too many: strings have an odd length by the format's rules */
            n--;
        b = t;
    }
    f->plain_len = n;
    return f->glyphs > 0 && open_truetype(f, f->plain, n);
}

static int glyph_number(Font *f, int unicode)
{
    const Byte *t = f->cmap;
    int i, n;
    if (f->glyphs) {
        Glyph *g = find(f, name_of(unicode));
        return g ? g->len : 0;
    }
    if (!t)
        return 0;
    n = u16(t + 6) / 2;
    for (i = 0; i < n; i++) {
        const Byte *end = t + 14 + 2 * i, *start = end + 2 * n + 2, *delta = start + 2 * n, *range = delta + 2 * n;
        if (unicode > u16(end))
            continue;
        if (unicode < u16(start))
            return 0;
        if (!u16(range))
            return (unicode + u16(delta)) & 0xffff;
        range += u16(range) + 2 * (unicode - u16(start));
        return range + 2 <= f->end && u16(range) ? (u16(range) + u16(delta)) & 0xffff : 0;
    }
    return 0;
}

static void draw_glyph(Font *f, int g, float a, float b, float c, float d, float e, float h, Shape *s, int depth)
{
    static Byte flag[2000];
    static Pt at[2000];
    const Byte *p, *q;
    int contours, n, i, k, from, x = 0, y = 0;
    unsigned o0, o1;
    if (g < 0 || g >= f->num_glyphs || depth > 5)
        return;
    o0 = f->long_loca ? u32(f->loca + 4 * g) : 2 * u16(f->loca + 2 * g);
    o1 = f->long_loca ? u32(f->loca + 4 * g + 4) : 2 * u16(f->loca + 2 * g + 2);
    p = f->glyf + o0;
    if (o1 <= o0 || f->glyf + o1 > f->end)
        return;
    contours = s16(p);
    p += 10;
    if (contours < 0) {
        int more = 1;
        while (more) {
            int flags = u16(p), part = u16(p + 2);
            float m[4] = {1, 0, 0, 1}, dx = 0, dy = 0;
            p += 4;
            if (flags & 1) {
                dx = s16(p);
                dy = s16(p + 2);
                p += 4;
            } else {
                dx = (signed char)p[0];
                dy = (signed char)p[1];
                p += 2;
            }
            if (!(flags & 2))
                dx = dy = 0;
            if (flags & 8) {
                m[0] = m[3] = s16(p) / 16384.0;
                p += 2;
            } else if (flags & 0x40) {
                m[0] = s16(p) / 16384.0;
                m[3] = s16(p + 2) / 16384.0;
                p += 4;
            } else if (flags & 0x80) {
                for (i = 0; i < 4; i++)
                    m[i] = s16(p + 2 * i) / 16384.0;
                p += 8;
            }
            draw_glyph(f, part, a * m[0] + c * m[1], b * m[0] + d * m[1], a * m[2] + c * m[3], b * m[2] + d * m[3],
                       a * dx + c * dy + e, b * dx + d * dy + h, s, depth + 1);
            more = flags & 0x20;
        }
        return;
    }
    q = p + 2 * contours;
    n = contours ? u16(q - 2) + 1 : 0;
    if (n > 2000)
        return;
    q += 2 + u16(q);
    for (i = 0; i < n;) {
        Byte v = *q++;
        flag[i++] = v;
        if (v & 8)
            for (k = *q++; k > 0 && i < n; k--)
                flag[i++] = v;
    }
    for (i = 0; i < n; i++) {
        if (flag[i] & 2)
            x += flag[i] & 16 ? *q++ : -(int)*q++;
        else if (!(flag[i] & 16)) {
            x += s16(q);
            q += 2;
        }
        at[i].x = x;
    }
    for (i = 0; i < n; i++) {
        if (flag[i] & 4)
            y += flag[i] & 32 ? *q++ : -(int)*q++;
        else if (!(flag[i] & 32)) {
            y += s16(q);
            q += 2;
        }
        at[i].y = y;
    }
    for (i = 0; i < n; i++) {
        float u = at[i].x, v = at[i].y;
        at[i].x = a * u + c * v + e;
        at[i].y = b * u + d * v + h;
    }
    for (k = from = 0; k < contours; k++) {
        int to = u16(p + 2 * k), count = to - from + 1, first = -1, j;
        Pt start, now;
        if (count < 2 || to >= n) {
            from = to + 1;
            continue;
        }
        for (i = 0; i < count && first < 0; i++)
            if (flag[from + i] & 1)
                first = i;
        if (first < 0) { /* no point is on the curve: begin halfway between two */
            start.x = (at[from].x + at[to].x) / 2;
            start.y = (at[from].y + at[to].y) / 2;
            first = -1;
        } else
            start = at[from + first];
        shape_move(s, start.x, start.y);
        now = start;
        for (j = 1; j <= count; j++) {
            int m = from + (first + j) % count, m2 = from + (first + j + 1) % count;
            Pt end, c1, c2;
            if (first < 0) {
                m = from + j - 1;
                m2 = from + j % count;
            }
            if (flag[m] & 1) {
                if (j < count)
                    shape_line(s, at[m].x, at[m].y);
                now = at[m];
                continue;
            }
            if (j == count && first < 0)
                end = start;
            else if (flag[m2] & 1) {
                end = at[m2];
                j++;
            } else {
                end.x = (at[m].x + at[m2].x) / 2;
                end.y = (at[m].y + at[m2].y) / 2;
            }
            c1.x = now.x + 2 * (at[m].x - now.x) / 3;
            c1.y = now.y + 2 * (at[m].y - now.y) / 3;
            c2.x = end.x + 2 * (at[m].x - end.x) / 3;
            c2.y = end.y + 2 * (at[m].y - end.y) / 3;
            shape_curve(s, c1, c2, end, .1);
            now = end;
        }
        from = to + 1;
    }
}

/* ---- kerning: from the .afm beside a system font ---- */

static int glyph_index(Font *f, const char *name)
{
    Glyph *g = find(f, name);
    return g ? g - f->glyph : -1;
}

static int by_pair(const void *a, const void *b)
{
    const Kern *k = (const Kern *)a, *l = (const Kern *)b;
    return k->left != l->left ? k->left - l->left : k->right - l->right;
}

static void read_afm(Font *f, const char *file)
{
    char path[512], line[256], a[64], b[64];
    const char *name = strrchr(file, '/');
    float by;
    FILE *in;
    name = name ? name + 1 : file;
    if (name - file + 2 * strlen(name) + 20 > sizeof path)
        return;
    sprintf(path, "%.*s../%s.font/%s.afm", (int)(name - file), file, name, name);
    if (!(in = fopen(path, "r")))
        return;
    while (fgets(line, sizeof line, in)) {
        if (sscanf(line, "KPX %63s %63s %f", a, b, &by) == 3) {
            Kern k;
            k.left = glyph_index(f, a);
            k.right = glyph_index(f, b);
            k.by = (int)by;
            if (k.left < 0 || k.right < 0)
                continue;
            if (f->kerns % 256 == 0)
                f->kern = (Kern *)realloc(f->kern, (f->kerns + 256) * sizeof(Kern));
            f->kern[f->kerns++] = k;
        } else if (sscanf(line, "Ascender %f", &by) == 1)
            f->ascent = by / 1000;
        else if (sscanf(line, "Descender %f", &by) == 1)
            f->descent = -by / 1000;
    }
    fclose(in);
    qsort(f->kern, f->kerns, sizeof(Kern), by_pair);
}

/* ---- what the programs use ---- */

Font *font_open(const char *file)
{
    Font *f = (Font *)calloc(1, sizeof(Font));
    int len, ok = 0;
    f->ascent = .75;
    f->descent = .25;
    f->file = read_file(file, &len);
    if (f->file && len > 100) {
        if (!memcmp(f->file, "\0\1\0\0", 4))
            ok = open_truetype(f, f->file, len);
        else if (!memcmp(f->file, "%!PS-TrueTypeFont", 17))
            ok = open_dressed(f, len);
        else if (!memcmp(f->file, "%!", 2))
            ok = open_type1(f, len);
    }
    if (!ok) {
        font_close(f);
        return 0;
    }
    if (f->glyphs) {
        qsort(f->glyph, f->glyphs, sizeof(Glyph), by_name);
        read_afm(f, file);
    }
    return f;
}

void font_close(Font *f)
{
    if (!f)
        return;
    free(f->file);
    free(f->plain);
    free(f->glyph);
    free(f->subr);
    free(f->subr_len);
    free(f->kern);
    free(f);
}

float font_letter(Font *f, int unicode, float size, float x, float y, Shape *s)
{
    float scale = size / f->units;
    if (f->truetype) {
        int g = glyph_number(f, unicode);
        if (s)
            draw_glyph(f, g, scale, 0, 0, -scale, x, y, s, 0);
        if (g >= f->num_glyphs)
            g = 0;
        return u16(f->hmtx + 4 * (g < f->wide ? g : f->wide - 1)) * scale;
    } else {
        Glyph *g = find(f, name_of(unicode));
        Pen p;
        if (!g && !(g = find(f, ".notdef")))
            return 0;
        memset(&p, 0, sizeof p);
        p.f = f;
        p.to = s;
        p.scale = scale;
        p.at_x = x;
        p.at_y = y;
        run(&p, g->code, g->len);
        return p.width * scale;
    }
}

float font_kern(Font *f, int left, int right, float size)
{
    Kern key, *k;
    if (!f->kerns)
        return 0;
    key.left = glyph_index(f, name_of(left));
    key.right = glyph_index(f, name_of(right));
    k = (Kern *)bsearch(&key, f->kern, f->kerns, sizeof(Kern), by_pair);
    return k ? k->by * size / 1000 : 0;
}

float font_ascent(Font *f)
{
    return f->ascent;
}

float font_descent(Font *f)
{
    return f->descent;
}
