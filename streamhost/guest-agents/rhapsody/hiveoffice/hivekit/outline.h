/* The outlines of letters, read from the font files themselves. */
#ifndef OUTLINE_H
#define OUTLINE_H
#include "shape.h"

typedef struct Font Font;

/* A Type 1 font, a TrueType font, or a TrueType font in PostScript clothes (Charcoal is one).
   NULL when the file is none of these. */
Font *font_open(const char *file);
void font_close(Font *f);

/* Adds the letter to s, its foot at x, y; y grows downwards. Returns how far the next letter is.
   The code is that of the system's texts: ASCII and Latin-1 of Unicode, and a few signs above. */
float font_letter(Font *f, int unicode, float size, float x, float y, Shape *s);
float font_kern(Font *f, int left, int right, float size); /* what to add between the two */
float font_ascent(Font *f);                                /* of the size, about .75 */
float font_descent(Font *f);                               /* about .25 */
#endif
