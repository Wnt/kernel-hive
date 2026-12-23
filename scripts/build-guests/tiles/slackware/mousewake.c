/* mousewake - give the serial mouse its power back after a checkpoint restore.
 *
 * QEMU's msmouse ignores every event until the guest raises DTR and RTS, and it
 * keeps that fact outside the checkpoint. A QEMU started with -loadvm therefore
 * has a dead mouse: X raised the lines before the checkpoint and never again.
 * A restore is visible from inside as a jump between the CMOS clock (the host's
 * time) and the system clock (the checkpoint's), so on a jump drop and raise the
 * lines once. The mouse answers with its plug-and-play string, which X would read
 * as clicks: X is held still until the string is in, and the string is thrown away.
 * Build: gcc -O -o mousewake mousewake.c
 */
#include <stdio.h>
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>
#include <time.h>
#include <signal.h>
#include <sys/ioctl.h>

static int port;

static int cmos(int reg)
{
	unsigned char b = reg;

	lseek(port, 0x70, 0);
	write(port, &b, 1);
	lseek(port, 0x71, 0);
	read(port, &b, 1);
	return (b >> 4) * 10 + (b & 15);
}

static long offset(void)	/* CMOS time of day minus system time of day */
{
	int s, m, h;

	do {
		s = cmos(0);
		m = cmos(2);
		h = cmos(4);
	} while (s != cmos(0));
	return (h * 3600L + m * 60 + s - time(0) % 86400 + 2 * 86400L) % 86400;
}

static void power(void)
{
	int f = open("/dev/ttyS0", O_RDWR | O_NONBLOCK | O_NOCTTY), on, off, x = 0;
	FILE *lock = fopen("/tmp/.X0-lock", "r");

	if (lock) {
		fscanf(lock, "%d", &x);
		fclose(lock);
	}
	if (f < 0)
		return;
	if (ioctl(f, TIOCMGET, &on) == 0) {
		if (x > 1)
			kill(x, SIGSTOP);
		off = on & ~(TIOCM_DTR | TIOCM_RTS);
		on |= TIOCM_DTR | TIOCM_RTS;
		ioctl(f, TIOCMSET, &off);
		usleep(50000);
		ioctl(f, TIOCMSET, &on);
		usleep(700000);
		tcflush(f, TCIFLUSH);
		if (x > 1)
			kill(x, SIGCONT);
	}
	close(f);
}

int main(void)
{
	long was, now, d;

	if ((port = open("/dev/port", O_RDWR)) < 0) {
		perror("/dev/port");
		return 1;
	}
	if (fork())
		return 0;
	setsid();
	for (was = offset();; was = now) {
		sleep(1);
		now = offset();
		d = now - was;
		if (d > 3 && d < 86397 || d < -3 && d > -86397)
			power();
	}
}
