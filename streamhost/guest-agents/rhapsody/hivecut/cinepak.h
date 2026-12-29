/* Cinepak, the QuickTime video codec of 1991: key frames only, 24-bit RGB in and out.
 * Plain C89. Builds in Rhapsody DR2 (gcc 2.7.2) and on a modern host. */
#ifndef CINEPAK_H
#define CINEPAK_H

/* rgb is w*h*3 bytes. w and h are multiples of 4. Returns 0, or -1 for a broken frame. */
int cvid_decode(const unsigned char *data, int len, unsigned char *rgb, int w, int h);

/* Writes one key frame into out, returns its length. out holds cvid_bound(w, h) bytes.
 * detail: squared error per pixel a 4x4 block may lose before it gets four codes (about 6 to 60). */
int cvid_encode(const unsigned char *rgb, int w, int h, int detail, unsigned char *out);
int cvid_bound(int w, int h);

#endif
