/* hpport.c - printer port for Windows for Workgroups 3.11: C:\HP\OUT.PRN -> 10.99.0.50:9100
 *
 * WIN.INI [ports] may name a file ending in .PRN, and Windows then writes each job
 * into that file.  This hidden program watches for it, takes a finished job aside
 * and sends it to the printer's raw port 9100 through WINSOCK.DLL.
 *
 * Build (OpenWatcom 1.9, INCLUDE=h/win:h):
 *   wcl -q -bcl=windows -mc -fe=HPPORT.EXE hpport.c winsock.lib
 * Run: WIN.INI [windows] load=
 */
#include <windows.h>
#include <winsock.h>
#include <string.h>
#include <stdio.h>

#define OUT "C:\\HP\\OUT.PRN"
#define JOB "C:\\HP\\JOB.PRN"
#define PATIENCE 30 /* seconds a job without an end mark may stand still */

static char buf[8192];
static long last_size;
static int still, busy;

static HFILE open_shut(const char *name)
{
    return _lopen(name, OF_READ | OF_SHARE_EXCLUSIVE);
}

/* The driver ends every job with %%EOF, so half a job is never taken. */
static int finished(HFILE f, long size)
{
    int n, i;
    _llseek(f, size > 32 ? size - 32 : 0, 0);
    n = _lread(f, buf, 32);
    for (i = 0; i + 5 <= n; i++)
        if (memcmp(buf + i, "%%EOF", 5) == 0) return 1;
    return 0;
}

static int send_job(void)
{
    static struct sockaddr_in to;
    SOCKET s;
    HFILE f;
    int n, k, done, ok = 0;

    to.sin_family = AF_INET;
    to.sin_port = htons(9100);
    to.sin_addr.s_addr = inet_addr("10.99.0.50");
    f = _lopen(JOB, OF_READ);
    if (f == HFILE_ERROR) return 1;
    s = socket(AF_INET, SOCK_STREAM, 0);
    if (s != INVALID_SOCKET) {
        if (connect(s, (struct sockaddr FAR *)&to, sizeof to) == 0) {
            ok = 1;
            while (ok && (n = _lread(f, buf, sizeof buf)) > 0)
                for (done = 0; done < n; done += k) {
                    k = send(s, buf + done, n - done, 0);
                    if (k <= 0) { ok = 0; break; }
                }
            shutdown(s, 1);
            while (recv(s, buf, sizeof buf, 0) > 0) ;
        }
        closesocket(s);
    }
    _lclose(f);
    return ok;
}

static void look(void)
{
    static int tries;
    OFSTRUCT of;
    HFILE f;
    long size;
    int take;

    if (OpenFile(JOB, &of, OF_EXIST) == HFILE_ERROR) {
        f = open_shut(OUT);
        if (f == HFILE_ERROR) return;
        size = _llseek(f, 0, 2);
        still = size == last_size ? still + 1 : 0;
        last_size = size;
        take = size > 0 && still > 0 && (finished(f, size) || still > PATIENCE);
        _lclose(f);
        if (!take || rename(OUT, JOB) != 0) return;
        last_size = 0;
        tries = 0;
    }
    /* A sleeping or restarting printer gets a minute; then the job is dropped. */
    if (send_job() || ++tries > 60) remove(JOB);
}

long FAR PASCAL _export WndProc(HWND w, UINT m, WPARAM wp, LPARAM lp)
{
    if (m == WM_TIMER) {
        if (!busy) { /* blocking WINSOCK calls let other messages in */
            busy = 1;
            look();
            busy = 0;
        }
        return 0;
    }
    if (m == WM_DESTROY) PostQuitMessage(0);
    return DefWindowProc(w, m, wp, lp);
}

int PASCAL WinMain(HINSTANCE inst, HINSTANCE prev, LPSTR cmd, int show)
{
    WNDCLASS c;
    WSADATA wsa;
    HWND w;
    MSG m;

    if (prev || WSAStartup(0x0101, &wsa) != 0) return 1;
    memset(&c, 0, sizeof c);
    c.lpfnWndProc = WndProc;
    c.hInstance = inst;
    c.lpszClassName = "KhHpPort";
    if (!RegisterClass(&c)) return 1;
    w = CreateWindow("KhHpPort", "HP M477 port", WS_POPUP, 0, 0, 0, 0, NULL, NULL, inst, NULL);
    if (!w || !SetTimer(w, 1, 1000, NULL)) return 1;
    while (GetMessage(&m, NULL, 0, 0)) DispatchMessage(&m);
    WSACleanup();
    return 0;
}
