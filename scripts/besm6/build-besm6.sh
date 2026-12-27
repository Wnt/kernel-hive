#!/bin/bash
# build-besm6.sh SRC OUT : SIMH's besm6 without its makefile, which wants git,
# curl and a dozen -dev packages. No video, no network, no panel.
set -euo pipefail
S=$1 O=$2
cd "$S"
gcc -std=gnu99 -O2 -fsigned-char -fwrapv -w -U__STRICT_ANSI__ \
  -DSIM_COMPILER="gcc" -DSIM_BUILD_TOOL=museum \
  -D_GNU_SOURCE -DHAVE_DLOPEN=so -DHAVE_UTIME -DHAVE_GLOB -DHAVE_SHM_OPEN \
  -DSIM_ASYNCH_IO -DUSE_READER_THREAD -DSIM_HAVE_DLOPEN=so -DHAVE_SEMAPHORE -DHAVE_SYS_IOCTL \
  -DUSE_INT64 -I. -IBESM6 -o "$O" \
  BESM6/besm6_*.c scp.c sim_console.c sim_fio.c sim_timer.c sim_sock.c sim_tmxr.c \
  sim_ether.c sim_tape.c sim_disk.c sim_serial.c sim_video.c sim_imd.c sim_card.c sim_scsi.c \
  -lm -lpthread -lrt -ldl
strip "$O"
