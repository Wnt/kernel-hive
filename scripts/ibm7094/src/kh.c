/* Time, lamps and tapes of the museum's IBM 7094. See kh.h.
 *
 * A cycle of the 7094 is 2 microseconds. s709 moves a word of tape in a few instructions; here a channel is held
 * for as long as a 729 II takes at high density, so programs wait for their tapes as they did. */
#define EXTERN extern
#include <stdio.h>
#include <string.h>
#include "sysdef.h"
#include "regs.h"
#include "io.h"
#include "kh.h"

/* IBM 729 II: 75 inches a second, 556 characters an inch, 3/4 inch between records. */
#define CYCLES_MS 500
#define INCH (CYCLES_MS * 1000 / 75)
#define WORD_CYCLES 72             /* 6 characters at 41,667 a second */
#define PER_INCH 556.0
#define GAP 0.75
/* High speed rewind: 2,400 feet in 1.2 minutes. Near the load point it goes back at 75 inches a second. */
#define REWIND_INCH (CYCLES_MS * 1000 / 400)
#define SLOW_FROM (12 * 450)

extern IO_t sysio[];
extern int s709_run (void);

#define UNITS (MAXTAPE * 2)
int kh_ended;
static uint32 until;
static uint32 held[MAXCHAN];       /* the cycle at which the channel goes on */
static uint32 busy[UNITS];         /* a tape that rewinds */
static double inches[UNITS];       /* how much tape is on the machine reel */
static int moved[UNITS];

int kh_paused (void) { return kh_ended || (int32)(cycle_count - until) >= 0; }
int kh_held (int ch) { return (int32)(cycle_count - held[ch]) < 0; }

static void hold (int ch, uint32 cycles)
{
   if (!kh_held (ch)) held[ch] = cycle_count;
   held[ch] += cycles;
}

void kh_wait (int ch, unsigned int ms) { hold (ch, ms * CYCLES_MS); }

void kh_word (int ch, int udev, int forward)
{
   int unit = ch * MAXTAPE + udev;
   hold (ch, WORD_CYCLES);
   if (unit < UNITS) { inches[unit] += 6 / PER_INCH; moved[unit] = forward; }
}

/* A gap goes by, or `length` characters and a gap, or the whole tape back. */
void kh_gap (int ch, int dev, int length, int way)
{
   int unit = dev - TAPEOFFSET;
   double by = length / PER_INCH + GAP;

   if (unit < 0 || unit >= UNITS) return;
   if ((int32)(busy[unit] - cycle_count) > 0) hold (ch, busy[unit] - cycle_count);
   if (way == KH_REWIND)
   {
      double fast = inches[unit] > SLOW_FROM ? inches[unit] - SLOW_FROM : 0;
      busy[unit] = cycle_count + (uint32)(fast * REWIND_INCH + (inches[unit] - fast) * INCH);
      inches[unit] = 0;
   }
   else
   {
      hold (ch, (uint32)(by * INCH));
      inches[unit] += way * by;
      if (inches[unit] < 0) inches[unit] = 0;
   }
   moved[unit] = way;
}

/* What the page reads after every step. 36 bits do not fit into one number of the page: high part first. */
static uint32 state[96];

#define WIDE(at, v) (state[at] = (uint32)((v) >> 18), state[(at) + 1] = (uint32)((v) & 0777777))

uint32 *kh_state (void)
{
   int i;

   state[0] = cycle_count;
   state[1] = cpuflags;
   state[2] = ic;
   state[3] = op;
   state[4] = (tag & 7) | (flag ? 8 : 0);
   state[5] = y;
   state[6] = sl;
   state[7] = ssw;
   state[8] = chan_in_op;
   state[9] = kh_ended;
   WIDE (10, sr);
   WIDE (12, ac);
   WIDE (14, mq);
   WIDE (16, si);
   for (i = 1; i < 8; i++) state[17 + i] = xr[i];
   state[25] = trap_enb;
   for (i = 0; i < 4; i++)
   {
      state[26 + i] = channel[i].cunit;
      state[30 + i] = channel[i].csel;
      state[34 + i] = channel[i].cflags;
   }
   for (i = 0; i < UNITS; i++)
   {
      int32 left = (int32)(busy[i] - cycle_count);
      state[40 + i] = (uint32)(inches[i] * 100);
      state[60 + i] = left > 0 ? (uint32)left : 0;
   }
   return state;
}

void kh_switches (int six) { ssw = six & 077; }

/* Goes on for so many cycles; what the processor waits for passes at the same pace. */
int kh_step (uint32 cycles)
{
   until = cycle_count + cycles;
   s709_run ();
   fflush (NULL);     /* what is printed can be read now */
   return kh_ended;
}
