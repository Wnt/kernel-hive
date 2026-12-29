/* Cinepak key frames. See cinepak.h.
 *
 * A frame is cut into horizontal strips. Each strip has two tables of up to 256 codes;
 * a code is four brightness values (a 2x2 square) and one colour. A 4x4 block is either
 * one code drawn double size (V1) or four codes (V4). */
#include "cinepak.h"
#include <stdlib.h>
#include <string.h>

#define CODES 256
#define DIM 6 /* Y Y Y Y U V */
#define STRIPS 2

static int be16(const unsigned char *p)
{
    return p[0] << 8 | p[1];
}

static unsigned char *put16(unsigned char *p, int v)
{
    p[0] = (unsigned char)(v >> 8);
    p[1] = (unsigned char)v;
    return p + 2;
}

static unsigned char clamp(int v)
{
    return (unsigned char)(v < 0 ? 0 : v > 255 ? 255 : v);
}

/* ---- decoder ---- */

typedef unsigned char Code[12]; /* four RGB pixels */

static void read_codes(const unsigned char *p, const unsigned char *end, Code *book, int gray)
{
    int i, k, size = gray ? 4 : 6;
    for (i = 0; i < CODES && p + size <= end; i++, p += size) {
        int u = gray ? 0 : (signed char)p[4], v = gray ? 0 : (signed char)p[5];
        for (k = 0; k < 4; k++) {
            book[i][k * 3] = clamp(p[k] + 2 * v);
            book[i][k * 3 + 1] = clamp(p[k] - u / 2 - v);
            book[i][k * 3 + 2] = clamp(p[k] + 2 * u);
        }
    }
}

static void put_pair(unsigned char *d, const unsigned char *c)
{
    d[0] = d[3] = c[0];
    d[1] = d[4] = c[1];
    d[2] = d[5] = c[2];
    d[6] = d[9] = c[3];
    d[7] = d[10] = c[4];
    d[8] = d[11] = c[5];
}

static void put_code(unsigned char *d, int row, const unsigned char *c)
{
    memcpy(d, c, 6);
    memcpy(d + row, c + 6, 6);
}

static int decode_blocks(const unsigned char *p, const unsigned char *end, int id, Code *v1, Code *v4,
                         unsigned char *rgb, int w, int y0, int y1)
{
    int x, y, row = w * 3, left = 0;
    unsigned int flags = 0;
    for (y = y0; y < y1; y += 4) {
        for (x = 0; x < w; x += 4) {
            unsigned char *d = rgb + y * row + x * 3;
            if (id == 0x3000 && !left--) {
                if (p + 4 > end)
                    return -1;
                flags = (unsigned int)be16(p) << 16 | (unsigned int)be16(p + 2);
                p += 4;
                left = 31;
            }
            if (id == 0x3000 && (flags & 0x80000000u)) {
                if (p + 4 > end)
                    return -1;
                put_code(d, row, v4[p[0]]);
                put_code(d + 6, row, v4[p[1]]);
                put_code(d + 2 * row, row, v4[p[2]]);
                put_code(d + 2 * row + 6, row, v4[p[3]]);
                p += 4;
            } else {
                const unsigned char *c;
                if (p >= end)
                    return -1;
                c = v1[*p++];
                put_pair(d, c);
                memcpy(d + row, d, 12);
                put_pair(d + 2 * row, c + 6);
                memcpy(d + 3 * row, d + 2 * row, 12);
            }
            flags <<= 1;
        }
    }
    return 0;
}

int cvid_decode(const unsigned char *data, int len, unsigned char *rgb, int w, int h)
{
    static Code v1[CODES], v4[CODES];
    const unsigned char *p = data + 10, *end = data + len;
    int s, strips, top = 0;
    if (len < 10)
        return -1;
    strips = be16(data + 8);
    for (s = 0; s < strips; s++) {
        const unsigned char *send, *q;
        int y0, y1;
        if (p + 12 > end)
            return -1;
        send = p + be16(p + 2);
        y0 = be16(p + 4);
        y1 = be16(p + 8);
        if (!y0) { /* most encoders write the height only */
            y0 = top;
            y1 += top;
        }
        if (send > end || send < p + 12 || y1 > h || y0 >= y1 || (y0 & 3) || (y1 & 3))
            return -1;
        for (q = p + 12; q + 4 <= send;) {
            int id = be16(q), size = be16(q + 2);
            const unsigned char *cend = q + size;
            if (size < 4 || cend > send)
                return -1;
            if (id == 0x2000 || id == 0x2400)
                read_codes(q + 4, cend, v4, id == 0x2400);
            else if (id == 0x2200 || id == 0x2600)
                read_codes(q + 4, cend, v1, id == 0x2600);
            else if (id == 0x3000 || id == 0x3200) {
                if (decode_blocks(q + 4, cend, id, v1, v4, rgb, w, y0, y1))
                    return -1;
            } else
                return -1; /* a difference frame: not supported */
            q = cend;
        }
        top = y1;
        p = send;
    }
    return 0;
}

/* ---- encoder ---- */

typedef short Vec[DIM];

typedef struct {
    int first, count, axis;
    double spread;
} Box;

static int sort_axis;

static int by_axis(const void *a, const void *b)
{
    return ((const short *)a)[sort_axis] - ((const short *)b)[sort_axis];
}

static void measure(const Vec *v, Box *b)
{
    int i, k;
    b->spread = 0;
    b->axis = 0;
    for (k = 0; k < DIM; k++) {
        double sum = 0, sq = 0, var;
        for (i = b->first; i < b->first + b->count; i++) {
            sum += v[i][k];
            sq += (double)v[i][k] * v[i][k];
        }
        var = b->count ? sq - sum * sum / b->count : 0;
        if (var > b->spread) {
            b->spread = var;
            b->axis = k;
        }
    }
}

static int nearest(const Vec book, const Vec *codes, int n)
{
    int i, best = 0;
    long bd = 0x7fffffffL;
    for (i = 0; i < n; i++) {
        const short *c = codes[i];
        int d0 = c[0] - book[0], d1 = c[1] - book[1], d2 = c[2] - book[2], d3 = c[3] - book[3];
        long d = (long)d0 * d0 + d1 * d1;
        if (d >= bd)
            continue;
        d += d2 * d2 + d3 * d3;
        d0 = c[4] - book[4];
        d1 = c[5] - book[5];
        d += 3 * (d0 * d0 + d1 * d1);
        if (d < bd) {
            bd = d;
            best = i;
        }
    }
    return best;
}

/* Median cut to start with, then one round of moving each code to the middle of its users. */
static int make_book(const Vec *src, int n, Vec *book)
{
    static Box box[CODES];
    static long sum[CODES][DIM + 1];
    Vec *v;
    int i, k, boxes = 1;
    if (!n)
        return 0;
    v = (Vec *)malloc(n * sizeof(Vec));
    memcpy(v, src, n * sizeof(Vec));
    box[0].first = 0;
    box[0].count = n;
    measure(v, &box[0]);
    while (boxes < CODES) {
        int big = 0, half;
        double mean = 0;
        for (i = 1; i < boxes; i++)
            if (box[i].spread > box[big].spread)
                big = i;
        if (box[big].spread < 1)
            break;
        sort_axis = box[big].axis;
        qsort(v + box[big].first, box[big].count, sizeof(Vec), by_axis);
        for (i = 0; i < box[big].count; i++)
            mean += v[box[big].first + i][sort_axis];
        mean /= box[big].count;
        for (half = 1; half < box[big].count - 1 && v[box[big].first + half][sort_axis] <= mean; half++)
            ;
        box[boxes].first = box[big].first + half;
        box[boxes].count = box[big].count - half;
        box[big].count = half;
        measure(v, &box[big]);
        measure(v, &box[boxes]);
        boxes++;
    }
    for (i = 0; i < boxes; i++)
        for (k = 0; k < DIM; k++) {
            long s = 0;
            int j;
            for (j = 0; j < box[i].count; j++)
                s += v[box[i].first + j][k];
            book[i][k] = (short)(s / box[i].count);
        }
    memset(sum, 0, sizeof sum);
    for (i = 0; i < n; i++) {
        int c = nearest(src[i], (const Vec *)book, boxes);
        for (k = 0; k < DIM; k++)
            sum[c][k] += src[i][k];
        sum[c][DIM]++;
    }
    for (i = 0; i < boxes; i++)
        for (k = 0; k < DIM; k++)
            if (sum[i][DIM])
                book[i][k] = (short)(sum[i][k] / sum[i][DIM]);
    free(v);
    return boxes;
}

static unsigned char *write_book(unsigned char *p, int id, const Vec *book, int n)
{
    int i, k;
    p = put16(p, id);
    p = put16(p, 4 + n * DIM);
    for (i = 0; i < n; i++)
        for (k = 0; k < DIM; k++)
            *p++ = (unsigned char)book[i][k];
    return p;
}

/* The 2x2 square at rgb as a code. step 2: each value is the mean of 2x2 pixels (V1). */
static void take(const unsigned char *rgb, int row, int step, Vec out)
{
    int k, u = 0, v = 0;
    for (k = 0; k < 4; k++) {
        const unsigned char *s = rgb + (k >> 1) * step * row + (k & 1) * step * 3;
        int r = s[0], g = s[1], b = s[2], y;
        if (step == 2) {
            r = (r + s[3] + s[row] + s[row + 3] + 2) >> 2;
            g = (g + s[4] + s[row + 1] + s[row + 4] + 2) >> 2;
            b = (b + s[5] + s[row + 2] + s[row + 5] + 2) >> 2;
        }
        y = (2 * r + 4 * g + b + 3) / 7;
        out[k] = (short)y;
        u += b - y;
        v += r - y;
    }
    out[4] = (short)((u + (u < 0 ? -4 : 4)) / 8);
    out[5] = (short)((v + (v < 0 ? -4 : 4)) / 8);
}

/* What drawing this block as V1 loses, compared with the block itself. */
static long v1_loss(const unsigned char *rgb, int row, const Vec c)
{
    long loss = 0;
    int x, y;
    for (y = 0; y < 4; y++)
        for (x = 0; x < 4; x++) {
            const unsigned char *s = rgb + y * row + x * 3;
            int d = (2 * s[0] + 4 * s[1] + s[2] + 3) / 7 - c[(y >> 1) * 2 + (x >> 1)];
            loss += d * d;
        }
    return loss;
}

int cvid_bound(int w, int h)
{
    return 10 + STRIPS * (12 + 3 * 4 + 2 * CODES * DIM) + w * h / 16 * 5 + 64;
}

int cvid_encode(const unsigned char *rgb, int w, int h, int detail, unsigned char *out)
{
    int row = w * 3, max = (w / 4) * (h / 4), s, y0 = 0, len;
    Vec *a1 = (Vec *)malloc(max * sizeof(Vec)), *a4 = (Vec *)malloc(max * 4 * sizeof(Vec));
    unsigned char *kind = (unsigned char *)malloc(max), *p = out + 10;
    static Vec b1[CODES], b4[CODES];
    for (s = 0; s < STRIPS; s++) {
        int y1 = s == STRIPS - 1 ? h : (h / STRIPS) & ~3, x, y, i, n = 0, n1 = 0, n4 = 0, c1, c4;
        unsigned char *strip = p, *chunk;
        if (s && s < STRIPS - 1)
            y1 = (h * (s + 1) / STRIPS) & ~3;
        for (y = y0; y < y1; y += 4)
            for (x = 0; x < w; x += 4) {
                const unsigned char *b = rgb + y * row + x * 3;
                take(b, row, 2, a1[n1]);
                kind[n] = v1_loss(b, row, a1[n1]) > (long)detail * 16;
                if (kind[n++]) {
                    take(b, row, 1, a4[n4]);
                    take(b + 6, row, 1, a4[n4 + 1]);
                    take(b + 2 * row, row, 1, a4[n4 + 2]);
                    take(b + 2 * row + 6, row, 1, a4[n4 + 3]);
                    n4 += 4;
                } else
                    n1++;
            }
        c1 = make_book((const Vec *)a1, n1, b1);
        c4 = make_book((const Vec *)a4, n4, b4);
        p = put16(p, 0x1000);
        p = put16(p, 0);
        p = put16(p, 0);
        p = put16(p, 0);
        p = put16(p, y1 - y0);
        p = put16(p, w);
        p = write_book(p, 0x2000, (const Vec *)b4, c4);
        p = write_book(p, 0x2200, (const Vec *)b1, c1);
        chunk = p;
        p = put16(p, 0x3000);
        p += 2;
        n1 = n4 = 0;
        for (i = 0; i < n; i += 32) {
            unsigned int flags = 0;
            int j;
            for (j = 0; j < 32; j++)
                flags = flags << 1 | (i + j < n ? kind[i + j] : 0u);
            p = put16(p, (int)(flags >> 16));
            p = put16(p, (int)(flags & 0xffff));
            for (j = i; j < i + 32 && j < n; j++) {
                if (kind[j]) {
                    int k;
                    for (k = 0; k < 4; k++)
                        *p++ = (unsigned char)nearest(a4[n4++], (const Vec *)b4, c4);
                } else
                    *p++ = (unsigned char)nearest(a1[n1++], (const Vec *)b1, c1);
            }
        }
        put16(chunk + 2, (int)(p - chunk));
        put16(strip + 2, (int)(p - strip));
        y0 = y1;
    }
    len = (int)(p - out);
    out[0] = 0;
    out[1] = (unsigned char)(len >> 16);
    put16(out + 2, len & 0xffff);
    put16(out + 4, w);
    put16(out + 6, h);
    put16(out + 8, STRIPS);
    free(a1);
    free(a4);
    free(kind);
    return len;
}
