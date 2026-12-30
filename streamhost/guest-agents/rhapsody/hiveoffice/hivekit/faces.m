/* The typefaces: the system's own and the ones that come with the program. */
#import "faces.h"

/* Name, then the files: plain, bold, italic, bold italic. A name without a folder is in the program. */
#define SYSTEM "/System/Library/Fonts/outline/"
static const char *const faces[][5] = {
    {"Helvetica", SYSTEM "Helvetica", SYSTEM "Helvetica-Bold", SYSTEM "Helvetica-Oblique",
     SYSTEM "Helvetica-BoldOblique"},
    {"Times", SYSTEM "Times-Roman", SYSTEM "Times-Bold", SYSTEM "Times-Italic", SYSTEM "Times-BoldItalic"},
    {"Courier", SYSTEM "Courier", SYSTEM "Courier-Bold", SYSTEM "Courier-Oblique", SYSTEM "Courier-BoldOblique"},
    {"Charcoal", SYSTEM "Charcoal", 0, 0, 0},
    {"League Gothic", "LeagueGothic", 0, 0, 0},
    {"Besley Black", "Besley-Black", 0, 0, 0},
    {"M Plus Rounded", "MPlusRounded-Bold", 0, 0, 0},
    {"Garamond Italic", "EBGaramond-BoldItalic", 0, 0, 0},
    {"Michroma", "Michroma", 0, 0, 0}};
#define FACES ((int)(sizeof faces / sizeof *faces))

NSArray *faceNames(void)
{
    NSMutableArray *a = [NSMutableArray array];
    int i;
    for (i = 0; i < FACES; i++)
        [a addObject:[NSString stringWithCString:faces[i][0]]];
    return a;
}

int faceNamed(NSString *name)
{
    int i;
    for (i = FACES - 1; i > 0 && ![name isEqual:[NSString stringWithCString:faces[i][0]]]; i--)
        ;
    return i;
}

Font *faceFont(int face, BOOL bold, BOOL italic, float *slant)
{
    static Font *kept[FACES][4];
    int style = (bold ? 1 : 0) + (italic ? 2 : 0);
    const char *file;
    if (face < 0 || face >= FACES)
        face = 0;
    *slant = italic && !faces[face][3] ? .22 : 0;
    if (!faces[face][1 + style])
        style = 0;
    file = faces[face][1 + style];
    if (!kept[face][style]) {
        NSString *path = [NSString stringWithCString:file];
        if (*file != '/')
            path = [[NSBundle mainBundle] pathForResource:path ofType:@"ttf"];
        if (path)
            kept[face][style] = font_open([path fileSystemRepresentation]);
        if (!kept[face][style] && face) /* rather another face than no text */
            return faceFont(0, bold, italic, slant);
    }
    return kept[face][style];
}

float faceLine(Font *f, float slant, NSString *text, float size, float spacing, float x, float y, Shape *s)
{
    int i, n = [text length], from = s ? s->n : 0;
    float at = x;
    if (!f)
        return 0;
    for (i = 0; i < n; i++) {
        int c = [text characterAtIndex:i];
        at += font_letter(f, c, size, at, y, s) + spacing;
        if (i + 1 < n)
            at += font_kern(f, c, [text characterAtIndex:i + 1], size);
    }
    if (s && slant)
        for (i = from; i < s->n; i++)
            s->p[i].x += (y - s->p[i].y) * slant;
    return at - x;
}
