/* The picture and what can be done to it. No AppKit here. */
#ifndef PAINT_H
#define PAINT_H
#include "shape.h"

typedef struct {
    int w, h;
    unsigned char *p; /* red, green, blue; rows from the top */
} Pic;

#define LARGEST 4000 /* pixels a side */

Pic *pic_new(int w, int h, int colour); /* a colour is 0xrrggbb */
void pic_free(Pic *p);
Pic *pic_part(const Pic *p, int x, int y, int w, int h, int outside); /* `outside`: the colour beyond the edges */
void pic_put(Pic *p, const Pic *from, int x, int y);
int pic_at(const Pic *p, int x, int y);

/* A picture lifted from the big one: mask is 0 where nothing was selected, and may be NULL.
   `clear`: a colour that lets the picture below show through, or -1. */
void pic_lay(Pic *p, const Pic *from, const unsigned char *mask, int x, int y, int clear);

/* New pictures: turned (90, 180, 270 clockwise), mirrored, or of another size. */
Pic *pic_turned(const Pic *p, int degrees);
Pic *pic_mirrored(const Pic *p, int upside_down);
Pic *pic_sized(const Pic *p, int w, int h, int smooth);
unsigned char *mask_sized(const unsigned char *m, int w, int h, int to_w, int to_h);
unsigned char *mask_changed(const unsigned char *m, int w, int h, int degrees, int mirror, int upside_down);
typedef enum { INVERT, GREY, SOFTEN, SHARPEN, LIGHTER, DARKER } Effect;
void pic_effect(Pic *p, Effect e);

/* The part of the screen that begins at x, y, enlarged `zoom` times. */
void pic_view(const Pic *p, int zoom, int x, int y, int w, int h, int grid, unsigned char *out);

/* One step of painting: from paint_begin to paint_end the picture can go back to how it was. */
typedef struct {
    Pic *pic, *before;
    unsigned char *cover; /* how much of each pixel this step has painted */
    Box touched;          /* since paint_begin */
    Box fresh;            /* since the caller last cleared it: what to draw again on the screen */
} Paint;

void paint_begin(Paint *t, Pic *p);
void paint_end(Paint *t); /* frees; `touched` stays */
void paint_back(Paint *t); /* takes away what this step has painted so far */
/* soft: with smooth edges. What one step paints twice does not get thicker. */
void paint_shape(Paint *t, const Shape *s, int even_odd, int colour, int soft);
void paint_spray(Paint *t, float x, float y, float radius, int drops, int colour);
void paint_bucket(Paint *t, int x, int y, int colour, int soft);

/* The outlines that the shape tools draw, from corner to corner. */
typedef enum { RECT, ROUNDED, ELLIPSE, TRIANGLE, DIAMOND, STAR, ARROW, HEART, BUBBLE, FIGURES } Figure;
void figure(Shape *s, Figure f, float x0, float y0, float x1, float y1);
#endif
