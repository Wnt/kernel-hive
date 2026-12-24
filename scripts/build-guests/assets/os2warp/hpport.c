/* hpport.c - printer port server for OS/2 Warp: \PIPE\HPM477 -> 10.99.0.50:9100
 *
 * The Workplace Shell writes each spooled job to the named pipe; this sends the
 * bytes on to the printer's raw port as they come.  It stands in for IBM's
 * LPRPORTD, which on this build needs a minute per job and then traps (SYS3175).
 *
 * Build (OpenWatcom 1.9): wcl386 -zq -bt=os2 -l=os2v2 -bm -fe=HPPORT.EXE hpport.c
 * Run: DETACH HPPORT.EXE
 *
 * The guest's TCP/IP is the 4.0 stack: sockets live in SO32DLL.DLL, not in the
 * TCPIP32.DLL that OpenWatcom's tcpip32.lib imports, so they are looked up here.
 */
#define INCL_DOS
#define INCL_DOSNMPIPES
#include <string.h>
#include <os2.h>

#define PIPE_NAME "\\PIPE\\HPM477"

/* _System is caller-cleans-up, so every call may push the four arguments of send */
typedef int _System sockcall(int, int, int, int);
typedef sockcall *sockfn;
static sockfn so_init, so_socket, so_connect, so_send, so_shutdown, so_close;

/* struct sockaddr_in: AF_INET, port 9100 and 10.99.0.50 in network order */
static unsigned char printer[16] = { 2, 0, 9100 >> 8, 9100 & 255, 10, 99, 0, 50 };

static char buf[16384];

/* A sleeping or restarting printer gets a minute; then the job is dropped. */
static int open_printer(void)
{
    int s, i;
    for (i = 0; i < 12; i++) {
        s = so_socket(2, 1, 0, 0);         /* AF_INET, SOCK_STREAM */
        if (s >= 0) {
            if (so_connect(s, (int)printer, sizeof printer, 0) == 0) return s;
            so_close(s, 0, 0, 0);
        }
        DosSleep(5000);
    }
    return -1;
}

static int load_sockets(void)
{
    static struct { char *name; sockfn *fn; } f[] = {
        { "SOCK_INIT", &so_init }, { "SOCKET", &so_socket }, { "CONNECT", &so_connect },
        { "SEND", &so_send }, { "SHUTDOWN", &so_shutdown }, { "SOCLOSE", &so_close },
    };
    HMODULE m;
    char bad[64];
    int i;
    if (DosLoadModule(bad, sizeof bad, "SO32DLL", &m)) return 0;
    for (i = 0; i < sizeof f / sizeof f[0]; i++)
        if (DosQueryProcAddr(m, 0, f[i].name, (PFN *)f[i].fn)) return 0;
    so_init(0, 0, 0, 0);
    return 1;
}

int main(void)
{
    HPIPE p;
    ULONG n;
    int s, k, off;
    if (!load_sockets()) return 2;
    if (DosCreateNPipe(PIPE_NAME, &p, NP_ACCESS_INBOUND | NP_NOINHERIT,
                       NP_WAIT | NP_TYPE_BYTE | NP_READMODE_BYTE | 1,
                       0, sizeof buf, 0)) return 1;
    for (;;) {
        if (DosConnectNPipe(p)) { DosSleep(500); continue; }
        s = -2;                         /* -2: nothing read yet, -1: job dropped */
        while (DosRead(p, buf, sizeof buf, &n) == 0 && n > 0) {
            if (s == -2) s = open_printer();
            for (off = 0; s >= 0 && off < (int)n; off += k) {
                k = so_send(s, (int)(buf + off), (int)n - off, 0);
                if (k <= 0) { so_close(s, 0, 0, 0); s = -1; break; }
            }
        }
        if (s >= 0) { so_shutdown(s, 1, 0, 0); so_close(s, 0, 0, 0); }
        DosDisConnectNPipe(p);
    }
}
