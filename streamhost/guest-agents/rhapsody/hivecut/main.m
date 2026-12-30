/* HiveCut, a multi-track video editor for Rhapsody DR2. The window, the menus and the commands. */
#import "app.h"
#import <math.h>
#import <stdlib.h>
#import <string.h>

App *app;

static NSString *const layoutNames[LAYOUTS] = {@"Whole picture", @"Fill the frame", @"Left half", @"Right half",
                                               @"Top left", @"Top right", @"Bottom left", @"Bottom right"};
static NSString *const transitionNames[TRANSITIONS] = {@"Cut", @"Dissolve", @"Wipe"};

NSButton *pushButton(NSString *title, NSRect r, id target, SEL action, NSView *in)
{
    NSButton *b = [[NSButton alloc] initWithFrame:r];
    [b setTitle:title];
    [b setFont:[NSFont systemFontOfSize:10]];
    [b setTarget:target];
    [b setAction:action];
    [[b cell] setHighlightsBy:NSPushInCellMask]; /* the usual white with grey text looks like a button out of use */
    [in addSubview:b];
    return [b autorelease];
}

NSTextField *label(NSString *text, NSRect r, NSView *in)
{
    NSTextField *t = [[NSTextField alloc] initWithFrame:r];
    [t setStringValue:text];
    [t setFont:[NSFont systemFontOfSize:10]];
    [t setBezeled:NO];
    [t setBordered:NO];
    [t setEditable:NO];
    [t setSelectable:NO];
    [t setDrawsBackground:NO];
    [in addSubview:t];
    return [t autorelease];
}

static NSSlider *slider(float lo, float hi, NSRect r, SEL action, NSView *in)
{
    NSSlider *s = [[NSSlider alloc] initWithFrame:r];
    [s setMinValue:lo];
    [s setMaxValue:hi];
    [s setContinuous:YES];
    [s setTarget:app];
    [s setAction:action];
    [in addSubview:s];
    return [s autorelease];
}

static NSPopUpButton *popup(NSString *const *names, int n, NSRect r, SEL action, NSView *in)
{
    NSPopUpButton *p = [[NSPopUpButton alloc] initWithFrame:r pullsDown:NO];
    int i;
    for (i = 0; i < n; i++)
        [p addItemWithTitle:names[i]];
    [p setAutoenablesItems:NO];
    [p setFont:[NSFont systemFontOfSize:10]];
    [p setTarget:app];
    [p setAction:action];
    [in addSubview:p];
    return [p autorelease];
}

static NSMenu *submenu(NSMenu *bar, NSString *title)
{
    NSMenu *m = [[NSMenu alloc] initWithTitle:title];
    [bar setSubmenu:m forItem:[bar addItemWithTitle:title action:NULL keyEquivalent:@""]];
    return [m autorelease];
}

@interface App (Commands)
- (void)setSnap:(id)sender;
- (void)zoomTo:(id)sender;
- (void)zoomToFit:(id)sender;
- (void)tune:(id)sender;
- (void)choose:(id)sender;
- (void)retitle:(id)sender;
- (void)start:(id)sender;
- (void)end:(id)sender;
- (void)back:(id)sender;
- (void)forward:(id)sender;
- (void)previousCut:(id)sender;
- (void)nextCut:(id)sender;
- (void)split:(id)sender;
- (void)deleteClips:(id)sender;
- (void)undo:(id)sender;
- (void)redo:(id)sender;
- (void)addTitle:(id)sender;
- (void)refreshWindowTitle;
- (void)setWindowSize:(BOOL)large;
- (void)arrange;
@end

@interface NSApplication (AppleMenu) /* in this AppKit, not in its headers */
- (void)setAppleMenu:(NSMenu *)m;
@end

@implementation App

/* ---- building ---- */

- (void)buildMenus
{
    NSMenu *bar = [[NSMenu alloc] initWithTitle:@"HiveCut"], *m;
    m = submenu(bar, @""); /* AppKit draws the apple and adds the system's own items */
    [m addItemWithTitle:@"About HiveCut" action:@selector(about:) keyEquivalent:@""];
    [NSApp setAppleMenu:m];
    m = submenu(bar, @"File");
    [m addItemWithTitle:@"New" action:@selector(newProject:) keyEquivalent:@"n"];
    [m addItemWithTitle:@"Open..." action:@selector(open:) keyEquivalent:@"o"];
    [m addItemWithTitle:@"Open the Demo" action:@selector(openDemo:) keyEquivalent:@""];
    [m addItemWithTitle:@"Save" action:@selector(save:) keyEquivalent:@"s"];
    [m addItemWithTitle:@"Save As..." action:@selector(saveAs:) keyEquivalent:@"S"];
    [m addItemWithTitle:@"Import Movie..." action:@selector(importMovie:) keyEquivalent:@"I"];
    [m addItemWithTitle:@"Make Movie..." action:@selector(makeMovie:) keyEquivalent:@"m"];
    [m addItemWithTitle:@"Quit HiveCut" action:@selector(terminate:) keyEquivalent:@"q"];
    m = submenu(bar, @"Edit");
    /* NSWindow has an undo: of its own and would take these two from the responder chain. */
    [[m addItemWithTitle:@"Undo" action:@selector(undo:) keyEquivalent:@"z"] setTarget:self];
    [[m addItemWithTitle:@"Redo" action:@selector(redo:) keyEquivalent:@"Z"] setTarget:self];
    [m addItemWithTitle:@"Cut" action:@selector(cut:) keyEquivalent:@"x"];
    [m addItemWithTitle:@"Copy" action:@selector(copy:) keyEquivalent:@"c"];
    [m addItemWithTitle:@"Paste at Playhead" action:@selector(paste:) keyEquivalent:@"v"];
    [m addItemWithTitle:@"Select All" action:@selector(selectAll:) keyEquivalent:@"a"];
    m = submenu(bar, @"Clip");
    [m addItemWithTitle:@"Add to Timeline" action:@selector(insertSelected:) keyEquivalent:@"i"];
    [m addItemWithTitle:@"Add Title" action:@selector(addTitle:) keyEquivalent:@"t"];
    [m addItemWithTitle:@"Split at Playhead" action:@selector(split:) keyEquivalent:@"b"];
    [m addItemWithTitle:@"Delete" action:@selector(deleteClips:) keyEquivalent:@""];
    [m addItemWithTitle:@"Delete and Close Gap" action:@selector(rippleDelete:) keyEquivalent:@"d"];
    [m addItemWithTitle:@"Unlink Picture and Sound" action:@selector(unlinkClips:) keyEquivalent:@"u"];
    m = submenu(bar, @"View");
    [m addItemWithTitle:@"Zoom In" action:@selector(zoomIn:) keyEquivalent:@"+"];
    [m addItemWithTitle:@"Zoom Out" action:@selector(zoomOut:) keyEquivalent:@"-"];
    [m addItemWithTitle:@"Whole Project" action:@selector(zoomToFit:) keyEquivalent:@"0"];
    [m addItemWithTitle:@"Large or Small Window" action:@selector(changeSize:) keyEquivalent:@"l"];
    [m addItemWithTitle:@"Play or Stop" action:@selector(togglePlay:) keyEquivalent:@"p"];
    [NSApp setMainMenu:bar];
}

- (void)about:(id)sender
{
    NSRunAlertPanel(@"HiveCut", @"A multi-track video editor, written for the Kernel Hive's Rhapsody DR2 in 2026. "
                                @"Its source is open in ProjectBuilder on this machine.", @"OK", nil, nil);
}

- (void)build
{
    project = (Edit *)calloc(1, sizeof(Edit));
    preview = (Edit *)calloc(1, sizeof(Edit));
    shown = project;
    snap = YES;
    undo = [[NSMutableArray alloc] init];
    redo = [[NSMutableArray alloc] init];
    player = [[Player alloc] init];
    [self buildMenus];
    [self buildWindow];
}

#define GAP 6       /* between the panels */
#define PAD 8       /* between a panel's edge and what is in it */
#define HEAD 20     /* the height of a panel's heading */
#define INSPECTOR 216
#define BUTTONS 316 /* the counter and the monitor's five buttons */
#define TOOLS 24    /* the height of a row of buttons */
#define ZOOM 300
#define NAMES 108 /* the width of the tracks' names */

- (NSView *)group:(NSSize)s
{
    NSView *v = [[NSView alloc] initWithFrame:NSMakeRect(0, 0, s.width, s.height)];
    [[window contentView] addSubview:v];
    return [v autorelease];
}

- (Heading *)heading:(NSString *)text
{
    Heading *h = [[Heading alloc] initWithFrame:NSMakeRect(0, 0, 10, HEAD)];
    [h setStringValue:text];
    [desk addSubview:h];
    return [h autorelease];
}

- (void)buildWindow
{
    NSView *v;
    float y;

    window = [[NSWindow alloc] initWithContentRect:NSMakeRect(20, 20, 880, 800)
                                         styleMask:NSTitledWindowMask | NSMiniaturizableWindowMask | NSResizableWindowMask
                                           backing:NSBackingStoreBuffered defer:NO];
    [window setReleasedWhenClosed:NO];
    [window setMinSize:NSMakeSize(740, 640)];
    desk = [[Desk alloc] initWithFrame:[(NSView *)[window contentView] frame]];
    [window setContentView:desk];
    v = desk;

    /* the library */
    clipsHead = [self heading:@"Clips: drag one to a track"];
    libraryScroll = [[NSScrollView alloc] initWithFrame:NSMakeRect(0, 0, 200, 200)];
    [libraryScroll setHasVerticalScroller:YES];
    [libraryScroll setBorderType:NSBezelBorder];
    library = [[Library alloc] initWithFrame:NSMakeRect(0, 0, 100, 100)];
    [libraryScroll setDocumentView:library];
    [v addSubview:libraryScroll];
    importButton = toolButton(IMPORT_ICON, @"Import...", @"Add a movie file to the clips", NSMakeRect(0, 0, 90, TOOLS),
                              @selector(importMovie:), v);

    /* the monitor and its buttons */
    what = [self heading:@"Timeline"];
    monitor = [[Monitor alloc] initWithFrame:NSMakeRect(0, 0, CW, CH)];
    [v addSubview:monitor];
    transport = [self group:NSMakeSize(BUTTONS, TOOLS)];
    clock = [[Counter alloc] initWithFrame:NSMakeRect(0, 0, 110, TOOLS)];
    [clock setToolTip:@"Hours, minutes, seconds and frames"];
    [transport addSubview:clock];
    toolButton(START_ICON, @"", @"To the start", NSMakeRect(118, 0, 30, TOOLS), @selector(start:), transport);
    toolButton(BEFORE_ICON, @"", @"To the cut before", NSMakeRect(150, 0, 30, TOOLS), @selector(previousCut:), transport);
    playButton = toolButton(PLAY_ICON, @"Play", @"Play or stop (space bar)", NSMakeRect(182, 0, 70, TOOLS),
                            @selector(togglePlay:), transport);
    toolButton(AFTER_ICON, @"", @"To the next cut", NSMakeRect(254, 0, 30, TOOLS), @selector(nextCut:), transport);
    toolButton(END_ICON, @"", @"To the end", NSMakeRect(286, 0, 30, TOOLS), @selector(end:), transport);

    /* the inspector */
    v = inspector = [self group:NSMakeSize(INSPECTOR, 206)];
    inspectorHead = [self heading:@"Selected clip"];
    y = 185;
    label(@"Place", NSMakeRect(0, y + 3, 60, 14), v);
    layout = popup(layoutNames, LAYOUTS, NSMakeRect(62, y, INSPECTOR - 62, 21), @selector(choose:), v);
    y -= 27;
    label(@"Begins with", NSMakeRect(0, y + 3, 62, 14), v);
    transition = popup(transitionNames, TRANSITIONS, NSMakeRect(62, y, INSPECTOR - 62, 21), @selector(choose:), v);
    y -= 26;
    levelLabel = label(@"", NSMakeRect(0, y + 1, 92, 14), v);
    level = slider(0, 100, NSMakeRect(94, y, INSPECTOR - 94, 16), @selector(tune:), v);
    y -= 23;
    volumeLabel = label(@"", NSMakeRect(0, y + 1, 92, 14), v);
    volume = slider(0, 200, NSMakeRect(94, y, INSPECTOR - 94, 16), @selector(tune:), v);
    y -= 23;
    fadeInLabel = label(@"", NSMakeRect(0, y + 1, 92, 14), v);
    fadeIn = slider(0, 90, NSMakeRect(94, y, INSPECTOR - 94, 16), @selector(tune:), v);
    y -= 23;
    fadeOutLabel = label(@"", NSMakeRect(0, y + 1, 92, 14), v);
    fadeOut = slider(0, 90, NSMakeRect(94, y, INSPECTOR - 94, 16), @selector(tune:), v);
    y -= 28;
    label(@"Title text", NSMakeRect(0, y + 3, 62, 14), v);
    titleText = [[NSTextField alloc] initWithFrame:NSMakeRect(62, y, INSPECTOR - 62, 21)];
    [titleText setFont:[NSFont systemFontOfSize:11]];
    [titleText setTarget:self];
    [titleText setAction:@selector(retitle:)];
    [titleText setDelegate:self];
    [v addSubview:titleText];
    y -= 34;
    toolButton(TITLE_ICON, @"Add Title", @"Put a title at the playhead", NSMakeRect(0, y, INSPECTOR / 2 - 3, TOOLS),
               @selector(addTitle:), v);
    toolButton(MAKE_ICON, @"Make Movie...", @"Write the project as one QuickTime movie",
               NSMakeRect(INSPECTOR / 2 + 3, y, INSPECTOR / 2 - 3, TOOLS), @selector(makeMovie:), v);

    /* the tools above the timeline */
    timelineHead = [self heading:@"Tracks"];
    v = editTools = [self group:NSMakeSize(342, TOOLS)];
    toolButton(SPLIT_ICON, @"Split", @"Cut the clip in two at the playhead", NSMakeRect(0, 0, 62, TOOLS),
               @selector(split:), v);
    toolButton(DELETE_ICON, @"Delete", @"Remove the selected clips", NSMakeRect(64, 0, 68, TOOLS),
               @selector(deleteClips:), v);
    toolButton(UNDO_ICON, @"Undo", @"Take back the last change", NSMakeRect(140, 0, 64, TOOLS), @selector(undo:), v);
    toolButton(REDO_ICON, @"Redo", @"Make that change again", NSMakeRect(206, 0, 64, TOOLS), @selector(redo:), v);
    snapButton = toolButton(SNAP_ICON, @"Snap", @"Dragged clips catch on the edges of others",
                            NSMakeRect(278, 0, 64, TOOLS), @selector(setSnap:), v);
    [snapButton setButtonType:NSPushOnPushOffButton];
    [snapButton setState:snap];
    v = zoomTools = [self group:NSMakeSize(ZOOM, TOOLS)];
    toolButton(OUT_ICON, @"", @"Show more of the timeline", NSMakeRect(0, 0, 28, TOOLS), @selector(zoomOut:), v);
    zoom = slider(0, 1, NSMakeRect(32, 4, 118, 16), @selector(zoomTo:), v);
    toolButton(IN_ICON, @"", @"Show the timeline larger", NSMakeRect(154, 0, 28, TOOLS), @selector(zoomIn:), v);
    toolButton(WHOLE_ICON, @"Whole Project", @"Fit the whole project in the window", NSMakeRect(188, 0, 112, TOOLS),
               @selector(zoomToFit:), v);

    /* the timeline */
    timelineScroll = [[NSScrollView alloc] initWithFrame:NSMakeRect(0, 0, 400, 300)];
    [timelineScroll setHasHorizontalScroller:YES];
    [timelineScroll setBorderType:NSBezelBorder];
    timeline = [[Timeline alloc] initWithFrame:NSMakeRect(0, 0, 400, 300)];
    [timelineScroll setDocumentView:timeline];
    [[window contentView] addSubview:timelineScroll];
    heads = [[TrackHeads alloc] initWithFrame:NSMakeRect(0, 0, NAMES, 300)];
    [[window contentView] addSubview:heads];

    [self setWindowSize:![[NSUserDefaults standardUserDefaults] boolForKey:@"SmallWindow"]];
    [self arrange];
    [window setDelegate:self];
    [self selectionChanged];
    [self refreshWindowTitle];
}

/* Large shows the picture at twice its size. Small leaves room for other windows. */
- (void)setWindowSize:(BOOL)large
{
    NSRect screen = [[NSScreen mainScreen] frame], r;
    BOOL wide = screen.size.width >= 1500;
    float w = !wide ? screen.size.width - 14 : large ? 1480 : 880, h = screen.size.height - 52;
    float most = wide && !large ? 800 : 1100;
    if (h > most)
        h = most;
    r = NSMakeRect(!wide ? 4 : large ? 12 : screen.size.width - w - 8, screen.size.height - h - 46, w, h);
    [window setFrame:[NSWindow frameRectForContentRect:r styleMask:[window styleMask]] display:YES];
}

/* Every part's place for the window's present size. The picture takes what the library, the inspector and the
 * lowest useful timeline leave it, and keeps its shape; the tracks get the rest of the height. */
- (void)arrange
{
    NSSize s = [desk bounds].size;
    float top = s.height - GAP, spare = s.width - INSPECTOR - 6 * PAD - 4 * GAP, tl, mw, mh, lw, x, y, h;
    NSRect c;
    tl = s.height * 0.36;
    if (tl < 290)
        tl = 290;
    mh = s.height - tl - 3 * GAP - 2 * HEAD - 2 * TOOLS - 6 * PAD;
    if (mh < 180)
        mh = 180;
    mw = floor(mh * CW / CH / 4) * 4;
    if (mw > spare - 134)
        mw = floor((spare - 134) / 4) * 4;
    mh = floor(mw * CH / CW);
    lw = spare - mw;

    /* the three panels above, all as high as the monitor and its buttons need, or the inspector */
    y = MAX(mh, 206 - TOOLS - PAD);
    h = HEAD + y + TOOLS + 3 * PAD;
    x = GAP;
    [desk setPanel:0 to:NSMakeRect(x, top - h, lw + 2 * PAD, h)];
    [clipsHead setFrame:NSMakeRect(x + 1, top - HEAD, lw + 2 * PAD - 2, HEAD - 1)];
    [libraryScroll setFrame:NSMakeRect(x + PAD, top - HEAD - PAD - y, lw, y)];
    [importButton setFrameOrigin:NSMakePoint(x + PAD, top - h + PAD)];
    x += lw + 2 * PAD + GAP;
    [desk setPanel:1 to:NSMakeRect(x, top - h, mw + 2 * PAD, h)];
    [what setFrame:NSMakeRect(x + 1, top - HEAD, mw + 2 * PAD - 2, HEAD - 1)];
    [monitor setFrame:NSMakeRect(x + PAD, top - HEAD - PAD - mh, mw, mh)];
    [transport setFrameOrigin:NSMakePoint(x + PAD + floor((mw - BUTTONS) / 2), top - h + PAD)];
    x += mw + 2 * PAD + GAP;
    [desk setPanel:2 to:NSMakeRect(x, top - h, INSPECTOR + 2 * PAD, h)];
    [inspectorHead setFrame:NSMakeRect(x + 1, top - HEAD, INSPECTOR + 2 * PAD - 2, HEAD - 1)];
    [inspector setFrameOrigin:NSMakePoint(x + PAD, top - HEAD - PAD - 206)];

    /* the tracks */
    top -= h + GAP;
    x = GAP + PAD;
    [desk setPanel:3 to:NSMakeRect(GAP, GAP, s.width - 2 * GAP, top - GAP)];
    [timelineHead setFrame:NSMakeRect(GAP + 1, top - HEAD, s.width - 2 * GAP - 2, HEAD - 1)];
    y = top - HEAD - PAD - TOOLS;
    [editTools setFrameOrigin:NSMakePoint(x, y)];
    [zoomTools setFrameOrigin:NSMakePoint(s.width - x - ZOOM, y)];
    tl = y - 2 * PAD - GAP;
    [timelineScroll setFrame:NSMakeRect(x + NAMES, GAP + PAD, s.width - 2 * x - NAMES, tl)];
    c = [[timelineScroll contentView] frame]; /* the names stand level with the tracks */
    y = [timelineScroll isFlipped] ? c.origin.y : tl - NSMaxY(c);
    [heads setFrame:NSMakeRect(x, GAP + PAD + tl - y - c.size.height, NAMES, c.size.height)];
    [library resize];
    [timeline resize];
    [desk setNeedsDisplay:YES];
}

- (void)windowDidResize:(NSNotification *)n
{
    [self arrange];
    if (fitted)
        [self zoomToFit:self];
    else
        [timeline revealPlayhead];
}

- (void)changeSize:(id)sender
{
    NSUserDefaults *d = [NSUserDefaults standardUserDefaults];
    [self setWindowSize:[window frame].size.width < 1200];
    [d setBool:[window frame].size.width < 1200 forKey:@"SmallWindow"];
    [d synchronize];
}

/* ---- media and the library ---- */

- (void)addItem:(int)m in:(int)from length:(int)len name:(const char *)name
{
    Item *it = &items[itemCount];
    if (m < 0 || itemCount == 128 || from >= media[m].len)
        return;
    it->media = m;
    it->in = from;
    it->len = len < 1 || from + len > media[m].len ? media[m].len - from : len;
    it->silent = !media[m].movie->rate;
    strncpy(it->name, name, sizeof it->name - 1);
    itemCount++;
}

/* Library.txt, one clip a line: file, first second, last second, name[, silent] */
- (void)loadFolder:(NSString *)folder
{
    FILE *f = fopen([[folder stringByAppendingPathComponent:@"Library.txt"] fileSystemRepresentation], "r");
    char line[256];
    while (f && fgets(line, sizeof line, f)) {
        char file[64], name[48], more[16];
        double a, b;
        int n;
        more[0] = 0;
        n = sscanf(line, "%63[^,], %lf, %lf, %47[^,\n], %15[a-z]", file, &a, &b, name, more);
        if (n < 4 || line[0] == '#')
            continue;
        n = itemCount;
        [self addItem:media_add([[folder stringByAppendingPathComponent:[NSString stringWithCString:file]]
                          fileSystemRepresentation])
                   in:(int)(a * FPS + 0.5)
               length:(int)((b - a) * FPS + 0.5)
                 name:name];
        if (itemCount > n && !strcmp(more, "silent"))
            items[n].silent = 1;
    }
    if (f)
        fclose(f);
    [library resize];
}

- (void)importFile:(NSString *)file
{
    int m = media_add([file fileSystemRepresentation]), n = itemCount;
    if (m < 0) {
        NSRunAlertPanel(@"HiveCut", @"%@ is not a movie this program can read. It takes QuickTime movies with "
                                    @"Cinepak pictures and 16-bit sound.", @"OK", nil, nil, [file lastPathComponent]);
        return;
    }
    [self addItem:m in:0 length:media[m].len name:[[[file lastPathComponent] stringByDeletingPathExtension] cString]];
    [library resize];
    if (itemCount > n) {
        library->selected = n;
        [library scrollPoint:NSMakePoint(0, 100000)];
        [self showItem:n];
    }
}

- (void)importMovie:(id)sender
{
    NSOpenPanel *p = [NSOpenPanel openPanel];
    if ([p runModalForDirectory:nil file:nil types:[NSArray arrayWithObject:@"mov"]])
        [self importFile:[p filename]];
}

/* The shortest clip of the library that holds the frame where this one starts. */
- (const char *)nameOf:(const Clip *)c
{
    int i, best = -1, middle = c->in + c->len / 2;
    for (i = 0; i < itemCount; i++) /* the shortest part of the library that holds the clip's middle */
        if (items[i].media == c->media && middle >= items[i].in &&
            middle < items[i].in + items[i].len &&
            (best < 0 || items[i].len < items[best].len))
            best = i;
    return best < 0 ? media[c->media].file : items[best].name;
}

/* ---- what the monitor shows ---- */

- (int)frame
{
    return at[shown == preview];
}

- (void)refreshClock
{
    [clock setFrames:[self frame]];
}

- (void)showPlaying:(BOOL)on
{
    [(ToolCell *)[playButton cell] setIcon:on ? STOP_ICON : PLAY_ICON];
    [playButton setTitle:on ? @"Stop" : @"Play"];
    [playButton setNeedsDisplay:YES];
}

- (void)goTo:(int)frame
{
    [player stop];
    [self showFrame:frame];
}

/* The same while the player runs: only the player itself calls this. */
- (void)showFrame:(int)frame
{
    int k = shown == preview, old = at[k], end = edit_length(shown);
    frame = frame > end ? end : frame < 0 ? 0 : frame;
    at[k] = frame;
    [monitor show];
    [self refreshClock];
    if (shown == project && old != frame) {
        [timeline movePlayheadFrom:old to:frame];
        [timeline revealPlayhead];
    }
}

- (void)showProject
{
    [player stop];
    if (shown == project)
        return;
    shown = project;
    library->selected = -1;
    [library setNeedsDisplay:YES];
    [self refreshWindowTitle];
    [monitor show];
    [self refreshClock];
}

- (void)showItem:(int)i
{
    Clip c;
    Item *it = &items[i];
    [player stop];
    memset(&c, 0, sizeof c);
    preview->n = 0;
    c.media = it->media;
    c.in = it->in;
    c.len = it->len;
    c.level = 100;
    if (media[it->media].movie->w) {
        c.track = 2;
        edit_add(preview, &c);
    }
    if (!it->silent) {
        c.track = 3;
        edit_add(preview, &c);
    }
    shown = preview;
    at[1] = 0;
    [what setStringValue:[NSString stringWithFormat:@"Clip: %s", it->name]];
    [player play];
}

- (void)togglePlay:(id)sender
{
    if (player->playing)
        [player stop];
    else
        [player play];
}

- (void)start:(id)sender
{
    [self goTo:0];
}

- (void)end:(id)sender
{
    [self goTo:edit_length(shown)];
}

- (void)back:(id)sender
{
    [self goTo:[self frame] - 1];
}

- (void)forward:(id)sender
{
    [self goTo:[self frame] + 1];
}

- (void)jump:(int)way
{
    int i, now, best;
    now = [self frame];
    best = way < 0 ? 0 : edit_length(shown);
    for (i = 0; i < shown->n * 2; i++) {
        const Clip *c = &shown->c[i / 2];
        int f = i & 1 ? c->start + c->len : c->start;
        if (way < 0 ? f < now && f > best : f > now && f < best)
            best = f;
    }
    [self goTo:best];
}

- (void)previousCut:(id)sender
{
    [self jump:-1];
}

- (void)nextCut:(id)sender
{
    [self jump:1];
}

/* ---- changes and Undo ---- */

- (void)refreshWindowTitle
{
    NSString *n = path ? [[path lastPathComponent] stringByDeletingPathExtension] : @"Untitled";
    [window setTitle:[NSString stringWithFormat:@"HiveCut - %@", n]];
    if (shown == project)
        [what setStringValue:[NSString stringWithFormat:@"Timeline: %@", n]];
}

- (NSData *)snapshot
{
    return [NSData dataWithBytes:project length:sizeof(Edit) - (MAXCLIPS - project->n) * sizeof(Clip)];
}

- (void)restore:(NSData *)d
{
    [d getBytes:project];
}

- (void)keep
{
    tuning = nil;
    [undo addObject:[self snapshot]];
    if ([undo count] > 60)
        [undo removeObjectAtIndex:0];
    [redo removeAllObjects];
}

- (void)changed
{
    int end = edit_length(project);
    [player stop];
    if (at[0] > end)
        at[0] = end;
    [timeline resize];
    [heads setNeedsDisplay:YES];
    if (shown != project)
        [self showProject];
    else
        [monitor show];
    [self refreshClock];
    [self selectionChanged];
    [window setDocumentEdited:YES];
}

- (void)undo:(id)sender
{
    if (![undo count])
        return;
    [redo addObject:[self snapshot]];
    [self restore:[undo lastObject]];
    [undo removeLastObject];
    [self changed];
}

- (void)redo:(id)sender
{
    if (![redo count])
        return;
    [undo addObject:[self snapshot]];
    [self restore:[redo lastObject]];
    [redo removeLastObject];
    [self changed];
}

/* ---- the inspector ---- */

/* The first selected clip that has a picture (sound NO) or sound (YES), or nothing. */
- (Clip *)selected:(BOOL)sound
{
    int i;
    for (i = 0; i < project->n; i++)
        if (project->c[i].selected && (project->c[i].track >= PICTURES) == sound)
            return &project->c[i];
    return 0;
}

- (void)refreshSliders
{
    Clip *p = [self selected:NO], *s = [self selected:YES], *any = p ? p : s;
    [level setEnabled:p != 0];
    [volume setEnabled:s != 0];
    [fadeIn setEnabled:any != 0];
    [fadeOut setEnabled:any != 0];
    [level setIntValue:p ? p->level : 100];
    [volume setIntValue:s ? s->level : 100];
    [fadeIn setIntValue:any ? any->fade_in : 0];
    [fadeOut setIntValue:any ? any->fade_out : 0];
    [levelLabel setStringValue:[NSString stringWithFormat:@"Opacity %d %%", p ? p->level : 100]];
    [volumeLabel setStringValue:[NSString stringWithFormat:@"Volume %d %%", s ? s->level : 100]];
    [fadeInLabel setStringValue:[NSString stringWithFormat:@"Fade in %.1f s", any ? any->fade_in / (float)FPS : 0]];
    [fadeOutLabel setStringValue:[NSString stringWithFormat:@"Fade out %.1f s", any ? any->fade_out / (float)FPS : 0]];
}

- (void)selectionChanged
{
    Clip *p = [self selected:NO];
    BOOL title = p && p->media == TITLE;
    int i, n = title ? 2 : LAYOUTS;
    tuning = nil;
    if ([layout numberOfItems] != n) {
        [layout removeAllItems];
        for (i = 0; i < n; i++)
            [layout addItemWithTitle:!title ? layoutNames[i] : i ? (NSString *)@"Lower third" : (NSString *)@"Centred"];
    }
    [layout setEnabled:p != 0];
    [transition setEnabled:p != 0];
    [layout selectItemAtIndex:!p ? 0 : title ? p->layout != FULL : p->layout];
    [transition selectItemAtIndex:p ? p->transition : 0];
    [titleText setEditable:title];
    [titleText setStringValue:title ? [NSString stringWithCString:p->text] : @""];
    [self refreshSliders];
}

- (void)tune:(id)sender
{
    int i, v = [sender intValue];
    if (![self selected:NO] && ![self selected:YES])
        return;
    if (tuning != sender) {
        [self keep];
        tuning = sender;
    }
    [player stop];
    for (i = 0; i < project->n; i++) {
        Clip *c = &project->c[i];
        if (!c->selected)
            continue;
        if ((sender == level && c->track < PICTURES) || (sender == volume && c->track >= PICTURES))
            c->level = v;
        else if (sender == fadeIn)
            c->fade_in = MIN(v, c->len / 2);
        else if (sender == fadeOut)
            c->fade_out = MIN(v, c->len / 2);
    }
    [self refreshSliders];
    [timeline setNeedsDisplay:YES];
    if (shown == project)
        [monitor show];
    [window setDocumentEdited:YES];
}

- (void)choose:(id)sender
{
    int i, v = [sender indexOfSelectedItem];
    if (![self selected:NO])
        return;
    [self keep];
    for (i = 0; i < project->n; i++) {
        Clip *c = &project->c[i];
        if (!c->selected || c->track >= PICTURES)
            continue;
        if (sender == layout)
            c->layout = c->media == TITLE && v ? BOTTOM_LEFT : v;
        else {
            c->transition = v;
            c->trans_len = MIN(20, c->len / 2);
        }
    }
    [self changed];
}

- (void)retitle:(id)sender
{
    Clip *p = [self selected:NO];
    const char *s = [[titleText stringValue] lossyCString];
    if (!p || p->media != TITLE || !strncmp(p->text, s, sizeof p->text - 1))
        return;
    if (tuning != titleText) {
        [self keep];
        tuning = titleText;
        p = [self selected:NO];
    }
    memset(p->text, 0, sizeof p->text);
    strncpy(p->text, s, sizeof p->text - 1);
    [timeline setNeedsDisplay:YES];
    if (shown == project)
        [monitor show];
    [window setDocumentEdited:YES];
}

- (void)controlTextDidChange:(NSNotification *)n
{
    [self retitle:titleText];
}

/* ---- editing ---- */

- (int)snapped:(int)frame except:(int)link
{
    int i, best = frame, near = (int)(8 / timeline->scale) + 1;
    if (!snap)
        return frame;
    for (i = -2; i < project->n * 2; i++) {
        int f = i == -2 ? 0 : at[0];
        if (i >= 0) {
            const Clip *c = &project->c[i / 2];
            if ((link > 0 && c->link == link) || i / 2 == -2 - link || (link == -1000 && c->selected))
                continue;
            f = i & 1 ? c->start + c->len : c->start;
        }
        if (abs(f - frame) < near) {
            near = abs(f - frame);
            best = f;
        }
    }
    return best;
}

- (int)insertItem:(int)i at:(int)frame track:(int)track
{
    Item *it = &items[i];
    Clip c;
    int picture = media[it->media].movie->w && track < PICTURES;
    int sound = !it->silent && media[it->media].movie->rate;
    if (!picture && !sound)
        return frame;
    [self keep];
    edit_select(project, -1, 0);
    memset(&c, 0, sizeof c);
    c.media = it->media;
    c.start = frame;
    c.in = it->in;
    c.len = it->len;
    c.level = 100;
    c.selected = 1;
    if (picture && sound)
        c.link = ++project->next_link;
    if (picture) {
        c.track = track;
        edit_add(project, &c);
    }
    if (sound) { /* V1 goes with A1, V2 with A2, V3 with A3 */
        c.track = track < PICTURES ? 2 * PICTURES - 1 - track : track;
        edit_add(project, &c);
    }
    [self changed];
    return frame + it->len;
}

- (void)appendItem:(int)i
{
    int to = [self insertItem:i at:at[0] track:2];
    [self goTo:to];
}

- (void)insertSelected:(id)sender
{
    if (library->selected >= 0 && library->selected < itemCount)
        [self appendItem:library->selected];
}

- (void)addTitle:(id)sender
{
    Clip c;
    [self keep];
    edit_select(project, -1, 0);
    memset(&c, 0, sizeof c);
    c.media = TITLE;
    c.start = at[0];
    c.len = 3 * FPS;
    c.level = 100;
    c.fade_in = c.fade_out = 10;
    c.selected = 1;
    strcpy(c.text, "New title");
    edit_add(project, &c);
    [self changed];
    [self goTo:at[0] + 15];
    [window makeFirstResponder:titleText];
    [titleText selectText:self];
}

- (void)split:(id)sender
{
    [self showProject];
    [self keep];
    if (edit_split(project, at[0]))
        [self changed];
    else
        [undo removeLastObject];
}

- (BOOL)anySelected
{
    return [self selected:NO] || [self selected:YES];
}

- (void)deleteClips:(id)sender
{
    int i;
    if (![self anySelected])
        return;
    [self keep];
    for (i = project->n - 1; i >= 0; i--)
        if (project->c[i].selected)
            edit_remove(project, i);
    [self changed];
}

- (void)rippleDelete:(id)sender
{
    int i, from = 100000000, to = 0;
    for (i = 0; i < project->n; i++)
        if (project->c[i].selected) {
            from = MIN(from, project->c[i].start);
            to = MAX(to, project->c[i].start + project->c[i].len);
        }
    if (to <= from)
        return;
    [self keep];
    for (i = 0; i < TRACKS; i++) /* the time goes, on every track, so that all stays in step */
        edit_clear_range(project, i, from, to);
    for (i = 0; i < project->n; i++)
        if (project->c[i].start >= to)
            project->c[i].start -= to - from;
    [self changed];
    [self goTo:from];
}

- (void)unlinkClips:(id)sender
{
    int i;
    if (![self anySelected])
        return;
    [self keep];
    for (i = 0; i < project->n; i++)
        if (project->c[i].selected)
            project->c[i].link = 0;
    [self changed];
}

- (void)copy:(id)sender
{
    int i;
    if (![self anySelected])
        return;
    copied = 0;
    for (i = 0; i < project->n && copied < 32; i++)
        if (project->c[i].selected)
            clipboard[copied++] = project->c[i];
}

- (void)cut:(id)sender
{
    [self copy:sender];
    [self deleteClips:sender];
}

- (void)paste:(id)sender
{
    int i, k, first = 100000000, end = 0, base = project->next_link;
    if (!copied)
        return;
    [self showProject];
    [self keep];
    edit_select(project, -1, 0);
    for (i = 0; i < copied; i++)
        first = MIN(first, clipboard[i].start);
    for (i = 0; i < copied; i++) {
        Clip c = clipboard[i];
        c.start += at[0] - first;
        if (c.link) /* a new number, the same for the clips that shared the old one */
            for (k = 0; k <= i; k++)
                if (clipboard[k].link == c.link) {
                    c.link = base + 1 + k;
                    break;
                }
        end = MAX(end, c.start + c.len);
        edit_add(project, &c);
    }
    project->next_link = base + copied;
    [self changed];
    [self goTo:end];
}

- (void)selectAll:(id)sender
{
    int i;
    for (i = 0; i < project->n; i++)
        project->c[i].selected = 1;
    [self selectionChanged];
    [timeline setNeedsDisplay:YES];
}

- (void)setSnap:(id)sender
{
    snap = [sender state] != 0;
}

/* ---- zoom: 0 is 0.05 points a frame, 1 is 12 ---- */

#define ZOOM_LOW 0.05
#define ZOOM_SPAN 240.0

- (void)scaleTo:(double)s
{
    s = s < ZOOM_LOW ? ZOOM_LOW : s > ZOOM_LOW * ZOOM_SPAN ? ZOOM_LOW * ZOOM_SPAN : s;
    [zoom setDoubleValue:log(s / ZOOM_LOW) / log(ZOOM_SPAN)];
    [timeline setScale:s];
}

- (void)zoomTo:(id)sender
{
    fitted = NO;
    [timeline setScale:ZOOM_LOW * exp([sender doubleValue] * log(ZOOM_SPAN))];
}

- (void)zoomIn:(id)sender
{
    fitted = NO;
    [self scaleTo:timeline->scale * 1.5];
}

- (void)zoomOut:(id)sender
{
    fitted = NO;
    [self scaleTo:timeline->scale / 1.5];
}

- (void)zoomToFit:(id)sender
{
    int n = edit_length(project);
    fitted = YES;
    [self scaleTo:([[timeline superview] bounds].size.width - 24) / (n < 10 * FPS ? 10 * FPS : n)];
    [timeline scrollPoint:NSMakePoint(0, 0)];
}

/* ---- files ---- */

static const char *const fields[] = {"track", "start", "in",         "length",  "fadeIn", "fadeOut",
                                     "level", "place", "transition", "overlap", "link"};

static int *field(Clip *c, int i)
{
    int *const p[] = {&c->track, &c->start,  &c->in,         &c->len,       &c->fade_in, &c->fade_out,
                      &c->level, &c->layout, &c->transition, &c->trans_len, &c->link};
    return p[i];
}

- (BOOL)writeProject:(NSString *)file
{
    NSMutableArray *list = [NSMutableArray array], *off = [NSMutableArray array],
                   *names = [NSMutableArray array];
    int i, k;
    for (i = 0; i < project->n; i++) {
        Clip *c = &project->c[i];
        NSMutableDictionary *d = [NSMutableDictionary dictionary];
        for (k = 0; k < 11; k++)
            [d setObject:[NSString stringWithFormat:@"%d", *field(c, k)] forKey:[NSString stringWithCString:fields[k]]];
        if (c->media == TITLE)
            [d setObject:[NSString stringWithCString:c->text] forKey:@"title"];
        else
            [d setObject:[NSString stringWithCString:media[c->media].file] forKey:@"file"];
        [list addObject:d];
    }
    for (i = 0; i < TRACKS; i++) {
        [off addObject:project->muted[i] ? @"1" : @"0"];
        [names addObject:[NSString stringWithCString:project->name[i]]];
    }
    return [[NSDictionary dictionaryWithObjectsAndKeys:@"HiveCut 1", @"format", list, @"clips", off, @"off", names,
                                                       @"names", nil]
        writeToFile:file
         atomically:YES];
}

- (BOOL)openProject:(NSString *)file
{
    NSDictionary *all = [NSDictionary dictionaryWithContentsOfFile:file];
    NSArray *list = [all objectForKey:@"clips"], *off = [all objectForKey:@"off"], *names = [all objectForKey:@"names"];
    Edit *e;
    int i, k, lost = 0;
    if (![[all objectForKey:@"format"] isEqual:@"HiveCut 1"])
        return NO;
    e = (Edit *)calloc(1, sizeof(Edit));
    for (i = 0; i < (int)[off count] && i < TRACKS; i++)
        e->muted[i] = [[off objectAtIndex:i] intValue];
    for (i = 0; i < (int)[names count] && i < TRACKS; i++)
        strncpy(e->name[i], [[names objectAtIndex:i] lossyCString], sizeof e->name[i] - 1);
    for (i = 0; i < (int)[list count] && e->n < MAXCLIPS; i++) {
        NSDictionary *d = [list objectAtIndex:i];
        NSString *title = [d objectForKey:@"title"];
        Clip c;
        memset(&c, 0, sizeof c);
        for (k = 0; k < 11; k++)
            *field(&c, k) = [[d objectForKey:[NSString stringWithCString:fields[k]]] intValue];
        if (title) {
            c.media = TITLE;
            strncpy(c.text, [title lossyCString], sizeof c.text - 1);
        } else {
            for (k = 0; k < media_count; k++)
                if ([[d objectForKey:@"file"] isEqual:[NSString stringWithCString:media[k].file]])
                    break;
            if (k == media_count) {
                lost++;
                continue;
            }
            c.media = k;
        }
        if (c.track < 0 || c.track >= TRACKS || c.start < 0 || c.in < 0 || c.len < 1 || c.layout < 0 ||
            c.layout >= LAYOUTS || c.transition < 0 || c.transition >= TRANSITIONS || c.level < 0 || c.level > 200 ||
            c.fade_in < 0 || c.fade_out < 0 || c.trans_len < 0 || c.len > edit_limit(e, &c)) {
            lost++;
            continue;
        }
        if (c.link > e->next_link)
            e->next_link = c.link;
        edit_add(e, &c);
    }
    [player stop];
    memcpy(project, e, sizeof(Edit));
    free(e);
    [undo removeAllObjects];
    [redo removeAllObjects];
    [path autorelease];
    path = [file copy];
    at[0] = 0;
    shown = project;
    [self changed];
    [self zoomToFit:self];
    [self refreshWindowTitle];
    [window setDocumentEdited:NO];
    if (lost)
        NSRunAlertPanel(@"HiveCut", @"%d clips were left out: their movies are not in the library.", @"OK", nil, nil,
                        lost);
    return YES;
}

/* NO when the user wants to go back and save first. */
- (BOOL)mayDiscard
{
    if (![window isDocumentEdited])
        return YES;
    switch (NSRunAlertPanel(@"HiveCut", @"Save the changes to this project first?", @"Save", @"Don't Save",
                            @"Cancel")) {
    case NSAlertDefaultReturn:
        [self performSelector:@selector(save:) withObject:self];
        return ![window isDocumentEdited];
    case NSAlertAlternateReturn:
        return YES;
    default:
        return NO;
    }
}

- (void)newProject:(id)sender
{
    if (![self mayDiscard])
        return;
    memset(project, 0, sizeof(Edit));
    [undo removeAllObjects];
    [redo removeAllObjects];
    [path autorelease];
    path = nil;
    at[0] = 0;
    [self changed];
    [self zoomToFit:self];
    [self refreshWindowTitle];
    [window setDocumentEdited:NO];
}

- (void)open:(id)sender
{
    NSOpenPanel *p = [NSOpenPanel openPanel];
    if ([self mayDiscard] && [p runModalForDirectory:NSHomeDirectory() file:nil
                                               types:[NSArray arrayWithObject:@"hivecut"]] &&
        ![self openProject:[p filename]])
        NSRunAlertPanel(@"HiveCut", @"%@ is not a HiveCut project.", @"OK", nil, nil, [[p filename] lastPathComponent]);
}

- (void)openDemo:(id)sender
{
    if ([self mayDiscard]) {
        [self openProject:[[NSBundle mainBundle] pathForResource:@"Demo" ofType:@"hivecut"]];
        [path release]; /* Save must not write into the program */
        path = nil;
        [self refreshWindowTitle];
    }
}

- (void)saveAs:(id)sender
{
    NSSavePanel *p = [NSSavePanel savePanel];
    [p setTitle:@"Save Project"];
    [p setRequiredFileType:@"hivecut"];
    if (![p runModalForDirectory:NSHomeDirectory() file:path ? [path lastPathComponent] : @"My Movie"])
        return;
    if (![self writeProject:[p filename]]) {
        NSRunAlertPanel(@"HiveCut", @"The project could not be saved there.", @"OK", nil, nil);
        return;
    }
    [path autorelease];
    path = [[p filename] copy];
    [window setDocumentEdited:NO];
    [self refreshWindowTitle];
}

- (void)save:(id)sender
{
    if (path && [self writeProject:path])
        [window setDocumentEdited:NO];
    else
        [self saveAs:sender];
}

/* ---- Make Movie ---- */

- (void)stopMaking:(id)sender
{
    [NSApp stopModalWithCode:1];
}

- (void)makeMovie:(id)sender
{
    NSSavePanel *p = [NSSavePanel savePanel];
    int f, end = edit_length(project), bad = 0, stopped = 0;
    unsigned char *rgb;
    static short sound[SPF * 2];
    NSString *file;
    NSPanel *panel;
    NSTextField *line;
    NSProgressIndicator *bar;
    NSModalSession s;
    MovieOut *o;
    double began = [NSDate timeIntervalSinceReferenceDate];
    [player stop];
    if (!end) {
        NSRunAlertPanel(@"HiveCut", @"The timeline is empty.", @"OK", nil, nil);
        return;
    }
    [p setTitle:@"Make Movie"];
    [p setRequiredFileType:@"mov"];
    if (![p runModalForDirectory:NSHomeDirectory() file:@"My Movie"])
        return;
    file = [[[p filename] retain] autorelease];
    for (f = 0; f < media_count; f++) /* writing over a movie that is being read would lose both */
        if (!strcmp(media[f].file, [[file lastPathComponent] fileSystemRepresentation])) {
            NSRunAlertPanel(@"HiveCut", @"A clip in the library has that name. Choose another one.", @"OK", nil, nil);
            return;
        }
    o = movie_create([file fileSystemRepresentation], CW, CH, FPS, RATE, 24);
    if (!o) {
        NSRunAlertPanel(@"HiveCut", @"The movie could not be written there.", @"OK", nil, nil);
        return;
    }
    panel = [[NSPanel alloc] initWithContentRect:NSMakeRect(0, 0, 340, 96) styleMask:NSTitledWindowMask
                                         backing:NSBackingStoreBuffered defer:NO];
    [panel setTitle:@"Making the Movie"];
    line = label(@"", NSMakeRect(16, 66, 308, 16), [panel contentView]);
    bar = [[NSProgressIndicator alloc] initWithFrame:NSMakeRect(16, 44, 308, 16)];
    [bar setIndeterminate:NO];
    [bar setMinValue:0];
    [bar setMaxValue:end];
    [[panel contentView] addSubview:bar];
    pushButton(@"Stop", NSMakeRect(254, 10, 70, 24), self, @selector(stopMaking:), [panel contentView]);
    [panel center];
    [self showProject];
    rgb = (unsigned char *)malloc(CW * CH * 3);
    s = [NSApp beginModalSessionForWindow:panel];
    began = [NSDate timeIntervalSinceReferenceDate];
    for (f = 0; f < end && !bad && !stopped; f++) {
        NSAutoreleasePool *pool = [[NSAutoreleasePool alloc] init];
        edit_picture(project, f, rgb);
        edit_sound(project, f, sound);
        bad = movie_add(o, rgb, sound);
        if (f % 5 == 0) {
            double took = [NSDate timeIntervalSinceReferenceDate] - began;
            [bar setDoubleValue:f];
            [line setStringValue:[NSString stringWithFormat:@"%@ of %@, about %d s left", timecode(f), timecode(end),
                                                            f ? (int)(took * (end - f) / f) + 1 : 0]];
            stopped = [NSApp runModalSession:s] != NSRunContinuesResponse;
        }
        [pool release];
    }
    [NSApp endModalSession:s];
    [panel close];
    [bar release];
    free(rgb);
    bad |= movie_finish(o);
    if (bad || stopped)
        [[NSFileManager defaultManager] removeFileAtPath:file handler:nil];
    if (bad)
        NSRunAlertPanel(@"HiveCut", @"The movie could not be written. Is the disk full?", @"OK", nil, nil);
    [window makeKeyAndOrderFront:self];
    if (!bad && !stopped)
        [self importFile:file]; /* the finished movie is a clip too */
}

/* ---- the application's delegate ---- */

- (void)applicationDidFinishLaunching:(NSNotification *)n
{
    [window makeKeyAndOrderFront:self];
    [window makeFirstResponder:timeline];
    [NSApp activateIgnoringOtherApps:YES];
}

- (BOOL)applicationShouldTerminate:(id)sender
{
    [player stop];
    return [self mayDiscard];
}

- (BOOL)application:(NSApplication *)a openFile:(NSString *)file
{
    if ([[file pathExtension] isEqual:@"mov"]) {
        [self importFile:file];
        return YES;
    }
    return [self mayDiscard] && [self openProject:file];
}

@end

int main(int argc, const char *argv[])
{
    NSAutoreleasePool *pool = [[NSAutoreleasePool alloc] init];
    NSString *clips = @"/Local/Movies";
    int i;
    [NSApplication sharedApplication];
    app = [[App alloc] init];
    [app build];
    [app loadFolder:clips];
    if (!app->itemCount)
        [app loadFolder:[[NSBundle mainBundle] resourcePath]];
    [NSApp setDelegate:app];
    [app openDemo:app];
    for (i = 1; i + 1 < argc; i++)
        if (!strcmp(argv[i], "-open"))
            [app openProject:[NSString stringWithCString:argv[i + 1]]];
    [pool release];
    [NSApp run];
    return 0;
}
