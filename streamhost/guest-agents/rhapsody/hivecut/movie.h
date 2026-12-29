/* QuickTime movie files: one Cinepak key-frame track, one 16-bit sound track. */
#ifndef MOVIE_H
#define MOVIE_H
#include <stdio.h>

typedef struct {
    FILE *f;
    int w, h;            /* 0 when there is no picture */
    int frames;
    int scale, step;     /* frames per second = scale / step */
    int *frame_at, *frame_len;
    int longest;         /* bytes in the largest frame */
    int rate, channels;  /* 0 when there is no sound */
    int little;          /* 'sowt' */
    int samples;
    int chunks;
    int *chunk_at, *chunk_first; /* file offset, first sample; chunks + 1 entries */
} Movie;

Movie *movie_open(const char *path);
void movie_close(Movie *m);
/* rgb holds w*h*3 bytes. */
int movie_frame(Movie *m, int n, unsigned char *rgb);
/* n stereo samples from sample `first`, in this machine's byte order; silence outside the movie. */
void movie_sound(Movie *m, int first, int n, short *out);

typedef struct MovieOut MovieOut;
/* fps is a whole number. w = 0 writes sound alone. rate / fps samples of stereo sound belong to each frame. */
MovieOut *movie_create(const char *path, int w, int h, int fps, int rate, int detail);
int movie_add(MovieOut *o, const unsigned char *rgb, const short *sound);
int movie_finish(MovieOut *o);

#endif
