/* QuickTime movie files. See movie.h. */
#include "movie.h"
#include "cinepak.h"
#include <stdlib.h>
#include <string.h>

static int be32(const unsigned char *p)
{
    return (int)((unsigned int)p[0] << 24 | (unsigned int)p[1] << 16 | (unsigned int)p[2] << 8 | p[3]);
}

static int be16(const unsigned char *p)
{
    return p[0] << 8 | p[1];
}

#define ID(a, b, c, d) ((int)((unsigned int)(a) << 24 | (b) << 16 | (c) << 8 | (d)))

/* ---- reading ---- */

/* The atom `id` between p and end, its body in [*body, *stop). */
static int find(const unsigned char *p, const unsigned char *end, int id, const unsigned char **body,
                const unsigned char **stop)
{
    while (p + 8 <= end) {
        int size = be32(p);
        if (size < 8 || size > end - p)
            return 0;
        if (be32(p + 4) == id) {
            *body = p + 8;
            *stop = p + size;
            return 1;
        }
        p += size;
    }
    return 0;
}

/* The table inside `id`: count entries of `size` bytes after a head of `head` bytes. */
static const unsigned char *table(const unsigned char *p, const unsigned char *end, int id, int head, int size,
                                  int *count)
{
    const unsigned char *b, *e;
    if (!find(p, end, id, &b, &e) || e - b < head)
        return 0;
    *count = be32(b + head - 4);
    if (*count < 0 || (size && *count > (e - b - head) / size))
        return 0;
    return b + head;
}

static int read_track(Movie *m, const unsigned char *p, const unsigned char *end)
{
    const unsigned char *mdia, *me, *hdlr, *he, *mdhd, *mhe, *minf, *mie, *stbl, *se, *stsd, *sde;
    const unsigned char *stsz, *stco, *stsc, *stts;
    int sizes, chunks, runs, times, fixed, i, k, run = 0, sample = 0, kind;
    if (!find(p, end, ID('m', 'd', 'i', 'a'), &mdia, &me) || !find(mdia, me, ID('h', 'd', 'l', 'r'), &hdlr, &he) ||
        !find(mdia, me, ID('m', 'd', 'h', 'd'), &mdhd, &mhe) || !find(mdia, me, ID('m', 'i', 'n', 'f'), &minf, &mie) ||
        !find(minf, mie, ID('s', 't', 'b', 'l'), &stbl, &se) || !find(stbl, se, ID('s', 't', 's', 'd'), &stsd, &sde))
        return 0;
    if (he - hdlr < 12 || mhe - mdhd < 20 || sde - stsd < 8 + 36)
        return 0;
    kind = be32(hdlr + 8);
    stsz = table(stbl, se, ID('s', 't', 's', 'z'), 12, 0, &sizes);
    stco = table(stbl, se, ID('s', 't', 'c', 'o'), 8, 4, &chunks);
    stsc = table(stbl, se, ID('s', 't', 's', 'c'), 8, 12, &runs);
    stts = table(stbl, se, ID('s', 't', 't', 's'), 8, 8, &times);
    if (!stsz || !stco || !stsc || !runs || !chunks)
        return 0;
    fixed = be32(stsz - 8);
    stsd += 8;
    if (kind == ID('v', 'i', 'd', 'e') && !m->w && be32(stsd + 4) == ID('c', 'v', 'i', 'd')) {
        if (!fixed && sizes > (se - stsz) / 4)
            return 0;
        m->w = be16(stsd + 32);
        m->h = be16(stsd + 34);
        m->frames = sizes;
        m->scale = be32(mdhd + 12);
        m->step = stts && times ? be32(stts + 4) : 1;
        if (m->scale < 1 || m->step < 1 || m->w < 4 || m->h < 4 || m->w > 2048 || m->h > 2048 || (m->w & 3) ||
            (m->h & 3)) {
            m->w = 0;
            return 0;
        }
        m->frame_at = (int *)malloc((sizes + 1) * sizeof(int));
        m->frame_len = (int *)malloc((sizes + 1) * sizeof(int));
        for (i = 0; i < chunks && sample < sizes; i++) {
            int at = be32(stco + i * 4);
            while (run + 1 < runs && be32(stsc + (run + 1) * 12) <= i + 1)
                run++;
            for (k = be32(stsc + run * 12 + 4); k > 0 && sample < sizes; k--, sample++) {
                int len = fixed ? fixed : be32(stsz + sample * 4);
                m->frame_at[sample] = at;
                m->frame_len[sample] = len;
                if (len > m->longest)
                    m->longest = len;
                at += len;
            }
        }
        m->frames = sample;
        return 1;
    }
    if (kind == ID('s', 'o', 'u', 'n') && !m->rate) {
        int fourcc = be32(stsd + 4);
        if ((fourcc != ID('t', 'w', 'o', 's') && fourcc != ID('s', 'o', 'w', 't')) || be16(stsd + 26) != 16)
            return 0;
        m->little = fourcc == ID('s', 'o', 'w', 't');
        m->channels = be16(stsd + 24);
        m->rate = be16(stsd + 32);
        if (m->rate < 1 || m->channels < 1 || m->channels > 2) {
            m->rate = 0;
            return 0;
        }
        m->chunks = chunks;
        m->chunk_at = (int *)malloc((chunks + 1) * sizeof(int));
        m->chunk_first = (int *)malloc((chunks + 1) * sizeof(int));
        for (i = 0; i < chunks; i++) {
            while (run + 1 < runs && be32(stsc + (run + 1) * 12) <= i + 1)
                run++;
            m->chunk_at[i] = be32(stco + i * 4);
            m->chunk_first[i] = sample;
            sample += be32(stsc + run * 12 + 4);
        }
        m->chunk_first[chunks] = m->samples = sample;
        return 1;
    }
    return 0;
}

Movie *movie_open(const char *path)
{
    unsigned char head[8], *moov = 0;
    const unsigned char *p, *end;
    int at = 0, size = 0, found = 0;
    Movie *m;
    FILE *f = fopen(path, "rb");
    if (!f)
        return 0;
    for (;;) {
        if (fseek(f, at, 0) || fread(head, 1, 8, f) != 8 || (size = be32(head)) < 8)
            break;
        if (be32(head + 4) == ID('m', 'o', 'o', 'v')) {
            moov = (unsigned char *)malloc(size);
            if (moov && fread(moov, 1, size - 8, f) != (size_t)(size - 8)) {
                free(moov);
                moov = 0;
            }
            break;
        }
        at += size;
    }
    if (!moov) {
        fclose(f);
        return 0;
    }
    m = (Movie *)calloc(1, sizeof(Movie));
    m->f = f;
    for (p = moov, end = moov + size - 8; p + 8 <= end && be32(p) >= 8 && be32(p) <= end - p; p += be32(p))
        if (be32(p + 4) == ID('t', 'r', 'a', 'k'))
            found += read_track(m, p + 8, p + be32(p));
    free(moov);
    if (!found) {
        movie_close(m);
        return 0;
    }
    return m;
}

void movie_close(Movie *m)
{
    fclose(m->f);
    if (m->frame_at)
        free(m->frame_at);
    if (m->frame_len)
        free(m->frame_len);
    if (m->chunk_at)
        free(m->chunk_at);
    if (m->chunk_first)
        free(m->chunk_first);
    free(m);
}

int movie_frame(Movie *m, int n, unsigned char *rgb)
{
    static unsigned char *buf;
    static int room;
    int len;
    if (!m->w || n < 0 || n >= m->frames)
        return -1;
    len = m->frame_len[n];
    if (len > room) {
        if (buf)
            free(buf);
        room = m->longest;
        buf = (unsigned char *)malloc(room);
    }
    if (fseek(m->f, m->frame_at[n], 0) || fread(buf, 1, len, m->f) != (size_t)len)
        return -1;
    return cvid_decode(buf, len, rgb, m->w, m->h);
}

void movie_sound(Movie *m, int first, int n, short *out)
{
    int lo, hi;
    memset(out, 0, n * 4);
    if (!m->rate)
        return;
    if (first < 0) {
        if (n <= -first)
            return;
        out -= first * 2;
        n += first;
        first = 0;
    }
    lo = 0;
    hi = m->chunks;
    while (lo + 1 < hi) { /* the chunk that holds `first` */
        int mid = (lo + hi) / 2;
        if (m->chunk_first[mid] <= first)
            lo = mid;
        else
            hi = mid;
    }
    while (n > 0 && lo < m->chunks) {
        unsigned char buf[4096];
        int size = m->channels * 2, skip = first - m->chunk_first[lo], take = m->chunk_first[lo + 1] - first, i;
        if (take <= 0) {
            lo++;
            continue;
        }
        if (take > n)
            take = n;
        if (take > (int)sizeof buf / size)
            take = (int)sizeof buf / size;
        if (fseek(m->f, m->chunk_at[lo] + skip * size, 0) || fread(buf, size, take, m->f) != (size_t)take)
            return;
        for (i = 0; i < take; i++) {
            const unsigned char *s = buf + i * size, *r = m->channels == 2 ? s + 2 : s;
            *out++ = (short)(m->little ? s[1] << 8 | s[0] : s[0] << 8 | s[1]);
            *out++ = (short)(m->little ? r[1] << 8 | r[0] : r[0] << 8 | r[1]);
        }
        first += take;
        n -= take;
    }
}

/* ---- writing ---- */

struct MovieOut {
    FILE *f;
    int w, h, fps, rate, detail, frames, room, at, bad;
    int *off, *len; /* off: the picture; its sound follows it */
    unsigned char *buf;
};

static unsigned char *atom_at[8];
static int depth;
static unsigned char *mp;

static void w16(int v)
{
    *mp++ = (unsigned char)(v >> 8);
    *mp++ = (unsigned char)v;
}

static void w32(int v)
{
    w16(v >> 16);
    w16(v);
}

static void zero(int n)
{
    memset(mp, 0, n);
    mp += n;
}

static void name(const char *s)
{
    memcpy(mp, s, 4);
    mp += 4;
}

static void open_atom(const char *id)
{
    atom_at[depth++] = mp;
    w32(0);
    name(id);
}

static void close_atom(void)
{
    unsigned char *start = atom_at[--depth], *now = mp;
    mp = start;
    w32((int)(now - start));
    mp = now;
}

static void matrix(void)
{
    w32(0x10000);
    zero(12);
    w32(0x10000);
    zero(12);
    w32(0x40000000);
}

static void handler(const char *type, const char *sub)
{
    open_atom("hdlr");
    w32(0);
    name(type);
    name(sub);
    zero(13);
    close_atom();
}

MovieOut *movie_create(const char *path, int w, int h, int fps, int rate, int detail)
{
    MovieOut *o = (MovieOut *)calloc(1, sizeof *o);
    unsigned char head[8];
    o->f = fopen(path, "wb");
    if (!o->f) {
        free(o);
        return 0;
    }
    o->w = w;
    o->h = h;
    o->fps = fps;
    o->rate = rate;
    o->detail = detail;
    o->buf = (unsigned char *)malloc(w ? cvid_bound(w, h) : 1);
    memset(head, 0, 8);
    fwrite(head, 1, 8, o->f);
    o->at = 8;
    return o;
}

int movie_add(MovieOut *o, const unsigned char *rgb, const short *sound)
{
    int n = o->rate / o->fps, i, len = o->w ? cvid_encode(rgb, o->w, o->h, o->detail, o->buf) : 0;
    unsigned char *s = (unsigned char *)malloc(n * 4 + 4);
    if (o->frames == o->room) {
        o->room = o->room ? o->room * 2 : 1024;
        o->off = (int *)(o->off ? realloc(o->off, o->room * sizeof(int)) : malloc(o->room * sizeof(int)));
        o->len = (int *)(o->len ? realloc(o->len, o->room * sizeof(int)) : malloc(o->room * sizeof(int)));
    }
    o->off[o->frames] = o->at;
    o->len[o->frames++] = len;
    for (i = 0; i < n * 2; i++) {
        s[i * 2] = (unsigned char)(sound[i] >> 8);
        s[i * 2 + 1] = (unsigned char)sound[i];
    }
    if (fwrite(o->buf, 1, len, o->f) != (size_t)len || fwrite(s, 4, n, o->f) != (size_t)n)
        o->bad = 1;
    o->at += len + n * 4;
    free(s);
    return o->bad ? -1 : 0;
}

/* sound: 0 the picture track, 1 the sound track */
static void write_track(MovieOut *o, int sound)
{
    int i, n = o->rate / o->fps, scale = sound ? o->rate : o->fps, length = sound ? o->frames * n : o->frames;
    open_atom("trak");
    open_atom("tkhd");
    w32(15);
    zero(8);
    w32(sound + 1);
    w32(0);
    w32(o->frames);
    zero(8);
    w16(0);
    w16(0);
    w16(sound ? 256 : 0);
    w16(0);
    matrix();
    w32(sound ? 0 : o->w << 16);
    w32(sound ? 0 : o->h << 16);
    close_atom();
    open_atom("mdia");
    open_atom("mdhd");
    zero(12);
    w32(scale);
    w32(length);
    w32(0);
    close_atom();
    handler("mhlr", sound ? "soun" : "vide");
    open_atom("minf");
    if (sound) {
        open_atom("smhd");
        zero(8);
    } else {
        open_atom("vmhd");
        w32(1);
        zero(8);
    }
    close_atom();
    handler("dhlr", "alis");
    open_atom("dinf");
    open_atom("dref");
    w32(0);
    w32(1);
    w32(12);
    name("alis");
    w32(1);
    close_atom();
    close_atom();
    open_atom("stbl");
    open_atom("stsd");
    w32(0);
    w32(1);
    open_atom(sound ? "twos" : "cvid");
    zero(6);
    w16(1);
    if (sound) {
        zero(8);
        w16(2);
        w16(16);
        w32(0);
        w16(o->rate);
        w16(0);
    } else {
        zero(8);
        w32(0);
        w32(512);
        w16(o->w);
        w16(o->h);
        w32(72 << 16);
        w32(72 << 16);
        w32(0);
        w16(1);
        *mp++ = 7;
        memcpy(mp, "Cinepak", 7);
        mp += 7;
        zero(24);
        w16(24);
        w16(-1);
    }
    close_atom();
    close_atom();
    open_atom("stts");
    w32(0);
    w32(1);
    w32(length);
    w32(1);
    close_atom();
    open_atom("stsc");
    w32(0);
    w32(1);
    w32(1);
    w32(sound ? n : 1);
    w32(1);
    close_atom();
    open_atom("stsz");
    w32(0);
    w32(sound ? 1 : 0); /* classic QuickTime counts a sample of sound as 1 */
    w32(length);
    for (i = 0; !sound && i < o->frames; i++)
        w32(o->len[i]);
    close_atom();
    open_atom("stco");
    w32(0);
    w32(o->frames);
    for (i = 0; i < o->frames; i++)
        w32(o->off[i] + (sound ? o->len[i] : 0));
    close_atom();
    close_atom();
    close_atom();
    close_atom();
    close_atom();
}

int movie_finish(MovieOut *o)
{
    unsigned char *moov = (unsigned char *)malloc(4096 + o->frames * 12);
    int bad;
    mp = moov;
    depth = 0;
    open_atom("moov");
    open_atom("mvhd");
    zero(12);
    w32(o->fps);
    w32(o->frames);
    w32(0x10000);
    w16(256);
    zero(10);
    matrix();
    zero(24);
    w32(3);
    close_atom();
    if (o->w)
        write_track(o, 0);
    write_track(o, 1);
    close_atom();
    if (fwrite(moov, 1, mp - moov, o->f) != (size_t)(mp - moov))
        o->bad = 1;
    mp = moov;
    w32(o->at);
    name("mdat");
    if (fseek(o->f, 0, 0) || fwrite(moov, 1, 8, o->f) != 8)
        o->bad = 1;
    if (fclose(o->f))
        o->bad = 1;
    bad = o->bad;
    free(moov);
    free(o->buf);
    if (o->off)
        free(o->off);
    if (o->len)
        free(o->len);
    free(o);
    return bad ? -1 : 0;
}
