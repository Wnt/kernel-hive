/* The picture and what can be done to it. No AppKit here. */
#include "paint.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define NEAR 28 /* the bucket takes two colours for one when no part of them differs more */

Pic *pic_new(int w, int h, int colour)
{
    Pic *p = (Pic *)malloc(sizeof(Pic));
    int i;
    p->w = w;
    p->h = h;
    p->p = (unsigned char *)malloc(w * h * 3 + 1);
    for (i = 0; i < w; i++) {
        p->p[3 * i] = colour >> 16;
        p->p[3 * i + 1] = colour >> 8;
        p->p[3 * i + 2] = colour;
    }
    for (i = 1; i < h; i++)
        memcpy(p->p + 3 * w * i, p->p, 3 * w);
    return p;
}

void pic_free(Pic *p)
{
    if (p) {
        free(p->p);
        free(p);
    }
}

void pic_put(Pic *p, const Pic *from, int x, int y)
{
    int j, x0 = x < 0 ? -x : 0, x1 = x + from->w > p->w ? p->w - x : from->w;
    if (x1 <= x0)
        return;
    for (j = 0; j < from->h; j++)
        if (y + j >= 0 && y + j < p->h)
            memcpy(p->p + 3 * ((y + j) * p->w + x + x0), from->p + 3 * (j * from->w + x0), 3 * (x1 - x0));
}

Pic *pic_part(const Pic *p, int x, int y, int w, int h, int outside)
{
    Pic *o = pic_new(w, h, outside);
    pic_put(o, p, -x, -y);
    return o;
}

int pic_at(const Pic *p, int x, int y)
{
    const unsigned char *c = p->p + 3 * (y * p->w + x);
    return x < 0 || y < 0 || x >= p->w || y >= p->h ? 0xffffff : c[0] << 16 | c[1] << 8 | c[2];
}

void pic_lay(Pic *p, const Pic *from, const unsigned char *mask, int x, int y, int clear)
{
    int i, j;
    for (j = 0; j < from->h; j++) {
        const unsigned char *s = from->p + 3 * j * from->w;
        unsigned char *d = p->p + 3 * ((y + j) * p->w + x);
        if (y + j < 0 || y + j >= p->h)
            continue;
        for (i = 0; i < from->w; i++, s += 3, d += 3) {
            if (x + i < 0 || x + i >= p->w || (mask && !mask[j * from->w + i]) ||
                (s[0] << 16 | s[1] << 8 | s[2]) == clear)
                continue;
            d[0] = s[0];
            d[1] = s[1];
            d[2] = s[2];
        }
    }
}

/* ---- turned, mirrored, of another size ---- */

/* Where the pixel x, y of the new picture comes from. */
static void source(int w, int h, int degrees, int mirror, int upside_down, int *x, int *y)
{
    int a = *x, b = *y;
    if (degrees == 90) {
        *x = b;
        *y = h - 1 - a;
    } else if (degrees == 180) {
        *x = w - 1 - a;
        *y = h - 1 - b;
    } else if (degrees == 270) {
        *x = w - 1 - b;
        *y = a;
    }
    if (mirror)
        *x = w - 1 - *x;
    if (upside_down)
        *y = h - 1 - *y;
}

static Pic *changed(const Pic *p, int degrees, int mirror, int upside_down)
{
    int side = degrees % 180, w = side ? p->h : p->w, h = side ? p->w : p->h, x, y;
    Pic *o = pic_new(w, h, 0);
    unsigned char *d = o->p;
    for (y = 0; y < h; y++)
        for (x = 0; x < w; x++, d += 3) {
            int a = x, b = y;
            source(p->w, p->h, degrees, mirror, upside_down, &a, &b);
            memcpy(d, p->p + 3 * (b * p->w + a), 3);
        }
    return o;
}

Pic *pic_turned(const Pic *p, int degrees)
{
    return changed(p, degrees, 0, 0);
}

Pic *pic_mirrored(const Pic *p, int upside_down)
{
    return changed(p, 0, !upside_down, upside_down);
}

unsigned char *mask_changed(const unsigned char *m, int w, int h, int degrees, int mirror, int upside_down)
{
    int side = degrees % 180, nw = side ? h : w, nh = side ? w : h, x, y;
    unsigned char *o;
    if (!m)
        return 0;
    o = (unsigned char *)malloc(nw * nh + 1);
    for (y = 0; y < nh; y++)
        for (x = 0; x < nw; x++) {
            int a = x, b = y;
            source(w, h, degrees, mirror, upside_down, &a, &b);
            o[y * nw + x] = m[b * w + a];
        }
    return o;
}

unsigned char *mask_sized(const unsigned char *m, int w, int h, int to_w, int to_h)
{
    unsigned char *o;
    int x, y;
    if (!m)
        return 0;
    o = (unsigned char *)malloc(to_w * to_h + 1);
    for (y = 0; y < to_h; y++)
        for (x = 0; x < to_w; x++)
            o[y * to_w + x] = m[y * h / to_h * w + x * w / to_w];
    return o;
}

/* For each new place: the first old one, how many, and how much of each (of 256 together). */
static void weights(int from, int to, int *first, int *count, int *w, int room)
{
    int i, k;
    double step = (double)from / to, reach = step > 1 ? step : 1;
    for (i = 0; i < to; i++) {
        double middle = (i + .5) * step - .5, sum = 0;
        int a = (int)ceil(middle - reach + 1e-9), n = 0, left = 256;
        double v[1024];
        for (k = a; k < middle + reach && n < room && n < 1024; k++) {
            v[n] = 1 - fabs(k - middle) / reach;
            sum += v[n++];
        }
        first[i] = a;
        count[i] = n;
        for (k = 0; k < n; k++) {
            w[i * room + k] = k == n - 1 ? left : (int)(v[k] / sum * 256 + .5);
            left -= w[i * room + k];
        }
    }
}

static int within(int v, int n)
{
    return v < 0 ? 0 : v >= n ? n - 1 : v;
}

Pic *pic_sized(const Pic *p, int w, int h, int smooth)
{
    Pic *o = pic_new(w, h, 0), *mid;
    int x, y, c, k, room, *first, *count, *weight;
    if (!smooth) {
        for (y = 0; y < h; y++)
            for (x = 0; x < w; x++)
                memcpy(o->p + 3 * (y * w + x), p->p + 3 * (y * p->h / h * p->w + x * p->w / w), 3);
        return o;
    }
    room = 4 + 2 * (p->w / w > p->h / h ? p->w / w : p->h / h);
    k = w > h ? w : h;
    first = (int *)malloc(k * sizeof(int));
    count = (int *)malloc(k * sizeof(int));
    weight = (int *)malloc(k * room * sizeof(int));
    weights(p->w, w, first, count, weight, room);
    mid = pic_new(w, p->h, 0);
    for (y = 0; y < p->h; y++)
        for (x = 0; x < w; x++)
            for (c = 0; c < 3; c++) {
                int sum = 128;
                for (k = 0; k < count[x]; k++)
                    sum += weight[x * room + k] * p->p[3 * (y * p->w + within(first[x] + k, p->w)) + c];
                mid->p[3 * (y * w + x) + c] = sum < 0 ? 0 : sum >> 8 > 255 ? 255 : sum >> 8;
            }
    weights(p->h, h, first, count, weight, room);
    for (y = 0; y < h; y++)
        for (x = 0; x < w; x++)
            for (c = 0; c < 3; c++) {
                int sum = 128;
                for (k = 0; k < count[y]; k++)
                    sum += weight[y * room + k] * mid->p[3 * (within(first[y] + k, p->h) * w + x) + c];
                o->p[3 * (y * w + x) + c] = sum < 0 ? 0 : sum >> 8 > 255 ? 255 : sum >> 8;
            }
    pic_free(mid);
    free(first);
    free(count);
    free(weight);
    return o;
}

void pic_effect(Pic *p, Effect e)
{
    int i, n = p->w * p->h * 3, x, y, c, dx, dy;
    unsigned char *q = p->p;
    switch (e) {
    case INVERT:
        for (i = 0; i < n; i++)
            q[i] = 255 - q[i];
        break;
    case GREY:
        for (i = 0; i < n; i += 3)
            q[i] = q[i + 1] = q[i + 2] = (77 * q[i] + 150 * q[i + 1] + 29 * q[i + 2]) >> 8;
        break;
    case LIGHTER:
        for (i = 0; i < n; i++)
            q[i] += (255 - q[i]) / 6;
        break;
    case DARKER:
        for (i = 0; i < n; i++)
            q[i] -= q[i] / 7;
        break;
    default: {
        Pic *old = pic_part(p, 0, 0, p->w, p->h, 0);
        for (y = 0; y < p->h; y++)
            for (x = 0; x < p->w; x++)
                for (c = 0; c < 3; c++) {
                    int sum = 0, was = old->p[3 * (y * p->w + x) + c], v;
                    for (dy = -1; dy < 2; dy++)
                        for (dx = -1; dx < 2; dx++)
                            sum += (dx ? 1 : 2) * (dy ? 1 : 2) *
                                   old->p[3 * (within(y + dy, p->h) * p->w + within(x + dx, p->w)) + c];
                    v = e == SOFTEN ? (sum + 8) / 16 : was + (was - sum / 16);
                    q[3 * (y * p->w + x) + c] = v < 0 ? 0 : v > 255 ? 255 : v;
                }
        pic_free(old);
    }
    }
}

void pic_view(const Pic *p, int zoom, int x, int y, int w, int h, int grid, unsigned char *out)
{
    int i, j, lines = grid && zoom >= 4;
    for (j = 0; j < h; j++) {
        int sy = (y + j) / zoom;
        unsigned char *o = out + 3 * j * w;
        const unsigned char *s = p->p + 3 * sy * p->w;
        if (sy >= p->h) {
            memset(o, 0x93, 3 * w);
            continue;
        }
        if (j && (y + j) % zoom && !(lines && ((y + j) % zoom == zoom - 1 || (y + j) % zoom == 0))) {
            memcpy(o, o - 3 * w, 3 * w); /* the row above shows the same pixels */
            continue;
        }
        for (i = 0; i < w; i++, o += 3) {
            int sx = (x + i) / zoom;
            if (sx >= p->w)
                o[0] = o[1] = o[2] = 0x93;
            else if (lines && ((x + i) % zoom == zoom - 1 || (y + j) % zoom == zoom - 1))
                o[0] = o[1] = o[2] = 0xb4;
            else
                memcpy(o, s + 3 * sx, 3);
        }
    }
}

/* ---- painting ---- */

void paint_begin(Paint *t, Pic *p)
{
    t->pic = p;
    t->before = pic_part(p, 0, 0, p->w, p->h, 0);
    t->cover = (unsigned char *)calloc(p->w * p->h + 1, 1);
    box_clear(&t->touched);
    box_clear(&t->fresh);
}

void paint_end(Paint *t)
{
    pic_free(t->before);
    free(t->cover);
    t->before = 0;
    t->cover = 0;
}

static void touch(Paint *t, int x0, int y0, int x1, int y1)
{
    box_add(&t->touched, x0, y0, x1, y1);
    box_add(&t->fresh, x0, y0, x1, y1);
}

void paint_back(Paint *t)
{
    Box b = t->touched;
    int y;
    if (b.x1 <= b.x0)
        return;
    for (y = b.y0; y < b.y1; y++) {
        int at = y * t->pic->w + b.x0;
        memcpy(t->pic->p + 3 * at, t->before->p + 3 * at, 3 * (b.x1 - b.x0));
        memset(t->cover + at, 0, b.x1 - b.x0);
    }
    box_add(&t->fresh, b.x0, b.y0, b.x1, b.y1);
    box_clear(&t->touched);
}

typedef struct {
    Paint *t;
    int c[3], soft;
} Brush;

static void paint_row(void *context, int y, int x, int n, const unsigned char *cover)
{
    Brush *b = (Brush *)context;
    Paint *t = b->t;
    int at = y * t->pic->w + x, i, k;
    for (i = 0; i < n; i++, at++) {
        int v = b->soft ? cover[i] : cover[i] >= 128 ? 255 : 0;
        unsigned char *d = t->pic->p + 3 * at, *s = t->before->p + 3 * at;
        if (v <= t->cover[at])
            continue;
        t->cover[at] = v;
        for (k = 0; k < 3; k++)
            d[k] = (s[k] * (255 - v) + b->c[k] * v + 127) / 255;
    }
    touch(t, x, y, x + n, y + 1);
}

void paint_shape(Paint *t, const Shape *s, int even_odd, int colour, int soft)
{
    Brush b;
    b.t = t;
    b.c[0] = colour >> 16;
    b.c[1] = colour >> 8 & 255;
    b.c[2] = colour & 255;
    b.soft = soft;
    shape_fill(s, even_odd, t->pic->w, t->pic->h, paint_row, &b);
}

void paint_spray(Paint *t, float x, float y, float radius, int drops, int colour)
{
    while (drops-- > 0) {
        float a = rand() % 6283 / 1000.0, r = radius * sqrt(rand() % 10000 / 10000.0);
        int px = (int)floor(x + r * cos(a)), py = (int)floor(y + r * sin(a));
        unsigned char *d = t->pic->p + 3 * (py * t->pic->w + px);
        if (px < 0 || py < 0 || px >= t->pic->w || py >= t->pic->h)
            continue;
        d[0] = colour >> 16;
        d[1] = colour >> 8;
        d[2] = colour;
        touch(t, px, py, px + 1, py + 1);
    }
}

static int apart(const unsigned char *a, const unsigned char *b)
{
    int k, d = 0;
    for (k = 0; k < 3; k++)
        d = abs(a[k] - b[k]) > d ? abs(a[k] - b[k]) : d;
    return d;
}

/* Fills everything of nearly the same colour around x, y. The soft edge of a line beside it is a mixture
   of the line's colour and the old one: there the old part is changed for the new colour. */
void paint_bucket(Paint *t, int x, int y, int colour, int soft)
{
    int w = t->pic->w, h = t->pic->h, n = 0, room = 1024, i, k, dx, dy, near = soft ? NEAR : 0;
    int *stack;
    unsigned char *in, *p = t->pic->p, old[3], new[3];
    Box b;
    if (x < 0 || y < 0 || x >= w || y >= h)
        return;
    memcpy(old, p + 3 * (y * w + x), 3);
    new[0] = colour >> 16;
    new[1] = colour >> 8;
    new[2] = colour;
    in = (unsigned char *)calloc(w * h + 1, 1);
    stack = (int *)malloc(room * sizeof(int));
    box_clear(&b);
    stack[n++] = y * w + x;
#define SAME(at) (!in[at] && apart(p + 3 * (at), old) <= near)
    while (n) {
        int at = stack[--n], row = at / w, from = at % w, to = from;
        if (in[at])
            continue;
        while (from > 0 && SAME(row * w + from - 1))
            from--;
        while (to < w - 1 && SAME(row * w + to + 1))
            to++;
        memset(in + row * w + from, 1, to - from + 1);
        box_add(&b, from, row, to + 1, row + 1);
        for (k = -1; k < 2; k += 2) {
            int r = row + k, open = 0;
            if (r < 0 || r >= h)
                continue;
            for (i = from; i <= to; i++) {
                int s = SAME(r * w + i);
                if (s && !open) {
                    if (n == room)
                        stack = (int *)realloc(stack, (room *= 2) * sizeof(int));
                    stack[n++] = r * w + i;
                }
                open = s;
            }
        }
    }
    free(stack);
    b.x0--;
    b.y0--;
    b.x1++;
    b.y1++;
    box_clip(&b, w, h);
    for (y = b.y0; y < b.y1; y++)
        for (x = b.x0; x < b.x1; x++) {
            int at = y * w + x, beside = 0, far = 0, d;
            unsigned char *line = 0;
            if (in[at]) {
                memcpy(p + 3 * at, new, 3);
                continue;
            }
            if (!soft)
                continue;
            for (dy = -1; dy < 2; dy++)
                for (dx = -1; dx < 2; dx++) {
                    int q = (y + dy) * w + x + dx;
                    if (x + dx < 0 || y + dy < 0 || x + dx >= w || y + dy >= h)
                        continue;
                    if (in[q])
                        beside = 1;
                    else if ((d = apart(t->before->p + 3 * q, old)) > far) {
                        far = d;
                        line = t->before->p + 3 * q;
                    }
                }
            d = apart(t->before->p + 3 * at, old);
            if (beside && line && d < far)
                for (k = 0; k < 3; k++) {
                    int v = p[3 * at + k] + (new[k] - old[k]) * (far - d) / far;
                    p[3 * at + k] = v < 0 ? 0 : v > 255 ? 255 : v;
                }
        }
    free(in);
    touch(t, b.x0, b.y0, b.x1, b.y1);
}

/* ---- figures ---- */

void figure(Shape *s, Figure f, float x0, float y0, float x1, float y1)
{
    static const float triangle[] = {.5, 0, 1, 1, 0, 1, -1};
    static const float diamond[] = {.5, 0, 1, .5, .5, 1, 0, .5, -1};
    static const float arrow[] = {0, .28, .55, .28, .55, 0, 1, .5, .55, 1, .55, .72, 0, .72, -1};
    const float *p = f == TRIANGLE ? triangle : f == DIAMOND ? diamond : arrow;
    float x = x0 < x1 ? x0 : x1, y = y0 < y1 ? y0 : y1, w = fabs(x1 - x0), h = fabs(y1 - y0);
    int i;
    Pt a, b, c;
#define X(u) (x0 + (x1 - x0) * (u))
#define Y(v) (y0 + (y1 - y0) * (v))
#define TO(v, p, q) (v.x = X(p), v.y = Y(q))
    switch (f) {
    case RECT:
        shape_rect(s, x, y, w, h);
        break;
    case ROUNDED:
        shape_round_rect(s, x, y, w, h, (w < h ? w : h) / 5 + 2);
        break;
    case ELLIPSE:
        shape_ellipse(s, x, y, w, h);
        break;
    case STAR:
        for (i = 0; i < 10; i++) {
            float r = i & 1 ? .382 : 1, t = M_PI * i / 5, u = .5 + r * sin(t) / 1.902, v = (1 - r * cos(t)) / 1.809;
            if (i)
                shape_line(s, X(u), Y(v));
            else
                shape_move(s, X(u), Y(v));
        }
        break;
    case HEART:
        shape_move(s, X(.5), Y(.27));
        TO(a, .45, .08), TO(b, .3, 0), TO(c, .22, 0), shape_curve(s, a, b, c, .1);
        TO(a, .06, 0), TO(b, 0, .16), TO(c, 0, .3), shape_curve(s, a, b, c, .1);
        TO(a, 0, .58), TO(b, .32, .76), TO(c, .5, 1), shape_curve(s, a, b, c, .1);
        TO(a, .68, .76), TO(b, 1, .58), TO(c, 1, .3), shape_curve(s, a, b, c, .1);
        TO(a, 1, .16), TO(b, .94, 0), TO(c, .78, 0), shape_curve(s, a, b, c, .1);
        TO(a, .7, 0), TO(b, .55, .08), TO(c, .5, .27), shape_curve(s, a, b, c, .1);
        break;
    case BUBBLE:
        for (i = 0; i <= 40; i++) { /* a round bubble with a gap where its tail begins */
            float t = M_PI * (.62 + 1.86 * i / 40), u = .5 + .5 * cos(t), v = .4 + .4 * sin(t);
            if (i)
                shape_line(s, X(u), Y(v));
            else
                shape_move(s, X(u), Y(v));
        }
        shape_line(s, X(.2), Y(1));
        break;
    default:
        for (i = 0; p[i] >= 0; i += 2)
            if (i)
                shape_line(s, X(p[i]), Y(p[i + 1]));
            else
                shape_move(s, X(p[i]), Y(p[i + 1]));
    }
}
