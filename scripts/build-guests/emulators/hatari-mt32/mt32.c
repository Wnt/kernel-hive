/*
  Hatari - mt32.c

  This file is distributed under the GNU General Public License, version 2
  or at your option any later version.

  A Roland MT-32 on the MIDI OUT port of the emulated machine, by the synth
  library of the Munt project (libmt32emu, LGPL 2.1 or later).

  The synth is part of the emulator and not a program beside it: a MIDI byte
  first brings the sound up to its own CPU cycle (Sound_Update), and the synth is
  rendered for exactly the samples that the YM2149 is. So a note starts at the
  sample it was sent at, the two sounds cannot drift apart, and the synth adds no
  buffer of its own.

  Two environment variables, read at the start:
    HATARI_MT32_ROMS  a directory with mt32_ctrl.rom and mt32_pcm.rom. Without it
                      the MIDI port works as in any other Hatari.
    HATARI_MT32_LCD   a file for the display, at least LCD_BYTES long: 20
                      characters as on the LCD, a newline, the MIDI MESSAGE lamp
                      as '0' or '1', a newline. Character 1 is the full block of
                      the display. It is mapped and written when something changes;
                      it may be the memory of a PCI device.
*/
const char Mt32_fileid[] = "Hatari mt32.c";

#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

#define MT32EMU_API_TYPE 1
#include <mt32emu.h>

#include "main.h"
#include "configuration.h"
#include "log.h"
#include "cycles.h"
#include "sound.h"
#include "mt32.h"

#define LCD_CHARS	20
#define LCD_BYTES	(LCD_CHARS + 3)
#define CHUNK		512

static mt32emu_context Synth;
static volatile char *pLcd;		/* it may be the memory of a device */
static char LcdShown[LCD_BYTES];


static void Mt32_OpenLcd(const char *pszName)
{
	struct stat st;
	void *p;
	int fd = open(pszName, O_RDWR | O_CLOEXEC);

	if (fd < 0)
	{
		Log_Printf(LOG_WARN, "MT-32: cannot open the display file %s\n", pszName);
		return;
	}
	if (fstat(fd, &st) == 0 && st.st_size >= LCD_BYTES)
	{
		p = mmap(NULL, LCD_BYTES, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
		if (p != MAP_FAILED)
			pLcd = p;
	}
	if (!pLcd)
		Log_Printf(LOG_WARN, "MT-32: cannot map the display file %s\n", pszName);
	close(fd);
}


/**
 * Write the display if it has changed. Byte by byte: the memory may be a device's.
 */
static void Mt32_UpdateLcd(void)
{
	char Now[LCD_BYTES];
	int i;

	if (!pLcd)
		return;
	Now[LCD_CHARS + 1] = mt32emu_get_display_state(Synth, Now, MT32EMU_BOOL_FALSE) ? '1' : '0';
	Now[LCD_CHARS] = '\n';
	Now[LCD_CHARS + 2] = '\n';
	if (memcmp(Now, LcdShown, LCD_BYTES) == 0)
		return;
	memcpy(LcdShown, Now, LCD_BYTES);
	for (i = 0; i < LCD_BYTES; i++)
		pLcd[i] = Now[i];
}


static bool Mt32_AddRom(const char *pszDir, const char *pszName)
{
	char Path[FILENAME_MAX];

	snprintf(Path, sizeof(Path), "%s/%s", pszDir, pszName);
	if (mt32emu_add_rom_file(Synth, Path) > 0)
		return true;
	Log_Printf(LOG_ERROR, "MT-32: %s is not a ROM of an MT-32\n", Path);
	return false;
}


void Mt32_Init(void)
{
	const char *pszRoms = getenv("HATARI_MT32_ROMS");
	const char *pszLcd = getenv("HATARI_MT32_LCD");
	const mt32emu_report_handler_i NoReports = { NULL };

	if (Synth || !pszRoms || !pszRoms[0])
		return;

	Synth = mt32emu_create_context(NoReports, NULL);
	if (!Synth)
		return;
	mt32emu_set_analog_output_mode(Synth, MT32EMU_AOM_ACCURATE);
	mt32emu_set_stereo_output_samplerate(Synth, ConfigureParams.Sound.nPlaybackFreq);
	if (!Mt32_AddRom(pszRoms, "mt32_ctrl.rom") || !Mt32_AddRom(pszRoms, "mt32_pcm.rom")
	    || mt32emu_open_synth(Synth) != MT32EMU_RC_OK)
	{
		Log_Printf(LOG_ERROR, "MT-32: not started\n");
		mt32emu_free_context(Synth);
		Synth = NULL;
		return;
	}
	/* The bytes come at the speed of the emulated line already */
	mt32emu_set_midi_delay_mode(Synth, MT32EMU_MDM_IMMEDIATE);
	if (pszLcd && pszLcd[0])
		Mt32_OpenLcd(pszLcd);
	Mt32_UpdateLcd();
	Log_Printf(LOG_INFO, "MT-32: on the MIDI port, libmt32emu %s, %d Hz\n",
	           mt32emu_get_library_version_string(), ConfigureParams.Sound.nPlaybackFreq);
}


void Mt32_UnInit(void)
{
	if (!Synth)
		return;
	mt32emu_close_synth(Synth);
	mt32emu_free_context(Synth);
	Synth = NULL;
	if (pLcd)
		munmap((void *)pLcd, LCD_BYTES);
	pLcd = NULL;
}


/**
 * The ST was reset: whatever program held notes is gone, so let go of them.
 */
void Mt32_Reset(void)
{
	int Channel;

	if (!Synth)
		return;
	for (Channel = 0; Channel < 16; Channel++)
	{
		mt32emu_play_msg(Synth, 0x0040B0 | Channel);	/* hold pedal up */
		mt32emu_play_msg(Synth, 0x007BB0 | Channel);	/* all notes off */
	}
}


/**
 * One byte from the MIDI OUT port. Returns false if there is no MT-32 on it.
 */
bool Mt32_WriteByte(uint8_t byte)
{
	if (!Synth)
		return false;
	Sound_Update(CyclesGlobalClockCounter);
	mt32emu_parse_stream(Synth, &byte, 1);
	return true;
}


static int16_t Mt32_Add(int a, int b)
{
	int Sum = a + b;

	return Sum > 32767 ? 32767 : Sum < -32768 ? -32768 : Sum;
}


/**
 * Add the synth's sound to samples that are already in the mix buffer.
 */
void Mt32_Mix(int MixBufferIdx, int SamplesNbr)
{
	int16_t Buffer[CHUNK * 2];
	int i, n, idx = MixBufferIdx & AUDIOMIXBUFFER_SIZE_MASK;

	if (!Synth)
		return;
	while (SamplesNbr > 0)
	{
		n = SamplesNbr < CHUNK ? SamplesNbr : CHUNK;
		mt32emu_render_bit16s(Synth, Buffer, n);
		for (i = 0; i < n; i++)
		{
			AudioMixBuffer[idx][0] = Mt32_Add(AudioMixBuffer[idx][0], Buffer[2 * i]);
			AudioMixBuffer[idx][1] = Mt32_Add(AudioMixBuffer[idx][1], Buffer[2 * i + 1]);
			idx = (idx + 1) & AUDIOMIXBUFFER_SIZE_MASK;
		}
		SamplesNbr -= n;
	}
	/* Asking is what lets a synth with nothing left to sound stop computing */
	mt32emu_is_active(Synth);
	Mt32_UpdateLcd();
}
