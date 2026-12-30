#include "wordart.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PI 3.14159265
#define BANDS 64

/* face, bold, italic, {shape, bend, fill, colour, second colour, edge, its colour, shadow, its colour, depth, its colour} */
const Style art_styles[STYLES] = {
    {"Besley Black", 0, 0, {ARCH, 60, DOWNWARDS, 0x2e6fe0, 0x8fd0ff, 4, 0x12275c, DROPPED, 0xc3c7d2, 0, 0x12275c}},
    {"League Gothic", 0, 0, {CAN, 80, RAINBOW, 0xe8262a, 0x8a2fa8, 3, 0x2a1640, LYING, 0xc9c9cf, 0, 0x2a1640}},
    {"M Plus Rounded", 0, 0, {WAVE, 80, DOWNWARDS, 0xffd21c, 0xf0461e, 4, 0x8a1c10, NO_SHADOW, 0xc3c7d2, 6, 0xb8361c}},
    {"Michroma", 0, 0, {FAR_AWAY, 100, DOWNWARDS, 0x1b2a6b, 0x46c8d8, 0, 0x101010, LYING, 0xc2ccd6, 0, 0x101010}},
    {"Garamond Italic", 1, 1, {FLAG, 80, DOWNWARDS, 0xf8e08a, 0xb07a14, 3, 0x5c3c06, DROPPED, 0xcac4b4, 0, 0x5c3c06}},
    {"Helvetica", 1, 0, {PLAIN, 100, ONE_COLOUR, 0xffffff, 0xffffff, 5, 0xc81e28, DROPPED, 0xe6b4b4, 0, 0x7a1218}},
    {"League Gothic", 0, 0, {BULGE, 90, DOWNWARDS, 0xa6e85c, 0x1f8a3a, 4, 0x0f3d1c, NO_SHADOW, 0xc3c7d2, 8, 0x17622a}},
    {"Besley Black", 0, 0, {GROW, 80, ACROSS, 0x7a2bd0, 0xf0468c, 0, 0x2a1640, DROPPED, 0xd6c6dc, 0, 0x2a1640}},
    {"M Plus Rounded", 0, 0, {CIRCLE, 100, RAINBOW, 0xe8262a, 0x8a2fa8, 0, 0x101010, NO_SHADOW, 0xc3c7d2, 0, 0x101010}},
    {"Times", 1, 0, {SLANT, 90, DOWNWARDS, 0xf4f6fa, 0x7c869c, 3, 0x2c3242, NO_SHADOW, 0xc3c7d2, 10, 0x59627a}},
};

/* ---- the shapes ---- */

/* u goes from 0 to 1 along the text and v from 0 to 1 downwards. w, h: the size of the straight text. k: how much. */
static Pt bend(int shape, float u, float v, float w, float h, float k)
{
    Pt p;
    float a, r;
    p.x = u * w;
    p.y = v * h;
    switch (shape) {
    case SLANT: p.y -= u * w * .22 * k; break;
    case ARCH:
    case SMILE:
        a = 2.4 * k + .01; /* the angle of the whole arch */
        r = w / a;
        if (shape == ARCH) {
            r += (1 - v) * h;
            p.x = r * sin((u - .5) * a);
            p.y = -r * cos((u - .5) * a);
        } else {
            r += v * h;
            p.x = r * sin((u - .5) * a);
            p.y = r * cos((u - .5) * a);
        }
        break;
    case CIRCLE:
        r = w / (2 * PI) * 1.08 + (1 - v) * h;
        a = (u - .5) * 2 * PI * .94 * (k > 1 ? 1 : k < .3 ? .3 : k);
        p.x = r * sin(a);
        p.y = -r * cos(a);
        break;
    case WAVE: p.y += sin(u * 2 * PI) * h * .4 * k; break;
    case FLAG: p.y += sin(u * 4 * PI) * h * .22 * k; break;
    case BULGE: p.y = h / 2 + (v - .5) * h * (.7 + 1.1 * k * sin(PI * u)); break;
    case PINCH: p.y = h / 2 + (v - .5) * h * (1 + .9 * k - 1.2 * k * sin(PI * u)); break;
    case GROW: p.y = h - (1 - v) * h * (1 - .55 * k + 1.3 * k * u); break;
    case FAR_AWAY:
        p.x = w / 2 + (u - .5) * w * (1 - .42 * k * (1 - v));
        p.y = v * h * (1 + .7 * k);
        break;
    case CAN: p.y = v * h - (1 - v) * sin(PI * u) * h * .9 * k; break;
    }
    return p;
}

/* Long lines are cut in short ones first, so that they can bend. */
static void warp(Shape *out, const Shape *in, const Art *a)
{
    float x0, y0, x1, y1, w, h, step;
    int c, i, j, n;
    shape_bounds(in, &x0, &y0, &x1, &y1);
    w = x1 - x0 > 1 ? x1 - x0 : 1;
    h = y1 - y0 > 1 ? y1 - y0 : 1;
    step = a->shape == PLAIN || a->shape == SLANT ? 1e9 : h / 12;
    for (c = 0; c < in->contours; c++) {
        int from = in->start[c], to = c + 1 < in->contours ? in->start[c + 1] : in->n;
        for (i = from; i < to; i++) {
            Pt p = in->p[i], q = in->p[i + 1 < to ? i + 1 : from];
            n = (int)(sqrt((q.x - p.x) * (q.x - p.x) + (q.y - p.y) * (q.y - p.y)) / step) + 1;
            for (j = 0; j < n; j++) {
                float t = (float)j / n;
                Pt b = bend(a->shape, (p.x + (q.x - p.x) * t - x0) / w, (p.y + (q.y - p.y) * t - y0) / h, w, h,
                            a->bend / 100.);
                if (i == from && j == 0)
                    shape_move(out, b.x, b.y);
                else
                    shape_line(out, b.x, b.y);
            }
        }
    }
}

static void shift(Shape *s, float dx, float dy)
{
    int i;
    for (i = 0; i < s->n; i++)
        s->p[i].x += dx, s->p[i].y += dy;
}

void drawing_make(Drawing *d, const Shape *line, const Art *a)
{
    float b[4], s[4], pad = a->edge / 8. + 2, drop;
    int c, i;
    memset(d, 0, sizeof *d);
    shape_init(&d->face);
    shape_init(&d->edge);
    shape_init(&d->shadow);
    warp(&d->face, line, a);
    shape_bounds(&d->face, &d->x0, &d->y0, &d->x1, &d->y1);
    if (a->edge)
        for (c = 0; c < d->face.contours; c++) {
            int from = d->face.start[c], to = c + 1 < d->face.contours ? d->face.start[c + 1] : d->face.n;
            if (to - from > 1)
                shape_stroke(&d->edge, d->face.p + from, to - from, 1, a->edge / 4.);
        }
    if (a->shadow) {
        shape_add(&d->shadow, &d->face, 0, 0);
        drop = (d->y1 - d->y0) * .07 + a->depth;
        if (a->shadow == DROPPED)
            shift(&d->shadow, drop, drop);
        else
            for (i = 0; i < d->shadow.n; i++) {
                Pt *p = d->shadow.p + i;
                float up = d->y1 - p->y;
                p->x += up * .7;
                p->y = d->y1 - up * .45;
            }
    }
    b[0] = d->x0, b[1] = d->y0, b[2] = d->x1 + a->depth, b[3] = d->y1 + a->depth;
    if (a->shadow) {
        shape_bounds(&d->shadow, s, s + 1, s + 2, s + 3);
        for (i = 0; i < 2; i++) {
            if (s[i] < b[i]) b[i] = s[i];
            if (s[i + 2] > b[i + 2]) b[i + 2] = s[i + 2];
        }
    }
    shift(&d->face, pad - b[0], pad - b[1]);
    shift(&d->edge, pad - b[0], pad - b[1]);
    shift(&d->shadow, pad - b[0], pad - b[1]);
    d->x0 += pad - b[0], d->x1 += pad - b[0];
    d->y0 += pad - b[1], d->y1 += pad - b[1];
    d->w = ceil(b[2] - b[0] + 2 * pad);
    d->h = ceil(b[3] - b[1] + 2 * pad);
}

void drawing_free(Drawing *d)
{
    shape_free(&d->face);
    shape_free(&d->edge);
    shape_free(&d->shadow);
}

/* ---- colours ---- */

static int mix(int a, int b, float t)
{
    int k, c = 0;
    for (k = 0; k < 24; k += 8)
        c |= (int)((a >> k & 255) * (1 - t) + (b >> k & 255) * t + .5) << k;
    return c;
}

static int fill_at(const Art *a, float t) /* 0 at the beginning of the change and 1 at its end */
{
    static const int bow[7] = {0xe8262a, 0xf58220, 0xf2c200, 0x2e9e3f, 0x1f9bd0, 0x2b46b8, 0x8a2fa8};
    int i;
    if (t < 0) t = 0;
    if (t > 1) t = 1;
    if (a->fill == ONE_COLOUR)
        return a->c1;
    if (a->fill != RAINBOW)
        return mix(a->c1, a->c2, t);
    i = (int)(t * 6);
    return i > 5 ? bow[6] : mix(bow[i], bow[i + 1], t * 6 - i);
}

/* ---- on the screen ---- */

typedef struct {
    unsigned char *rgb;
    int stride, colour, bands; /* bands: 0 one colour, 1 downwards, 2 across */
    const Art *a;
    const Drawing *d;
    float sx, sy;
} Ink;

static void row(void *context, int y, int x, int n, const unsigned char *cover)
{
    Ink *k = context;
    unsigned char *p = k->rgb + y * k->stride + 3 * x;
    int i, j, c = k->colour;
    if (k->bands == 1)
        c = fill_at(k->a, ((y + .5) / k->sy - k->d->y0) / (k->d->y1 - k->d->y0));
    for (i = 0; i < n; i++, p += 3) {
        int v = cover[i];
        if (!v)
            continue;
        if (k->bands == 2)
            c = fill_at(k->a, ((x + i + .5) / k->sx - k->d->x0) / (k->d->x1 - k->d->x0));
        for (j = 0; j < 3; j++)
            p[j] += ((c >> (16 - 8 * j) & 255) - p[j]) * v / 255;
    }
}

static void pour(const Shape *s, float dx, float dy, Ink *k, int w, int h)
{
    Shape t;
    int i;
    shape_init(&t);
    shape_add(&t, s, dx, dy);
    for (i = 0; i < t.n; i++)
        t.p[i].x *= k->sx, t.p[i].y *= k->sy;
    shape_fill(&t, 0, w, h, row, k);
    shape_free(&t);
}

void drawing_paint(const Drawing *d, const Art *a, unsigned char *rgb, int w, int h, int stride)
{
    Ink k;
    int i;
    k.rgb = rgb, k.stride = stride, k.a = a, k.d = d, k.bands = 0;
    k.sx = w / d->w, k.sy = h / d->h;
    if (a->shadow) {
        k.colour = a->shadow_colour;
        pour(&d->shadow, 0, 0, &k, w, h);
    }
    for (i = a->depth; i > 0; i--) {
        k.colour = mix(a->side, 0, .35 * i / a->depth);
        pour(&d->face, i, i, &k, w, h);
    }
    k.colour = a->c1;
    k.bands = a->fill == DOWNWARDS ? 1 : a->fill == ONE_COLOUR ? 0 : 2;
    pour(&d->face, 0, 0, &k, w, h);
    k.bands = 0;
    if (a->edge) {
        k.colour = a->edge_colour;
        pour(&d->edge, 0, 0, &k, w, h);
    }
}

/* ---- on paper ---- */

typedef struct {
    char *s;
    int n, room;
} Text;

static void put(Text *t, const char *s)
{
    int n = strlen(s);
    if (t->n + n + 1 > t->room) {
        t->room = 2 * (t->n + n) + 4096;
        t->s = realloc(t->s, t->room);
    }
    strcpy(t->s + t->n, s);
    t->n += n;
}

static void put_path(Text *t, const char *name, const Shape *s)
{
    char b[80];
    int c, i;
    sprintf(b, "/%s { newpath\n", name);
    put(t, b);
    for (c = 0; c < s->contours; c++) {
        int from = s->start[c], to = c + 1 < s->contours ? s->start[c + 1] : s->n;
        for (i = from; i < to; i++) {
            sprintf(b, "%.2f %.2f %s%s", s->p[i].x, s->p[i].y, i == from ? "m" : "l", (i - from) % 6 == 5 ? "\n" : " ");
            put(t, b);
        }
        put(t, "closepath\n");
    }
    put(t, "} def\n");
}

static void put_colour(Text *t, int c)
{
    char b[80];
    sprintf(b, "%.3f %.3f %.3f setrgbcolor ", (c >> 16 & 255) / 255., (c >> 8 & 255) / 255., (c & 255) / 255.);
    put(t, b);
}

char *drawing_eps(const Drawing *d, const Art *a, const char *note)
{
    Text t;
    char b[200];
    int i;
    float w = d->x1 - d->x0, h = d->y1 - d->y0;
    t.s = 0, t.n = t.room = 0;
    sprintf(b, "%%!PS-Adobe-3.0 EPSF-3.0\n%%%%BoundingBox: 0 0 %d %d\n%%%%Creator: HiveWrite\n", (int)d->w, (int)d->h);
    put(&t, b);
    put(&t, note);
    put(&t, "\n%%EndComments\n20 dict begin gsave\n/m { moveto } def /l { lineto } def\n");
    sprintf(b, "0 %d translate 1 -1 scale\n", (int)d->h);
    put(&t, b);
    put_path(&t, "Face", &d->face);
    if (a->shadow) {
        put_path(&t, "Shadow", &d->shadow);
        put_colour(&t, a->shadow_colour);
        put(&t, "Shadow fill\n");
    }
    for (i = a->depth; i > 0; i--) {
        put_colour(&t, mix(a->side, 0, .35 * i / a->depth));
        sprintf(b, "gsave %d %d translate Face fill grestore\n", i, i);
        put(&t, b);
    }
    if (a->fill == ONE_COLOUR) {
        put_colour(&t, a->c1);
        put(&t, "Face fill\n");
    } else {
        put(&t, "gsave Face clip newpath\n");
        for (i = 0; i < BANDS; i++) {
            put_colour(&t, fill_at(a, (i + .5) / BANDS));
            if (a->fill == DOWNWARDS)
                sprintf(b, "%.2f %.2f %.2f %.2f rectfill\n", d->x0, d->y0 + h * i / BANDS, w, h / BANDS + .3);
            else
                sprintf(b, "%.2f %.2f %.2f %.2f rectfill\n", d->x0 + w * i / BANDS, d->y0, w / BANDS + .3, h);
            put(&t, b);
        }
        put(&t, "grestore\n");
    }
    if (a->edge) {
        put_colour(&t, a->edge_colour);
        sprintf(b, "%.2f setlinewidth 1 setlinejoin Face stroke\n", a->edge / 4.);
        put(&t, b);
    }
    put(&t, "grestore end\nshowpage\n%%EOF\n");
    return t.s;
}
