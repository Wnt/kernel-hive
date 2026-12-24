/* faxps <dots per inch> : grey pages (PGM, from efix) on stdin become one PostScript file,
   each without the empty end of its sheet, so that a viewer opens at the text.
   faxps <dots per inch> <name> : the same pages as <name>1.pgm, <name>2.pgm ... */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct page { int w, h; unsigned char *d; } page[50];

int main(int argc, char **argv)
{
    double r = 72.0 / atoi(argv[1]);
    int n = 0, high = 0, i, x, y, w, h, max;

    while (n < 50 && scanf("P5 %d %d %d", &w, &h, &max) == 3) {
        struct page *p = &page[n++];
        getchar();
        p->w = w;
        p->d = malloc(w * (h + 20));
        fread(p->d, w, h, stdin);
        while (h > 300) {
            for (x = 0; x < w && p->d[(h - 1) * w + x] >= 0xc0; x++) ;
            if (x < w) break;
            h--;
        }
        memset(p->d + h * w, 255, 20 * w);
        p->h = h + 20;
        if (p->h > high) high = p->h;
    }
    if (argc > 2) {
        for (i = 0; i < n; i++) {
            char name[200];
            FILE *f;
            sprintf(name, "%s%d.pgm", argv[2], i + 1);
            f = fopen(name, "w");
            fprintf(f, "P5\n%d %d\n255\n", page[i].w, page[i].h);
            fwrite(page[i].d, page[i].w, page[i].h, f);
            fclose(f);
        }
        return n == 0;
    }
    printf("%%!PS-Adobe-2.0\n%%%%Title: Received fax\n%%%%Pages: %d\n%%%%BoundingBox: 0 0 612 %d\n%%%%EndComments\n",
        n, (int)(high * r));
    for (i = 0; i < n; i++) {
        struct page *p = &page[i];
        printf("%%%%Page: %d %d\ngsave 0 %d translate %d %d scale /l %d string def\n%d %d 8 [%d 0 0 -%d 0 %d]"
            " {currentfile l readhexstring pop} image\n", i + 1, i + 1, (int)((high - p->h) * r),
            (int)(p->w * r), (int)(p->h * r), p->w, p->w, p->h, p->w, p->h, p->h);
        for (y = 0; y < p->h; y++) {
            for (x = 0; x < p->w; x++) printf("%02x", p->d[y * p->w + x]);
            putchar('\n');
        }
        printf("grestore showpage\n");
    }
    printf("%%%%EOF\n");
    return n == 0;
}
