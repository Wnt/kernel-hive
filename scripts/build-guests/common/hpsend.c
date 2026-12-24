/*
 * hpsend.c - an lpd input filter that sends a job to a network printer.
 *
 * For /etc/printcap:  lp=/dev/null:if=/usr/local/libexec/hpsend
 * The job goes to the printer's raw port, so no banner sheet comes with it.
 * PostScript, PCL and PJL go as they are; in plain text every line feed gets
 * its carriage return, and a form feed ends the page. K&R C, for old compilers.
 */
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>

#define PRINTER "10.99.0.50"
#define PORT 9100

static int s;

static void put(p, n)
char *p;
int n;
{
	int k;

	while (n > 0) {
		k = write(s, p, n);
		if (k <= 0)
			exit(1); /* lpd tries again */
		p += k;
		n -= k;
	}
}

int main(argc, argv)
int argc;
char **argv;
{
	static char in[4096], out[8192];
	struct sockaddr_in to;
	int n, k, i, first = 1, text = 1;
	char last = 0;

	memset((char *)&to, 0, sizeof to);
	to.sin_family = AF_INET;
	to.sin_port = htons(PORT);
	to.sin_addr.s_addr = inet_addr(PRINTER);
	s = socket(AF_INET, SOCK_STREAM, 0);
	if (s < 0 || connect(s, (struct sockaddr *)&to, sizeof to) < 0) {
		perror("hpsend");
		sleep(10);
		exit(1);
	}
	while ((n = read(0, in, sizeof in)) > 0) {
		if (first)
			text = in[0] != 033 && strncmp(in, "%!", 2) && in[0] != 004;
		first = 0;
		if (!text) {
			put(in, n);
			continue;
		}
		for (i = k = 0; i < n; i++) {
			if (in[i] == '\n' && last != '\r')
				out[k++] = '\r';
			last = out[k++] = in[i];
		}
		put(out, k);
	}
	if (text)
		put("\f", 1);
	shutdown(s, 1);
	while (read(s, in, sizeof in) > 0)
		;
	exit(0);
}
