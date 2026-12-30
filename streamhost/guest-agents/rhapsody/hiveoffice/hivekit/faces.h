/* The typefaces: the system's own and the ones that come with the program. */
#ifndef FACES_H
#define FACES_H
#import <Foundation/Foundation.h>
#import "outline.h"

NSArray *faceNames(void);
int faceNamed(NSString *name); /* 0 when there is no such face */
/* The font file read, and kept. `slant`: how much to lean the letters, when the face has no italic of its own. */
Font *faceFont(int face, BOOL bold, BOOL italic, float *slant);

/* One line of text from x, its foot at y, y downwards. s may be NULL. Returns the width. */
float faceLine(Font *f, float slant, NSString *text, float size, float spacing, float x, float y, Shape *s);
#endif
