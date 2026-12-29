/* The project: clips on tracks, and what they look and sound like at one moment. See edit.h. */
#include "edit.h"
#include <stdlib.h>
#include <string.h>

Media media[MAXMEDIA];
int media_count;

/* ---- media ---- */

/* "Name.peaks" beside "Name.mov": the loudness of each frame, made with the clip. Reading a whole movie for it
 * takes seconds. */
static unsigned char *read_peaks(const char *path, int len)
{
    char side[1024];
    unsigned char *p = 0;
    char *dot;
    FILE *f;
    if (strlen(path) + 8 > sizeof side)
        return 0;
    strcpy(side, path);
    if (!(dot = strrchr(side, '.')))
        return 0;
    strcpy(dot, ".peaks");
    if (!(f = fopen(side, "rb")))
        return 0;
    if (!fseek(f, 0, 2) && ftell(f) == len && !fseek(f, 0, 0)) {
        p = (unsigned char *)malloc(len + 1);
        if (fread(p, 1, len, f) != (size_t)len) {
            free(p);
            p = 0;
        }
    }
    fclose(f);
    return p;
}

int media_add(const char *path)
{
    const char *base = strrchr(path, '/');
    Media *m = &media[media_count];
    int i;
    base = base ? base + 1 : path;
    for (i = 0; i < media_count; i++)
        if (!strcmp(media[i].file, base))
            return i;
    if (media_count == MAXMEDIA || strlen(base) >= sizeof m->file || !(m->movie = movie_open(path)))
        return -1;
    if (m->movie->w)
        m->len = (int)((double)m->movie->frames * m->movie->step * FPS / m->movie->scale);
    else
        m->len = (int)((double)m->movie->samples * FPS / m->movie->rate);
    strcpy(m->file, base);
    m->peaks = read_peaks(path, m->len);
    return media_count++;
}

const unsigned char *media_picture(int m, int frame)
{
    static struct {
        int media, frame, used, room;
        unsigned char *rgb;
    } cache[8];
    static int clock;
    Movie *mv;
    int i, old = 0, size;
    if (m < 0 || m >= media_count || !(mv = media[m].movie)->w)
        return 0;
    frame = (int)((double)frame * mv->scale / mv->step / FPS + 0.01);
    if (frame >= mv->frames)
        frame = mv->frames - 1;
    if (frame < 0)
        frame = 0;
    clock++;
    for (i = 0; i < 8; i++) {
        if (cache[i].rgb && cache[i].media == m && cache[i].frame == frame) {
            cache[i].used = clock;
            return cache[i].rgb;
        }
        if (cache[i].used < cache[old].used)
            old = i;
    }
    size = mv->w * mv->h * 3;
    if (cache[old].room < size) {
        if (cache[old].rgb)
            free(cache[old].rgb);
        cache[old].rgb = (unsigned char *)malloc(size);
        cache[old].room = size;
    }
    cache[old].media = -1;
    if (movie_frame(mv, frame, cache[old].rgb))
        return 0;
    cache[old].media = m;
    cache[old].frame = frame;
    cache[old].used = clock;
    return cache[old].rgb;
}

/* Project frame `frame` of the source as SPF samples at the project's rate. */
static void media_sound(int m, int frame, short *out)
{
    static short in[8192 * 2];
    Movie *mv = media[m].movie;
    int i, n;
    double first;
    if (!mv->rate) {
        memset(out, 0, SPF * 4);
        return;
    }
    if (mv->rate == RATE) {
        movie_sound(mv, frame * SPF, SPF, out);
        return;
    }
    first = (double)frame * mv->rate / FPS;
    n = mv->rate / FPS + 2;
    if (n > 8192)
        n = 8192;
    movie_sound(mv, (int)first, n, in);
    for (i = 0; i < SPF; i++) {
        int s = (int)((double)i * mv->rate / RATE);
        out[i * 2] = in[s * 2];
        out[i * 2 + 1] = in[s * 2 + 1];
    }
}

const unsigned char *media_peaks(int m)
{
    static short s[SPF * 2];
    int f, i;
    if (!media[m].movie->rate)
        return 0;
    if (!media[m].peaks) {
        media[m].peaks = (unsigned char *)malloc(media[m].len + 1);
        for (f = 0; f < media[m].len; f++) {
            int top = 0;
            media_sound(m, f, s);
            for (i = 0; i < SPF * 2; i += 3) {
                int v = s[i] < 0 ? -s[i] : s[i];
                if (v > top)
                    top = v;
            }
            media[m].peaks[f] = (unsigned char)(top >> 7 > 255 ? 255 : top >> 7);
        }
    }
    return media[m].peaks;
}

/* ---- editing ---- */

int edit_length(const Edit *e)
{
    int i, end = 0;
    for (i = 0; i < e->n; i++)
        if (e->c[i].start + e->c[i].len > end)
            end = e->c[i].start + e->c[i].len;
    return end;
}

int edit_at(const Edit *e, int track, int frame)
{
    int i;
    for (i = 0; i < e->n; i++)
        if (e->c[i].track == track && frame >= e->c[i].start && frame < e->c[i].start + e->c[i].len)
            return i;
    return -1;
}

void edit_remove(Edit *e, int i)
{
    memmove(&e->c[i], &e->c[i + 1], (e->n - i - 1) * sizeof(Clip));
    e->n--;
}

static void cut_left(Clip *c, int n)
{
    c->start += n;
    c->in += n;
    c->len -= n;
    c->fade_in = 0;
    c->transition = CUT;
}

void edit_clear_range(Edit *e, int track, int from, int to)
{
    int i;
    for (i = e->n - 1; i >= 0; i--) {
        Clip *c = &e->c[i];
        int end = c->start + c->len;
        if (c->track != track || c->start >= to || end <= from)
            continue;
        if (c->start >= from && end <= to) {
            edit_remove(e, i);
            continue;
        }
        if (c->start < from && end > to && e->n < MAXCLIPS) {
            Clip *rest = &e->c[e->n++];
            *rest = *c;
            cut_left(rest, to - c->start);
            rest->link = 0;
        }
        if (c->start < from) {
            c->len = from - c->start;
            c->fade_out = 0;
        } else
            cut_left(c, to - c->start);
    }
}

int edit_add(Edit *e, const Clip *c)
{
    Clip copy = *c;
    edit_clear_range(e, copy.track, copy.start, copy.start + copy.len);
    if (e->n == MAXCLIPS)
        return -1;
    e->c[e->n] = copy;
    return e->n++;
}

int edit_split(Edit *e, int frame)
{
    int i, n = e->n, some = 0, done = 0, k, links[MAXCLIPS], made[MAXCLIPS], nl = 0;
    for (i = 0; i < n; i++)
        if (e->c[i].selected && frame > e->c[i].start && frame < e->c[i].start + e->c[i].len)
            some = 1;
    for (i = 0; i < n; i++) {
        Clip *c = &e->c[i], *r;
        if (frame <= c->start || frame >= c->start + c->len || (some && !c->selected) || e->n == MAXCLIPS)
            continue;
        r = &e->c[e->n++];
        *r = *c;
        cut_left(r, frame - c->start);
        c->len = frame - c->start;
        c->fade_out = 0;
        if (c->link) { /* the right halves stay together too */
            for (k = 0; k < nl && links[k] != c->link; k++)
                ;
            if (k == nl) {
                links[nl] = c->link;
                made[nl++] = ++e->next_link;
            }
            r->link = made[k];
        }
        r->selected = c->selected;
        c->selected = 0;
        done++;
    }
    return done;
}

void edit_select(Edit *e, int i, int extend)
{
    int k, on = i >= 0 && !(extend && e->c[i].selected);
    for (k = 0; k < e->n; k++) {
        if (!extend)
            e->c[k].selected = 0;
        if (i >= 0 && (k == i || (e->c[i].link && e->c[k].link == e->c[i].link)))
            e->c[k].selected = on;
    }
}

int edit_limit(const Edit *e, const Clip *c)
{
    (void)e;
    return c->media == TITLE ? 60 * 60 * FPS : media[c->media].len - c->in;
}

/* ---- picture ---- */

typedef struct {
    int x, y, w, h;
} Rect4;

/* Where a w*h picture goes; for FILL the part of it outside the frame is cut off. */
static Rect4 place(int layout, int w, int h)
{
    static const short box[LAYOUTS][4] = {
        {0, 0, CW, CH},       {0, 0, CW, CH},      {0, 0, CW / 2, CH},    {CW / 2, 0, CW / 2, CH},
        {16, 12, 176, 100},   {288, 12, 176, 100}, {16, 160, 176, 100},   {288, 160, 176, 100},
    };
    const short *b = box[layout];
    Rect4 r;
    int cover = layout == FILL || layout == LEFT || layout == RIGHT;
    if ((w * b[3] > h * b[2]) != cover) {
        r.w = b[2];
        r.h = h * b[2] / w;
    } else {
        r.h = b[3];
        r.w = w * b[3] / h;
    }
    r.x = b[0] + (b[2] - r.w) / 2;
    r.y = b[1] + (b[3] - r.h) / 2;
    return r;
}

/* alpha 0..256. Columns from x0 up to x1 of the frame only (a wipe, half a screen). */
static void blend(const unsigned char *src, int w, int h, Rect4 r, int alpha, int x0, int x1, unsigned char *out)
{
    static int col[CW];
    int x, y, y0 = r.y < 0 ? 0 : r.y, y1 = r.y + r.h > CH ? CH : r.y + r.h;
    if (x0 < r.x)
        x0 = r.x;
    if (x1 > r.x + r.w)
        x1 = r.x + r.w;
    if (x0 < 0)
        x0 = 0;
    if (x1 > CW)
        x1 = CW;
    if (x0 >= x1 || alpha <= 0)
        return;
    for (x = x0; x < x1; x++)
        col[x] = (x - r.x) * w / r.w * 3;
    for (y = y0; y < y1; y++) {
        const unsigned char *s = src + (y - r.y) * h / r.h * w * 3;
        unsigned char *d = out + (y * CW + x0) * 3;
        if (alpha >= 256 && w == r.w)
            memcpy(d, s + col[x0], (x1 - x0) * 3);
        else if (alpha >= 256)
            for (x = x0; x < x1; x++, d += 3) {
                const unsigned char *p = s + col[x];
                d[0] = p[0];
                d[1] = p[1];
                d[2] = p[2];
            }
        else
            for (x = x0; x < x1; x++, d += 3) {
                const unsigned char *p = s + col[x];
                d[0] = (unsigned char)(d[0] + ((p[0] - d[0]) * alpha >> 8));
                d[1] = (unsigned char)(d[1] + ((p[1] - d[1]) * alpha >> 8));
                d[2] = (unsigned char)(d[2] + ((p[2] - d[2]) * alpha >> 8));
            }
    }
}

static void frame_line(Rect4 r, int alpha, unsigned char *out)
{
    static unsigned char white[3] = {235, 235, 235};
    Rect4 e[4];
    int i;
    e[0].x = e[1].x = e[2].x = r.x - 2;
    e[3].x = r.x + r.w;
    e[0].w = e[1].w = r.w + 4;
    e[2].w = e[3].w = 2;
    e[0].y = r.y - 2;
    e[1].y = r.y + r.h;
    e[2].y = e[3].y = r.y;
    e[0].h = e[1].h = 2;
    e[2].h = e[3].h = r.h;
    for (i = 0; i < 4; i++)
        blend(white, 1, 1, e[i], alpha, 0, CW, out);
}

static void draw_title(const Clip *c, int alpha, unsigned char *out)
{
    const unsigned char *m = title_mask(c);
    int x, y;
    if (!m)
        return;
    for (y = 2; y < CH; y++)
        for (x = 2; x < CW; x++) {
            int cover = m[y * CW + x], shade = m[(y - 2) * CW + x - 2];
            unsigned char *d = out + (y * CW + x) * 3;
            if (shade) {
                int k = 256 - (shade * alpha * 3 / 4 >> 8);
                d[0] = (unsigned char)(d[0] * k >> 8);
                d[1] = (unsigned char)(d[1] * k >> 8);
                d[2] = (unsigned char)(d[2] * k >> 8);
            }
            if (cover) {
                int k = (cover + 1) * alpha >> 8;
                d[0] = (unsigned char)(d[0] + ((250 - d[0]) * k >> 8));
                d[1] = (unsigned char)(d[1] + ((250 - d[1]) * k >> 8));
                d[2] = (unsigned char)(d[2] + ((245 - d[2]) * k >> 8));
            }
        }
}

/* at: frames from the clip's start; may lie past its end while the next clip takes over. */
static void draw_clip(const Clip *c, int at, int alpha, int x1, unsigned char *out)
{
    const unsigned char *src;
    Movie *mv;
    Rect4 r;
    int left = c->layout == RIGHT ? CW / 2 : 0, right = c->layout == LEFT ? CW / 2 : CW;
    alpha = alpha * c->level / 100;
    if (at < c->fade_in)
        alpha = alpha * (at + 1) / (c->fade_in + 1);
    if (c->len - at <= c->fade_out && at < c->len)
        alpha = alpha * (c->len - at) / (c->fade_out + 1);
    if (c->media == TITLE) {
        draw_title(c, alpha, out);
        return;
    }
    src = media_picture(c->media, c->in + at);
    if (!src)
        return;
    mv = media[c->media].movie;
    r = place(c->layout, mv->w, mv->h);
    blend(src, mv->w, mv->h, r, alpha, left, right < x1 ? right : x1, out);
    if (c->layout >= TOP_LEFT)
        frame_line(r, alpha, out);
}

void edit_picture(const Edit *e, int frame, unsigned char *rgb)
{
    int t;
    memset(rgb, 0, CW * CH * 3);
    for (t = PICTURES - 1; t >= 0; t--) {
        int i = e->muted[t] ? -1 : edit_at(e, t, frame), at;
        const Clip *c;
        if (i < 0)
            continue;
        c = &e->c[i];
        at = frame - c->start;
        if (c->transition != CUT && at < c->trans_len) {
            int from = edit_at(e, t, c->start - 1), part = (at + 1) * 256 / (c->trans_len + 1);
            if (from >= 0) /* the source runs on past its cut, or holds its last frame */
                draw_clip(&e->c[from], frame - e->c[from].start, 256, CW, rgb);
            if (c->transition == DISSOLVE)
                draw_clip(c, at, part, CW, rgb);
            else
                draw_clip(c, at, 256, CW * part >> 8, rgb);
        } else
            draw_clip(c, at, 256, CW, rgb);
    }
}

/* ---- sound ---- */

void edit_sound(const Edit *e, int frame, short *out)
{
    static int mix[SPF * 2];
    static short s[SPF * 2];
    int t, i;
    memset(mix, 0, sizeof mix);
    for (t = PICTURES; t < TRACKS; t++) {
        int k = e->muted[t] ? -1 : edit_at(e, t, frame), at, gain, to;
        const Clip *c;
        if (k < 0 || e->c[k].media == TITLE)
            continue;
        c = &e->c[k];
        at = frame - c->start;
        gain = to = c->level * 256 / 100;
        if (at < c->fade_in) {
            to = gain * (at + 1) / c->fade_in;
            gain = gain * at / c->fade_in;
        }
        if (c->len - at <= c->fade_out) {
            to = to * (c->len - at - 1) / c->fade_out;
            gain = gain * (c->len - at) / c->fade_out;
        }
        media_sound(c->media, c->in + at, s);
        for (i = 0; i < SPF; i++) {
            int g = gain + (to - gain) * i / SPF;
            mix[i * 2] += s[i * 2] * g >> 8;
            mix[i * 2 + 1] += s[i * 2 + 1] * g >> 8;
        }
    }
    for (i = 0; i < SPF * 2; i++)
        out[i] = (short)(mix[i] > 32767 ? 32767 : mix[i] < -32768 ? -32768 : mix[i]);
}
