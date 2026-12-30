/* WordArt: a line of text bent into a shape, with colours, an edge, a shadow and depth. */
#ifndef WORDART_H
#define WORDART_H
#include "shape.h"

enum { PLAIN, SLANT, ARCH, SMILE, CIRCLE, WAVE, FLAG, BULGE, PINCH, GROW, FAR_AWAY, CAN, SHAPES };
enum { ONE_COLOUR, DOWNWARDS, ACROSS, RAINBOW, FILLS };
enum { NO_SHADOW, DROPPED, LYING, SHADOWS };

typedef struct {
    int shape, bend;    /* bend: how much of the shape, 0 to 150; 100 is normal */
    int fill, c1, c2;   /* colours are 0x, red, green, blue */
    int edge, edge_colour; /* the edge's width in quarter points; 0 is none */
    int shadow, shadow_colour;
    int depth, side;    /* the solid letters' depth in points, and its colour */
} Art;

/* Ready-made looks. */
#define STYLES 10
typedef struct {
    const char *face;
    int bold, italic;
    Art art;
} Style;
extern const Style art_styles[STYLES];

typedef struct {
    Shape face, edge, shadow;
    float w, h; /* the size of the finished picture in points */
    float x0, y0, x1, y1; /* where the face is in it */
} Drawing;

/* line: the letters, y downwards. free with drawing_free. */
void drawing_make(Drawing *d, const Shape *line, const Art *a);
void drawing_free(Drawing *d);
void drawing_paint(const Drawing *d, const Art *a, unsigned char *rgb, int w, int h, int stride); /* on what is there */
/* The same in PostScript. note goes in a comment. The caller frees the result. */
char *drawing_eps(const Drawing *d, const Art *a, const char *note);
#endif
