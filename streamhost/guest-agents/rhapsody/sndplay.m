/* sndplay <file.snd>... : play sound files through the SoundKit and wait for the end */
#import <Foundation/Foundation.h>
#import <SoundKit/SoundKit.h>
int main(int c, char **v)
{
    int e, i;
    for (i = 1; i < c; i++) {
        e = SNDPlaySoundfile(v[i], 0);
        if (e) { printf("%s: %s\n", v[i], SNDSoundError(e)); return 1; }
        SNDWait(0);
    }
    return 0;
}
