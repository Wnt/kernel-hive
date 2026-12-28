/* kh_g2.h - memory shared by SIMH's PDP-7 (GRAPHIC-2 display) and the station's window.
 *
 * SIMH draws the display list into line segments, as the real display processor did,
 * and publishes one whole refresh at a time. The window draws them and sends back
 * the push buttons, the keys of the display's own keyboard and the printing speed.
 */
#ifndef KH_G2_H
#define KH_G2_H 1
#include <stdint.h>

#define KH_G2_MAGIC 0x37473203u
#define KH_G2_MAXSEG 16384

typedef struct {
    int16_t x0, y0, x1, y1;             /* scope units, 0..1023, y upwards */
    uint8_t level;                      /* 0..3 */
    uint8_t blink;
    uint8_t step;                       /* places from one dot to the next: 1, 2, 4 or 8 */
    uint8_t pad;
    } kh_seg;

typedef struct {
    uint32_t magic;
    /* written by SIMH */
    volatile uint32_t seq;              /* odd while a refresh is being written */
    volatile uint32_t frames;           /* refreshes since the start */
    volatile uint32_t nseg;
    volatile uint32_t text;             /* 1: the kernel's own text list, 0: a program's list */
    volatile uint32_t lights;           /* lamps in the push buttons */
    volatile uint32_t kbread;           /* number of keys taken */
    /* written by the window */
    volatile uint32_t buttons;          /* push buttons held down, bit 0400000 is button 0 */
    volatile uint32_t kbwrite;          /* number of keys sent */
    volatile uint32_t kbkey[64];
    volatile uint32_t tto_us;           /* microseconds a printed character takes; 0: SIMH's own */
    volatile uint32_t kips;             /* thousands of instructions a second; 0: as the script says */
    volatile uint32_t beat;             /* counts up while the window lives */
    volatile uint32_t scope;            /* 1: whoever sits here looks at the display, 0: at the Teletype */
    volatile uint32_t strikes;          /* counts what the Teletype prints, for its sound */
    kh_seg seg[KH_G2_MAXSEG];
    } kh_g2;

#endif
