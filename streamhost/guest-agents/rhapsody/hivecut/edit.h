/* The project: clips on tracks, and what they look and sound like at one moment. No AppKit here. */
#ifndef EDIT_H
#define EDIT_H
#include "movie.h"

#define FPS 30
#define RATE 22050
#define SPF (RATE / FPS) /* sound samples per frame */
#define CW 480
#define CH 272
#define TRACKS 7 /* V3 V2 V1 A1 A2 A3 A4, from the top of the screen down */
#define PICTURES 3
#define MAXCLIPS 400
#define MAXMEDIA 64
#define TITLE (-1)

enum { FULL, FILL, LEFT, RIGHT, TOP_LEFT, TOP_RIGHT, BOTTOM_LEFT, BOTTOM_RIGHT, LAYOUTS };
enum { CUT, DISSOLVE, WIPE, TRANSITIONS };

typedef struct {
    int media; /* index into media[], or TITLE */
    int track, start, in, len;
    int fade_in, fade_out;     /* frames */
    int level;                 /* percent: opacity, or volume (0 to 200) */
    int layout;                /* for a title: FULL is centred, anything else the lower third */
    int transition, trans_len; /* from the clip that ends where this one starts */
    int link;                  /* clips with the same number move together; 0 is none */
    int selected;
    char text[80];
} Clip;

typedef struct {
    int n, next_link;
    int muted[TRACKS];
    char name[TRACKS][16]; /* empty: the track's usual name */
    Clip c[MAXCLIPS];
} Edit;

typedef struct {
    Movie *movie;
    int len; /* in project frames */
    char file[64];
    unsigned char *peaks; /* one per project frame, made when first drawn */
} Media;

extern Media media[MAXMEDIA];
extern int media_count;

int media_add(const char *path); /* index, or -1; a file already open is found again */
const unsigned char *media_picture(int m, int frame); /* RGB, w*h of the movie; 0 when missing */
const unsigned char *media_peaks(int m);

int edit_length(const Edit *e);
int edit_at(const Edit *e, int track, int frame); /* clip index or -1 */
int edit_add(Edit *e, const Clip *c); /* takes the place of what is there */
void edit_clear_range(Edit *e, int track, int from, int to);
void edit_remove(Edit *e, int i);
int edit_split(Edit *e, int frame); /* the selected clips there, or all */
void edit_select(Edit *e, int i, int extend); /* with its linked clips; -1 for none */
int edit_limit(const Edit *e, const Clip *c); /* longest length the source allows */

/* The title's coverage, CW*CH bytes. The program gives this function. */
const unsigned char *title_mask(const Clip *c);

void edit_picture(const Edit *e, int frame, unsigned char *rgb); /* CW*CH*3 */
void edit_sound(const Edit *e, int frame, short *out);           /* SPF stereo samples */

#endif
