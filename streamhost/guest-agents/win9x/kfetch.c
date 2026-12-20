/* kfetch.c - the smallest possible HTTP/1.0 downloader for Windows 95 / 98.
 *
 *   KFETCH <ip> <port> <path> <outfile>
 *   e.g. KFETCH 10.99.0.2 8099 /HPTCPMON.DLL C:\PRNSRC\HPTCPMON.DLL
 *
 * Why it exists: Win9x has no command-line HTTP, TFTP or rcp client, and its
 * ftp.exe speaks active mode only (no PASV), which a slirp clone cannot carry.
 * The exec channel (warpnet 'E', docs/lab/retronet/EXEC-CHANNEL.md) runs
 * commands but moves no bytes. KFETCH is the bridge: it is small enough
 * (a few KB, no C runtime) to be typed into the guest through the exec channel
 * with DEBUG.EXE, and after that any file comes in over plain HTTP from a
 * `python3 -m http.server` on the retronet gateway (or a slirp guestfwd on a
 * clone). Host side: streamhost/guest-agents/win9x/w9x-push.sh.
 *
 * Dotted-quad IP only (no DNS). Exit code 0 = file written; 1 = usage;
 * 2 = winsock/connect; 3 = not HTTP 200; 4 = output file. One line on stdout.
 *
 * Build: make -C streamhost/guest-agents win9x-push (no CRT: -nostdlib, entry
 * kmain), Winsock 1.1, Pentium code, so one binary serves win95 and win98se. */
#include <windows.h>
#include <winsock.h>

static HANDLE out;

static void say(const char *s) {
    DWORD n;
    WriteFile(out, s, lstrlenA(s), &n, NULL);
}

/* Split the command line in place: whitespace-separated, no quoting needed
 * (paths with spaces are not supported -- use 8.3 names). */
static int split(char *p, char **av, int max) {
    int n = 0;
    while (*p && n < max) {
        while (*p == ' ' || *p == '\t') p++;
        if (!*p) break;
        if (*p == '"') {                  /* argv[0] may be quoted */
            av[n++] = ++p;
            while (*p && *p != '"') p++;
        } else {
            av[n++] = p;
            while (*p && *p != ' ' && *p != '\t') p++;
        }
        if (*p) *p++ = 0;
    }
    return n;
}

static unsigned atou(const char *s) {
    unsigned v = 0;
    while (*s >= '0' && *s <= '9') v = v * 10 + (unsigned)(*s++ - '0');
    return v;
}

static char buf[8192];

static int run(void) {
    char *av[8];
    int ac = split(GetCommandLineA(), av, 8);
    if (ac != 5) { say("usage: KFETCH ip port /path outfile\r\n"); return 1; }

    WSADATA w;
    if (WSAStartup(MAKEWORD(1, 1), &w)) { say("kfetch: WSAStartup failed\r\n"); return 2; }
    SOCKET s = socket(AF_INET, SOCK_STREAM, 0);
    static struct sockaddr_in a;          /* static: zeroed without memset (no CRT) */
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)atou(av[2]));
    a.sin_addr.s_addr = inet_addr(av[1]);
    if (s == INVALID_SOCKET || connect(s, (struct sockaddr *)&a, sizeof a)) {
        say("kfetch: connect failed\r\n");
        return 2;
    }
    lstrcpyA(buf, "GET ");
    lstrcatA(buf, av[3]);
    lstrcatA(buf, " HTTP/1.0\r\nHost: ");
    lstrcatA(buf, av[1]);
    lstrcatA(buf, "\r\n\r\n");
    send(s, buf, lstrlenA(buf), 0);

    HANDLE f = INVALID_HANDLE_VALUE;
    int hdr = 1, have = 0, r;
    DWORD total = 0, n;
    while ((r = recv(s, buf + have, (int)sizeof buf - have, 0)) > 0) {
        have += r;
        int start = 0;
        if (hdr) {
            int i, end = -1;
            for (i = 0; i + 3 < have; i++)
                if (buf[i] == '\r' && buf[i + 1] == '\n' && buf[i + 2] == '\r' && buf[i + 3] == '\n') { end = i + 4; break; }
            if (end < 0) {
                if (have == (int)sizeof buf) { say("kfetch: header too long\r\n"); return 3; }
                continue;
            }
            /* "HTTP/1.x 200" */
            if (have < 12 || buf[9] != '2' || buf[10] != '0' || buf[11] != '0') { say("kfetch: not HTTP 200\r\n"); return 3; }
            f = CreateFileA(av[4], GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
            if (f == INVALID_HANDLE_VALUE) { say("kfetch: cannot create output\r\n"); return 4; }
            hdr = 0;
            start = end;
        }
        if (have > start) {
            WriteFile(f, buf + start, (DWORD)(have - start), &n, NULL);
            total += n;
        }
        have = 0;
    }
    closesocket(s);
    if (hdr) { say("kfetch: no response\r\n"); return 3; }
    CloseHandle(f);
    wsprintfA(buf, "kfetch: %lu bytes -> %s\r\n", total, av[4]);
    say(buf);
    return 0;
}

void kmain(void) {
    out = GetStdHandle(STD_OUTPUT_HANDLE);
    ExitProcess((UINT)run());
}
