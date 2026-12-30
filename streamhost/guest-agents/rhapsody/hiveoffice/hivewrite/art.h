/* Pictures and WordArt in the text. */
#import <AppKit/AppKit.h>
#import "wordart.h"

@interface WordArt : NSObject
{
@public
    NSString *text;
    int face;
    BOOL bold, italic;
    float size;
    Art art;
}
- (void)setText:(NSString *)t;
- (void)takeStyle:(int)i;                     /* one of art_styles */
- (BOOL)readFrom:(NSData *)eps;               /* NO when it is another program's drawing */
- (NSData *)eps;
- (NSBitmapImageRep *)pictureWithin:(NSSize)most size:(NSSize *)points; /* on white; no larger than most */
@end

/* What the text shows for an attached picture. A picture's scale is in its file's name: "Bee@50.tiff" is half size. */
@interface Piece : NSTextAttachmentCell
{
@public
    WordArt *word;    /* nil for other pictures */
    NSImageRep *rep;  /* for paper, and for the screen when there is no other */
    NSBitmapImageRep *onScreen;
    NSSize size;
}
+ (Piece *)pieceFor:(NSTextAttachment *)a;    /* nil when the file is not a picture; it becomes the attachment's cell */
@end

NSAttributedString *attached(NSData *contents, NSString *name);
/* The same picture, larger or smaller. */
NSAttributedString *resized(NSTextAttachment *a, float by);
