/* makemovie <w> <h> <fps> <rate> <detail> <raw rgb24> <raw s16, this machine's order, stereo> <out.mov>
 * w = 0: sound alone, and no file of pictures (-).
 * Runs on a modern host: ffmpeg decodes a master, this writes the clip HiveCut reads. */
#include "movie.h"
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    int w, h, fps, rate, n = 0;
    unsigned char *rgb;
    short *sound;
    FILE *v, *a;
    MovieOut *o;
    if (argc != 9)
        return 2;
    w = atoi(argv[1]);
    h = atoi(argv[2]);
    fps = atoi(argv[3]);
    rate = atoi(argv[4]);
    rgb = (unsigned char *)malloc(w * h * 3);
    sound = (short *)malloc(rate / fps * 4);
    v = fopen(argv[6], "rb");
    a = fopen(argv[7], "rb");
    o = movie_create(argv[8], w, h, fps, rate, atoi(argv[5]));
    if ((w && !v) || (!w && !a) || !o)
        return 1;
    for (;;) {
        if (w && fread(rgb, w * h * 3, 1, v) != 1)
            break;
        memset(sound, 0, rate / fps * 4);
        if (a && !fread(sound, 4, rate / fps, a) && !w)
            break;
        if (movie_add(o, rgb, sound))
            return 1;
        n++;
    }
    printf("%d frames\n", n);
    return movie_finish(o) ? 1 : 0;
}
