/* What the museum's own programs for Rhapsody share: colours, buttons, headings and menus. */
#ifndef KIT_H
#define KIT_H
#import <AppKit/AppKit.h>

/* The colours of the windows: 0x, then red, green and blue from 00 to ff. */
#define DESK 0x9397a4
#define PANEL 0xc4c7d0
#define BUTTON 0xd8dae1
#define PRESSED 0xaeb3c2
#define EDGE 0x4a4e5c /* the line around a button or a panel */
#define HEADING 0x434a60
#define INK 0x14161e

NSColor *rgb(int hex);
int hexOf(NSColor *c);                       /* the other way */
NSDictionary *look(int hex, float size);     /* the system's font in that colour */
NSDictionary *boldLook(int hex, float size);
void fill(int hex, float x, float y, float w, float h);
void bevel(NSRect r, int light, int dark);   /* light above and to the left, dark below and to the right */
void paintFlipped(NSBitmapImageRep *rep, float x, float y); /* in a flipped view, upper left corner at x, y */
NSBitmapImageRep *newPicture(int w, int h);  /* red, green, blue; w * 3 bytes a row */

/* A row of square icons in one TIFF file of the program. */
void drawIcon(NSString *strip, int side, int icon, float x, float y);

NSButton *toolButton(NSString *strip, int side, int icon, NSString *tip, NSRect r, id target, SEL action, NSView *in);
NSButton *pushButton(NSString *title, NSRect r, id target, SEL action, NSView *in);
NSTextField *label(NSString *text, NSRect r, NSView *in);
NSTextField *field(NSString *text, NSRect r, id target, SEL action, NSView *in);
NSPopUpButton *popup(NSArray *names, NSRect r, id target, SEL action, NSView *in);
NSSlider *slider(float lo, float hi, float now, NSRect r, id target, SEL action, NSView *in);
NSMenu *submenu(NSMenu *bar, NSString *title);
NSMenuItem *item(NSMenu *m, NSString *title, SEL action, NSString *key, id target); /* target may be nil */

@interface ToolCell : NSButtonCell
{
    NSString *strip;
    int side, icon;
    BOOL down;
}
- (void)setStrip:(NSString *)s side:(int)n icon:(int)i;
@end

@interface Heading : NSView
{
    NSString *text;
}
- (void)setStringValue:(NSString *)s;
@end
Heading *heading(NSString *text, NSRect r, NSView *in);

/* A plain panel with a raised edge, or the desk behind the panels. */
@interface Plate : NSView
{
    int colour;
    BOOL raised;
}
- (void)setColour:(int)hex raised:(BOOL)on;
@end
Plate *plate(NSRect r, int hex, BOOL raised, NSView *in);

@interface NSApplication (AppleMenu) /* in this AppKit, not in its headers */
- (void)setAppleMenu:(NSMenu *)m;
@end
#endif
