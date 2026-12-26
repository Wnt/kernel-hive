/* Hatari with a Roland MT-32 on the MIDI port. See mt32.c. GPL version 2 or later. */
#ifndef HATARI_MT32_H
#define HATARI_MT32_H

#include <stdbool.h>
#include <stdint.h>

extern void Mt32_Init(void);
extern void Mt32_UnInit(void);
extern void Mt32_Reset(void);
extern bool Mt32_WriteByte(uint8_t byte);
extern void Mt32_Mix(int MixBufferIdx, int SamplesNbr);

#endif
