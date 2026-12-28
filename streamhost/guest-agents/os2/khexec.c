/* khexec.c - the guest half of `labctl exec` for OS/2 Warp: TCP port 7788.
 *
 * One connection per command, one thread per connection (scripts/labctl.d/shexec.py,
 * line_frame; contract: docs/lab/EXEC-CHANNEL-SPEC.md):
 *
 *    host:  <token>\n                 guest: KHX1\n
 *    host:  <mark> <command>\n        guest: the output, \n<mark><exit code>\n
 *
 * The token is the first line of KHEXEC.KEY beside the program. Without that file
 * the program ends at once. The command runs in CMD.EXE, a child of this detached
 * program, so it has no window. stdout and stderr go to a file here as well: a pipe
 * would keep the call open until the last child in the background has ended.
 *
 * Build (OpenWatcom 1.9): wcl386 -zq -bt=os2 -l=os2v2 -bm -fe=KHEXEC.EXE khexec.c
 * Run: DETACH C:\TCPIP\KH\KHEXEC.EXE
 *
 * As in hpport.c, the sockets of the 4.0 TCP/IP stack are looked up in SO32DLL.DLL.
 */
#define INCL_DOS
#include <process.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <os2.h>

#define PORT 7788
#define SLOTS 64
#define LINE 4096

typedef int _System sockcall(int, int, int, int);
typedef sockcall *sockfn;
static sockfn so_init, so_socket, so_bind, so_listen, so_accept, so_recv, so_send, so_close;

static char dir[CCHMAXPATH], token[80], *shell;
static HMTX lock;   /* standard handles belong to the process, so one start at a time */

struct call { int s; char line[LINE]; char arg[LINE + 32]; char buf[4096]; };

static int load_sockets(void)
{
    static struct { char *name; sockfn *fn; } f[] = {
        { "SOCK_INIT", &so_init }, { "SOCKET", &so_socket }, { "BIND", &so_bind },
        { "LISTEN", &so_listen }, { "ACCEPT", &so_accept }, { "RECV", &so_recv },
        { "SEND", &so_send }, { "SOCLOSE", &so_close },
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

static int send_all(int s, char *p, int n)
{
    int k;
    for (; n > 0; p += k, n -= k)
        if ((k = so_send(s, (int)p, n, 0)) <= 0) return 0;
    return 1;
}

/* One line without its end; 0 when the peer left or the line is too long. */
static int get_line(int s, char *p, int max)
{
    int n = 0;
    while (n < max - 1) {
        if (so_recv(s, (int)(p + n), 1, 0) != 1) return 0;
        if (p[n] == '\n') {
            if (n && p[n - 1] == '\r') n--;
            p[n] = 0;
            return 1;
        }
        n++;
    }
    return 0;
}

static APIRET open_file(char *name, HFILE *h, ULONG create, ULONG mode)
{
    ULONG act;
    return DosOpen(name, h, &act, 0, FILE_NORMAL, create, mode | OPEN_FLAGS_NOINHERIT, NULL);
}

static void std_handles(HFILE in, HFILE out)
{
    HFILE h;
    h = 0; DosDupHandle(in, &h);
    h = 1; DosDupHandle(out, &h);
    h = 2; DosDupHandle(out, &h);
}

/* Free slots are swept first; one that a child still holds is skipped. */
static int open_slot(char *path, HFILE *h)
{
    int i, found = 0;
    char p[CCHMAXPATH];
    for (i = 0; i < SLOTS; i++) {
        sprintf(p, "%sKHOUT.%03d", dir, i);
        DosDelete(p);
        if (!found && open_file(p, h, OPEN_ACTION_CREATE_IF_NEW | OPEN_ACTION_FAIL_IF_EXISTS,
                                OPEN_ACCESS_READWRITE | OPEN_SHARE_DENYNONE) == 0) {
            strcpy(path, p);
            found = 1;
        }
    }
    return found;
}

/* The exit code, or -1 when the command did not start: then no marker is sent,
 * and the host reports a fault of the channel (125). */
static int run(struct call *c, char *cmd, char *path, HFILE *out)
{
    HFILE nul;
    RESULTCODES rc;
    PID pid;
    char bad[64];
    APIRET err;

    /* Two strings: the program name, then its arguments, then an empty one. The @
     * keeps CMD.EXE from taking a quote at the start and the end off the command. */
    memset(c->arg, 0, sizeof c->arg);
    strcpy(c->arg, "CMD.EXE");
    sprintf(c->arg + 8, "/C @%s", cmd);

    DosRequestMutexSem(lock, SEM_INDEFINITE_WAIT);
    if (!open_slot(path, out)) { DosReleaseMutexSem(lock); return -1; }
    if (open_file("NUL", &nul, OPEN_ACTION_OPEN_IF_EXISTS, OPEN_ACCESS_READWRITE | OPEN_SHARE_DENYNONE)) nul = 0;
    std_handles(nul, *out);
    err = DosExecPgm(bad, sizeof bad, EXEC_ASYNCRESULT, c->arg, NULL, &rc, shell);
    std_handles(nul, nul);
    if (nul > 2) DosClose(nul);
    DosReleaseMutexSem(lock);
    if (err) return -1;
    if (DosWaitChild(DCWA_PROCESS, DCWW_WAIT, &rc, &pid, rc.codeTerminate)) return -1;
    /* codeTerminate is now how it ended: 0 = by itself, else an error, a trap or a
     * kill. labctl has 8 bits for the code; a failure must not become 0. */
    if (rc.codeResult & 255) return rc.codeResult & 255;
    return rc.codeResult || rc.codeTerminate ? 1 : 0;
}

static void serve(void *arg)
{
    struct call *c = arg;
    char path[CCHMAXPATH], mark[80], *cmd;
    HFILE out = 0;
    ULONG n, at;
    int rc;

    if (!get_line(c->s, c->line, LINE) || strcmp(c->line, token)) goto end;
    if (!send_all(c->s, "KHX1\n", 5) || !get_line(c->s, c->line, LINE)) goto end;
    cmd = strchr(c->line, ' ');
    if (!cmd || cmd - c->line >= sizeof mark) goto end;
    *cmd++ = 0;
    strcpy(mark, c->line);
    path[0] = 0;
    rc = run(c, cmd, path, &out);
    if (rc >= 0) {
        DosSetFilePtr(out, 0, FILE_BEGIN, &at);
        while (DosRead(out, c->buf, sizeof c->buf, &n) == 0 && n > 0)
            if (!send_all(c->s, c->buf, n)) break;
        sprintf(c->buf, "\n%s%d\n", mark, rc);
        send_all(c->s, c->buf, strlen(c->buf));
    }
    if (out) DosClose(out);
    if (path[0]) DosDelete(path);
end:
    so_close(c->s, 0, 0, 0);
    free(c);
}

int main(int argc, char **argv)
{
    static unsigned char any[16] = { 2, 0, PORT >> 8, PORT & 255 };
    struct call *c;
    FILE *f;
    char *p, key[CCHMAXPATH];
    int ls, s;

    /* argv[0] holds the full path of the program */
    strcpy(dir, argv[0]);
    p = strrchr(dir, '\\');
    if (!p) return 3;
    p[1] = 0;
    sprintf(key, "%sKHEXEC.KEY", dir);
    f = fopen(key, "r");
    if (!f || !fgets(token, sizeof token, f)) return 4;
    fclose(f);
    token[strcspn(token, "\r\n")] = 0;
    if (!token[0]) return 4;
    shell = getenv("COMSPEC");
    if (!shell) shell = "C:\\OS2\\CMD.EXE";
    DosCreateMutexSem(NULL, &lock, 0, FALSE);

    /* STARTUP.CMD may be early: wait for the network */
    while (!load_sockets()) DosSleep(5000);
    for (;;) {
        ls = so_socket(2, 1, 0, 0);
        if (ls >= 0 && so_bind(ls, (int)any, sizeof any, 0) == 0 && so_listen(ls, 5, 0, 0) == 0)
            while ((s = so_accept(ls, 0, 0, 0)) >= 0) {
                c = malloc(sizeof *c);
                if (!c) { so_close(s, 0, 0, 0); continue; }
                c->s = s;
                if (_beginthread(serve, NULL, 32768, c) == -1) { so_close(s, 0, 0, 0); free(c); }
            }
        if (ls >= 0) so_close(ls, 0, 0, 0);
        DosSleep(5000);
    }
}
