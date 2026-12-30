/* Shapes made of straight lines, and filling them with soft edges. */
#ifndef SHAPE_H
#define SHAPE_H
typedef struct {
    float x, y;
} Pt;

typedef struct {
    Pt *p;
    int n, room;
    int *start; /* where each contour begins; every contour is closed when it is filled */
    int contours, contour_room;
} Shape;

typedef struct {
    int x0, y0, x1, y1; /* x1 and y1 are the first ones outside; x1 <= x0 is empty */
} Box;

void shape_init(Shape *s);
void shape_free(Shape *s);
void shape_move(Shape *s, float x, float y); /* begins a contour */
void shape_line(Shape *s, float x, float y);
void shape_curve(Shape *s, Pt a, Pt b, Pt c, float flat); /* a cubic curve; no more than `flat` beside it */
void shape_add(Shape *s, const Shape *other, float dx, float dy);
void shape_bounds(const Shape *s, float *x0, float *y0, float *x1, float *y1); /* all 0 when empty */

/* The outline of a line of that width through the points, with round joins and ends. Fill it non-zero. */
void shape_stroke(Shape *out, const Pt *p, int n, int closed, float width);

void shape_rect(Shape *s, float x, float y, float w, float h);
void shape_round_rect(Shape *s, float x, float y, float w, float h, float r);
void shape_ellipse(Shape *s, float x, float y, float w, float h);

/* Fills in a picture of that size: for each touched row calls `row` with coverages 0 to 255. */
typedef void (*ShapeRow)(void *context, int y, int x, int n, const unsigned char *cover);
void shape_fill(const Shape *s, int even_odd, int width, int height, ShapeRow row, void *context);

void box_clear(Box *b);
void box_add(Box *b, int x0, int y0, int x1, int y1);
void box_clip(Box *b, int w, int h);
#endif
