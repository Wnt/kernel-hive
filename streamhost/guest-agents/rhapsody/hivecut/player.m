/* Playback. The wall clock leads, corrected each time the sound card finishes a buffer. */
#import "app.h"
#import <SoundKit/SoundKit.h>
#import <stdlib.h>
#import <sys/time.h>

#define PART 3       /* frames in one sound buffer */
#define AHEAD 12     /* frames of sound that wait in the card's queue */
#define RING 32

static double now(void)
{
    struct timeval t;
    gettimeofday(&t, 0);
    return t.tv_sec + t.tv_usec / 1e6;
}

@implementation Player

- (void)feed
{
    static short ring[RING][PART * SPF * 2];
    int i, k, end = edit_length(app->shown);
    while (stream && queued < [app frame] + AHEAD && queued < end) {
        short *b = ring[buffers % RING];
        for (i = 0; i < PART; i++)
            edit_sound(app->shown, queued + i, b + i * SPF * 2);
        for (k = 0; k < PART * SPF * 2; k++)
            b[k] = NSSwapHostShortToBig(b[k]);
        [stream playBuffer:b size:sizeof ring[0] tag:buffers channelCount:2 samplingRate:(float)RATE];
        buffers++;
        queued += PART;
    }
}

- (void)soundStream:(id)sender didCompleteBuffer:(int)tag
{
    double heard = now() - (double)(tag - firstTag + 1) * PART / FPS, off = heard - began;
    if (!playing || sender != stream || tag < firstTag) /* a buffer of an earlier play may answer late */
        return;
    done++;
    if (off > 0.25 || off < -0.25)
        began = heard;
    else
        began += off / 8;
}

- (void)tick:(NSTimer *)t
{
    int f = first + (int)((now() - began) * FPS), end = edit_length(app->shown);
    if (f < first)
        f = first;
    if (f >= end) {
        [app goTo:end > 0 ? end - 1 : 0]; /* this stops */
        return;
    }
    [self feed]; /* before the picture: a late picture is seen, late sound is a gap */
    if (f != [app frame]) {
        drawn++;
        [app showFrame:f];
    }
}

- (void)play
{
    if (playing || !edit_length(app->shown))
        return;
    if ([app frame] >= edit_length(app->shown) - 1)
        [app goTo:0];
    if (!device)
        device = [[NXSoundOut alloc] init];
    if (device && !card) {
        card = [[NXPlayStream alloc] initOnDevice:device];
        [card setDelegate:self];
    }
    stream = card && ![card activate] ? card : nil;
    drawn = done = 0;
    first = queued = [app frame];
    firstTag = buffers;
    began = now();
    [self feed];
    playing = YES;
    began = now();
    timer = [[NSTimer timerWithTimeInterval:1.0 / 60 target:self selector:@selector(tick:) userInfo:nil
                                    repeats:YES] retain];
    [[NSRunLoop currentRunLoop] addTimer:timer forMode:NSDefaultRunLoopMode];
    [[NSRunLoop currentRunLoop] addTimer:timer forMode:NSEventTrackingRunLoopMode];
    if (getenv("HIVECUT_LOG"))
        fprintf(stderr, "PLAY %d\n", first);
    [app->playButton setTitle:@"Stop"];
}

- (void)stop
{
    if (!playing)
        return;
    playing = NO;
    if (getenv("HIVECUT_LOG")) /* for measurements */
        fprintf(stderr, "STOP %d\nplayed %d frames, drew %d; %d sound buffers done\n", [app frame], [app frame] - first, drawn, done);
    [timer invalidate];
    [timer autorelease]; /* stop may be called by this very timer, which the run loop still holds in its hand */
    timer = nil;
    if (stream) {
        [stream abort:self];
        [stream deactivate]; /* never freed: answers for its last buffers may still be on their way */
        stream = nil;
    }
    [app->playButton setTitle:@"Play"];
}

@end
