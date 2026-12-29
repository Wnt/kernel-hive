/* setmode.exe [width height]: list the display modes, or set one at 32 bpp and keep it.
 * i686-w64-mingw32-gcc -O2 -s -o SETMODE.EXE setmode.c -luser32 -lgdi32
 * warpd shows no output of it: look at the screen. docs/guests/win2000.md */
#include <stdio.h>
#include <stdlib.h>
#include <windows.h>

int main(int argc, char **argv) {
    DEVMODEA m;
    memset(&m, 0, sizeof m);
    m.dmSize = sizeof m;
    if (argc < 3) {
        for (int i = 0; EnumDisplaySettingsA(NULL, i, &m); i++)
            printf("%lux%lux%lu ", m.dmPelsWidth, m.dmPelsHeight, m.dmBitsPerPel);
        printf("\n");
        return 0;
    }
    m.dmPelsWidth = atoi(argv[1]);
    m.dmPelsHeight = atoi(argv[2]);
    m.dmBitsPerPel = 32;
    m.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_BITSPERPEL;
    printf("rc=%ld\n", ChangeDisplaySettingsA(&m, CDS_UPDATEREGISTRY));
    return 0;
}
