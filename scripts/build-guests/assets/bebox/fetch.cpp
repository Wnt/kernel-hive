/*
 * fetch NAME FILE: gets NAME from the build machine, 10.99.0.9:7777, which sends it when it has read the line.
 * Not from 10.99.0.2: the guest would keep the build machine's MAC for it in the checkpoint, and then
 * never find the museum's gateway.
 */
#include <socket.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
	struct sockaddr_in to;
	char buf[1024];
	int n, s = socket(AF_INET, SOCK_STREAM, 0);
	if (argc != 3) return 1;
	memset(&to, 0, sizeof(to));
	to.sin_family = AF_INET;
	to.sin_port = 7777;
	to.sin_addr.s_addr = 0x0a630009;
	if (connect(s, (struct sockaddr *)&to, sizeof(to)) < 0) { printf("no answer\n"); return 1; }
	send(s, argv[1], strlen(argv[1]), 0);
	send(s, "\n", 1, 0);
	FILE *f = fopen(argv[2], "w");
	while ((n = recv(s, buf, sizeof(buf), 0)) > 0) fwrite(buf, 1, n, f);
	fclose(f);
	closesocket(s);
	return 0;
}
