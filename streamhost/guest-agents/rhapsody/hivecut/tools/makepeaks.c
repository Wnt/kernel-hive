/* makepeaks <clip.mov>...: writes the .peaks file that HiveCut's timeline reads. Runs on a modern host. */
#include "edit.h"
#include <string.h>

const unsigned char *title_mask(const Clip *c)
{
    (void)c;
    return 0;
}

int main(int argc, char **argv)
{
    int i;
    for (i = 1; i < argc; i++) {
        char side[1024];
        FILE *f;
        int m = media_add(argv[i]);
        const unsigned char *p = m < 0 ? 0 : media_peaks(m);
        if (!p || strlen(argv[i]) > 1000)
            return 1;
        strcpy(side, argv[i]);
        strcpy(strrchr(side, '.'), ".peaks");
        if (!(f = fopen(side, "wb")) || fwrite(p, 1, media[m].len, f) != (size_t)media[m].len || fclose(f))
            return 1;
    }
    return 0;
}
