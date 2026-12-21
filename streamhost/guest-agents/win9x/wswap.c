/*
 * wswap.exe OLD NEW : replace a RUNNING program with a new build, in place.
 *
 * Why. A station's exec agent lives in its golden as a running process, and the
 * golden is a RAM snapshot: a new build only counts once the OLD process is gone
 * and the new one runs from the same path. Windows 95/98/NT4/2000 ship nothing
 * that ends a process from a command line, and a reboot would cost the curated
 * scene (ICQ signed in, windows placed). So: one call through the old agent's own
 * exec channel,
 *
 *     wswap.exe "C:\...\StartUp\WARPNET.EXE" C:\WARPNEW.EXE
 *
 * ends every process whose executable has OLD's file name (never itself), copies
 * NEW over OLD, starts OLD and exits. The call that started it loses its
 * connection, because its agent is the process being replaced; the proof is the
 * next call, and C:\WSWAP.LOG says what happened.
 *
 * Process lists: ToolHelp on Windows 95/98/2000, NtQuerySystemInformation on NT 4
 * (which has no ToolHelp). Both are looked up at run time, so one binary serves all.
 *
 * Build (see ../Makefile, target win9x-swap):
 *   i686-w64-mingw32-gcc -O2 -s -mwindows -march=pentium -mtune=pentium \
 *       -Wl,--no-insert-timestamp -o wswap.exe wswap.c
 * -mwindows: GUI subsystem, so no DOS box flashes on the exhibit.
 */
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>

#define LOGFILE "C:\\WSWAP.LOG"
#define MAXARG 2

static FILE *g_log;

static void say(const char *fmt, ...) {
  va_list ap;
  if (!g_log) return;
  va_start(ap, fmt);
  vfprintf(g_log, fmt, ap);
  va_end(ap);
  fflush(g_log);
}

static const char *base(const char *path) {
  const char *p = path, *b = path;
  for (; *p; p++)
    if (*p == '\\' || *p == '/' || *p == ':') b = p + 1;
  return b;
}

static int end_pid(DWORD pid) {
  HANDLE h;
  int ok;
  if (pid == GetCurrentProcessId()) return 0;
  h = OpenProcess(PROCESS_TERMINATE | SYNCHRONIZE, FALSE, pid);
  if (!h) {
    say("  pid %lu: OpenProcess failed (%lu)\n", pid, GetLastError());
    return 0;
  }
  ok = TerminateProcess(h, 0);
  if (ok) WaitForSingleObject(h, 5000);
  say("  pid %lu: %s\n", pid, ok ? "ended" : "TerminateProcess failed");
  CloseHandle(h);
  return ok;
}

/* Windows 95/98/2000 */
static int end_toolhelp(const char *name) {
  typedef HANDLE(WINAPI * snap_t)(DWORD, DWORD);
  typedef BOOL(WINAPI * walk_t)(HANDLE, LPPROCESSENTRY32);
  HMODULE k = GetModuleHandleA("KERNEL32.DLL");
  snap_t snap = (snap_t)(void *)GetProcAddress(k, "CreateToolhelp32Snapshot");
  walk_t first = (walk_t)(void *)GetProcAddress(k, "Process32First");
  walk_t next = (walk_t)(void *)GetProcAddress(k, "Process32Next");
  PROCESSENTRY32 pe;
  HANDLE h;
  int n = 0;
  if (!snap || !first || !next) return -1;
  h = snap(TH32CS_SNAPPROCESS, 0);
  if (h == INVALID_HANDLE_VALUE) return -1;
  pe.dwSize = sizeof pe;
  if (first(h, &pe)) {
    do {
      if (!lstrcmpiA(base(pe.szExeFile), name)) n += end_pid(pe.th32ProcessID);
      pe.dwSize = sizeof pe;
    } while (next(h, &pe));
  }
  CloseHandle(h);
  return n;
}

/* Windows NT 4: SystemProcessInformation (class 5). 32-bit layout: NextEntryOffset
 * at 0, the image name's UNICODE_STRING at 0x38, the process id at 0x44. */
static int end_ntquery(const char *name) {
  typedef LONG(WINAPI * query_t)(ULONG, PVOID, ULONG, PULONG);
  HMODULE nt = GetModuleHandleA("NTDLL.DLL");
  query_t query = nt ? (query_t)(void *)GetProcAddress(nt, "NtQuerySystemInformation") : NULL;
  ULONG size = 1 << 16;
  BYTE *buf = NULL, *p;
  int n = 0;
  if (!query) return -1;
  for (;;) {
    LONG st;
    buf = (BYTE *)HeapAlloc(GetProcessHeap(), 0, size);
    if (!buf) return -1;
    st = query(5, buf, size, NULL);
    if (st == 0) break;
    HeapFree(GetProcessHeap(), 0, buf);
    if (st != (LONG)0xC0000004L || size > (1u << 24)) return -1; /* INFO_LENGTH_MISMATCH */
    size *= 2;
  }
  for (p = buf;;) {
    ULONG nextoff = *(ULONG *)p;
    USHORT len = *(USHORT *)(p + 0x38);
    WCHAR *w = *(WCHAR **)(p + 0x3C);
    DWORD pid = *(DWORD *)(p + 0x44);
    char img[MAX_PATH];
    if (w && len && len / 2 < MAX_PATH) {
      int c = WideCharToMultiByte(CP_ACP, 0, w, len / 2, img, MAX_PATH - 1, NULL, NULL);
      img[c] = 0;
      if (!lstrcmpiA(base(img), name)) n += end_pid(pid);
    }
    if (!nextoff) break;
    p += nextoff;
  }
  HeapFree(GetProcessHeap(), 0, buf);
  return n;
}

/* "a b" c  ->  argv; quotes group, nothing else is special */
static int split(char *cmd, char **argv) {
  int n = 0;
  while (*cmd && n < MAXARG) {
    while (*cmd == ' ') cmd++;
    if (!*cmd) break;
    if (*cmd == '"') {
      argv[n++] = ++cmd;
      while (*cmd && *cmd != '"') cmd++;
    } else {
      argv[n++] = cmd;
      while (*cmd && *cmd != ' ') cmd++;
    }
    if (*cmd) *cmd++ = 0;
  }
  return n;
}

int WINAPI WinMain(HINSTANCE hI, HINSTANCE hP, LPSTR cmd, int show) {
  char *argv[MAXARG], dir[MAX_PATH], line[MAX_PATH + 4];
  STARTUPINFOA si;
  PROCESS_INFORMATION pi;
  int n, i, copied = 0;
  (void)hI, (void)hP, (void)show;

  g_log = fopen(LOGFILE, "w");
  if (split(cmd, argv) != 2) {
    say("usage: wswap OLD NEW\n");
    return 2;
  }
  say("wswap: %s <- %s\n", argv[0], argv[1]);
  if (GetFileAttributesA(argv[1]) == 0xFFFFFFFF) {
    say("FAILED: %s does not exist; nothing was ended\n", argv[1]);
    return 3;
  }
  n = end_toolhelp(base(argv[0]));
  if (n < 0) n = end_ntquery(base(argv[0]));
  if (n < 0) {
    say("FAILED: no way to list processes on this Windows\n");
    return 4;
  }
  say("ended %d process(es) named %s\n", n, base(argv[0]));

  /* the image stays mapped for a moment after the process ends */
  for (i = 0; i < 40 && !copied; i++) {
    copied = CopyFileA(argv[1], argv[0], FALSE);
    if (!copied) Sleep(250);
  }
  if (!copied) {
    say("FAILED: copy over %s (%lu); the old program is no longer running\n", argv[0], GetLastError());
    return 5;
  }
  lstrcpynA(dir, argv[0], MAX_PATH);
  ((char *)base(dir))[0] = 0;
  if (lstrlenA(dir) > 3) dir[lstrlenA(dir) - 1] = 0; /* "C:\X\" -> "C:\X", keep "C:\" */
  wsprintfA(line, "\"%s\"", argv[0]);
  ZeroMemory(&si, sizeof si);
  si.cb = sizeof si;
  if (!CreateProcessA(NULL, line, NULL, NULL, FALSE, 0, NULL, dir, &si, &pi)) {
    say("FAILED: copied, but %s did not start (%lu)\n", argv[0], GetLastError());
    return 6;
  }
  say("OK: copied and started, pid %lu\n", pi.dwProcessId);
  CloseHandle(pi.hThread);
  CloseHandle(pi.hProcess);
  if (g_log) fclose(g_log);
  return 0;
}
