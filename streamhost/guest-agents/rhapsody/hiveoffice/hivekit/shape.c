/* Shapes made of straight lines, and filling them with soft edges. No AppKit here. */
#include "shape.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define FINE 5 /* lines measured in each row of pixels; along a line the measure is exact */

void shape_init(Shape *s)
{
    memset(s, 0, sizeof *s);
}

void shape_free(Shape *s)
{
    free(s->p);
    free(s->start);
    shape_init(s);
}

static void add(Shape *s, float x, float y)
{
    if (s->n == s->room) {
        s->room = s->room ? 2 * s->room : 64;
        s->p = (Pt *)realloc(s->p, s->room * sizeof(Pt));
    }
    s->p[s->n].x = x;
    s->p[s->n++].y = y;
}

void shape_move(Shape *s, float x, float y)
{
    if (s->contours == s->contour_room) {
        s->contour_room = s->contour_room ? 2 * s->contour_room : 16;
        s->start = (int *)realloc(s->start, s->contour_room * sizeof(int));
    }
    s->start[s->contours++] = s->n;
    add(s, x, y);
}

void shape_line(Shape *s, float x, float y)
{
    if (!s->contours)
        shape_move(s, x, y);
    else
        add(s, x, y);
}

void shape_curve(Shape *s, Pt a, Pt b, Pt c, float flat)
{
    Pt o;
    float d1, d2, d;
    int i, n;
    if (!s->n)
        shape_move(s, a.x, a.y);
    o = s->p[s->n - 1];
    d1 = fabs(o.x - 2 * a.x + b.x) + fabs(o.y - 2 * a.y + b.y);
    d2 = fabs(a.x - 2 * b.x + c.x) + fabs(a.y - 2 * b.y + c.y);
    d = d1 > d2 ? d1 : d2;
    n = (int)ceil(sqrt(.75 * d / flat));
    if (n < 1)
        n = 1;
    if (n > 64)
        n = 64;
    for (i = 1; i <= n; i++) {
        float t = (float)i / n, u = 1 - t;
        add(s, u * u * u * o.x + 3 * u * u * t * a.x + 3 * u * t * t * b.x + t * t * t * c.x,
            u * u * u * o.y + 3 * u * u * t * a.y + 3 * u * t * t * b.y + t * t * t * c.y);
    }
}

void shape_add(Shape *s, const Shape *other, float dx, float dy)
{
    int c, i;
    for (c = 0; c < other->contours; c++) {
        int end = c + 1 < other->contours ? other->start[c + 1] : other->n;
        for (i = other->start[c]; i < end; i++)
            if (i == other->start[c])
                shape_move(s, other->p[i].x + dx, other->p[i].y + dy);
            else
                add(s, other->p[i].x + dx, other->p[i].y + dy);
    }
}

void shape_bounds(const Shape *s, float *x0, float *y0, float *x1, float *y1)
{
    int i;
    *x0 = *y0 = *x1 = *y1 = 0;
    for (i = 0; i < s->n; i++) {
        float x = s->p[i].x, y = s->p[i].y;
        if (!i || x < *x0)
            *x0 = x;
        if (!i || x > *x1)
            *x1 = x;
        if (!i || y < *y0)
            *y0 = y;
        if (!i || y > *y1)
            *y1 = y;
    }
}

/* ---- shapes ---- */

/* An arc, turning the same way always, so that overlapping parts of a stroke add up. */
static void circle(Shape *s, float x, float y, float r)
{
    int i, n = 8 + (int)(3 * sqrt(r));
    for (i = 0; i < n; i++) {
        float a = 2 * M_PI * i / n;
        if (i)
            shape_line(s, x + r * cos(a), y + r * sin(a));
        else
            shape_move(s, x + r, y);
    }
}

void shape_stroke(Shape *out, const Pt *p, int n, int closed, float width)
{
    float r = width / 2;
    int i;
    for (i = 0; i < n; i++) {
        const Pt *a = &p[i], *b = &p[(i + 1) % n];
        float dx = b->x - a->x, dy = b->y - a->y, len = sqrt(dx * dx + dy * dy);
        if (width > 1.5 || n == 1)
            circle(out, a->x, a->y, r);
        if (len < 1e-4 || (i == n - 1 && !closed))
            continue;
        dx *= r / len;
        dy *= r / len;
        shape_move(out, a->x + dy, a->y - dx);
        shape_line(out, b->x + dy, b->y - dx);
        shape_line(out, b->x - dy, b->y + dx);
        shape_line(out, a->x - dy, a->y + dx);
    }
}

void shape_rect(Shape *s, float x, float y, float w, float h)
{
    shape_move(s, x, y);
    shape_line(s, x + w, y);
    shape_line(s, x + w, y + h);
    shape_line(s, x, y + h);
}

static void corner(Shape *s, float cx, float cy, float rx, float ry, int quarter, int first)
{
    int i, n = 4 + (int)(2 * sqrt(rx > ry ? rx : ry));
    for (i = 0; i <= n; i++) {
        float a = M_PI / 2 * (quarter + (float)i / n);
        if (first && !i)
            shape_move(s, cx + rx * cos(a), cy + ry * sin(a));
        else
            shape_line(s, cx + rx * cos(a), cy + ry * sin(a));
    }
}

void shape_round_rect(Shape *s, float x, float y, float w, float h, float r)
{
    if (r > w / 2)
        r = w / 2;
    if (r > h / 2)
        r = h / 2;
    corner(s, x + w - r, y + h - r, r, r, 0, 1);
    corner(s, x + r, y + h - r, r, r, 1, 0);
    corner(s, x + r, y + r, r, r, 2, 0);
    corner(s, x + w - r, y + r, r, r, 3, 0);
}

void shape_ellipse(Shape *s, float x, float y, float w, float h)
{
    int q;
    for (q = 0; q < 4; q++)
        corner(s, x + w / 2, y + h / 2, w / 2, h / 2, q, !q);
}

/* ---- filling ---- */

typedef struct {
    float x0, y0, x1, y1; /* y0 < y1 */
    int dir;
} Edge;

typedef struct {
    float x;
    int dir;
} Cross;

static int by_top(const void *a, const void *b)
{
    float d = ((const Edge *)a)->y0 - ((const Edge *)b)->y0;
    return d < 0 ? -1 : d > 0;
}

/* Adds the part of a row from a to b, each pixel by how much of it is covered. */
static void cover_span(float *row, int width, float a, float b, int *lo, int *hi)
{
    int i, j, k;
    if (a < 0)
        a = 0;
    if (b > width)
        b = width;
    if (b <= a)
        return;
    i = (int)a;
    j = (int)b;
    if (i < *lo)
        *lo = i;
    if (j + 1 > *hi)
        *hi = j + 1;
    if (i == j) {
        row[i] += b - a;
        return;
    }
    row[i] += i + 1 - a;
    for (k = i + 1; k < j; k++)
        row[k] += 1;
    row[j] += b - j; /* row has one place more than the width */
}

void shape_fill(const Shape *s, int even_odd, int width, int height, ShapeRow row, void *context)
{
    Edge *edge = (Edge *)malloc((s->n + 1) * sizeof(Edge));
    Edge **live = (Edge **)malloc((s->n + 1) * sizeof(Edge *));
    Cross *cross = (Cross *)malloc((s->n + 1) * sizeof(Cross));
    float *sum = (float *)calloc(width + 2, sizeof(float));
    unsigned char *cover = (unsigned char *)malloc(width + 2);
    int edges = 0, lives = 0, next = 0, c, i, j, y, f;
    for (c = 0; c < s->contours; c++) {
        int from = s->start[c], end = c + 1 < s->contours ? s->start[c + 1] : s->n;
        for (i = from; i < end; i++) {
            const Pt *a = &s->p[i], *b = &s->p[i + 1 < end ? i + 1 : from];
            Edge *e = &edge[edges];
            if (a->y == b->y || (a->y < 0 && b->y < 0) || (a->y >= height && b->y >= height))
                continue;
            e->dir = a->y < b->y ? 1 : -1;
            if (e->dir < 0) {
                const Pt *t = a;
                a = b;
                b = t;
            }
            e->x0 = a->x;
            e->y0 = a->y;
            e->x1 = b->x;
            e->y1 = b->y;
            edges++;
        }
    }
    qsort(edge, edges, sizeof(Edge), by_top);
    y = edges ? (int)floor(edge[0].y0) : height;
    if (y < 0)
        y = 0;
    for (; y < height && (lives || next < edges); y++) {
        int lo = width, hi = 0;
        if (!lives && edge[next].y0 >= y + 1) {
            y = (int)edge[next].y0;
            if (y >= height)
                break;
        }
        while (next < edges && edge[next].y0 < y + 1)
            live[lives++] = &edge[next++];
        for (f = 0; f < FINE; f++) {
            float at = y + (f + .5) / FINE, from = 0;
            int n = 0, wind = 0;
            for (i = 0; i < lives; i++) {
                Edge *e = live[i];
                Cross x;
                if (at < e->y0 || at >= e->y1)
                    continue;
                x.x = e->x0 + (e->x1 - e->x0) * (at - e->y0) / (e->y1 - e->y0);
                x.dir = e->dir;
                for (j = n++; j > 0 && cross[j - 1].x > x.x; j--)
                    cross[j] = cross[j - 1];
                cross[j] = x;
            }
            for (i = 0; i < n; i++) {
                int was = even_odd ? wind & 1 : wind, now;
                wind += cross[i].dir;
                now = even_odd ? wind & 1 : wind;
                if (!was && now)
                    from = cross[i].x;
                else if (was && !now)
                    cover_span(sum, width, from, cross[i].x, &lo, &hi);
            }
        }
        for (i = j = 0; i < lives; i++)
            if (live[i]->y1 > y + 1)
                live[j++] = live[i];
        lives = j;
        if (hi > lo) {
            for (i = lo; i < hi; i++) {
                int v = (int)(sum[i] * 255 / FINE + .5);
                cover[i] = v > 255 ? 255 : v;
                sum[i] = 0;
            }
            sum[width] = 0;
            if (hi > width)
                hi = width;
            if (hi > lo)
                row(context, y, lo, hi - lo, cover + lo);
        }
    }
    free(edge);
    free(live);
    free(cross);
    free(sum);
    free(cover);
}

/* ---- boxes ---- */

void box_clear(Box *b)
{
    b->x0 = b->y0 = 1 << 30;
    b->x1 = b->y1 = -(1 << 30);
}

void box_add(Box *b, int x0, int y0, int x1, int y1)
{
    if (x1 <= x0 || y1 <= y0)
        return;
    if (x0 < b->x0)
        b->x0 = x0;
    if (y0 < b->y0)
        b->y0 = y0;
    if (x1 > b->x1)
        b->x1 = x1;
    if (y1 > b->y1)
        b->y1 = y1;
}

void box_clip(Box *b, int w, int h)
{
    if (b->x0 < 0)
        b->x0 = 0;
    if (b->y0 < 0)
        b->y0 = 0;
    if (b->x1 > w)
        b->x1 = w;
    if (b->y1 > h)
        b->y1 = h;
}
