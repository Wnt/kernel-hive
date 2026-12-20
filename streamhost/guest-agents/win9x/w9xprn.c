/* w9xprn.c - install a printer on a RUNNING Windows 95 / 98 guest, no reboot,
 * no wizard. Every step is the documented Win32 spooler call the Add Printer
 * wizard makes itself, so the spooler loads the result live:
 *
 *   W9XPRN addmon  <monitor name> <monitor dll>
 *       AddMonitor(level 2). The DLL must already be in C:\WINDOWS\SYSTEM.
 *       A monitor reads its own port list from the registry when it loads, so
 *       import the port's registry key BEFORE this call (regedit /s).
 *   W9XPRN adddrv  <driver name> <driver> <data file> <config> <help> <monitor|-> <dep,dep,...>
 *       AddPrinterDriver(level 3, version 0x400, datatype RAW). The files must
 *       already be in C:\WINDOWS\SYSTEM (EXTRACT them from the guest's CABs).
 *   W9XPRN addprn  <printer name> <port> <driver name>
 *       AddPrinter(level 2, print processor WinPrint, datatype RAW). A printer
 *       that already exists is left as is (exit 0).
 *   W9XPRN default <printer name> <driver file> <port>
 *       WIN.INI [windows] device= + WM_WININICHANGE broadcast: the Win9x
 *       definition of "the default printer".
 *   W9XPRN list
 *       EnumPrinters(level 2): name<TAB>port<TAB>driver[<TAB>(default)].
 *   W9XPRN script <file>
 *       Run the commands above, one per line (# = comment), stopping at the
 *       first failure. COMMAND.COM truncates a command line at 127 characters,
 *       which an adddrv line overruns, so a recipe ships its steps as a file
 *       (pushed with w9x-push.sh) and runs them with this. Do not name it
 *       PRN.* (or CON, AUX, NUL, LPTn, COMn): DOS sends those to the device.
 *
 * Arguments containing spaces must be double-quoted. Exit code 0 = done; the
 * GetLastError() code is printed on failure. Output goes to C:\W9XPRN.LOG
 * (appended), ending with "w9xprn: exit <code>" -- poll for that line.
 *
 * Why a GUI-subsystem program with a log file and not a console program on
 * stdout: a console program that calls the Win9x spooler (EnumPrinters,
 * AddMonitor, ...) from the exec channel never returned, and while it lived it
 * held warpnet's capture file open, which silences the exec channel for every
 * later command until the guest is reset. COMMAND.COM does not wait for a GUI
 * program, so the caller polls the log. No C runtime (mingw-w64's CRT startup
 * printed nothing at all on Win98 SE).
 * Recipe that uses it: scripts/build-guests/tiles/win98se-print/. */
#include <windows.h>
#include <winspool.h>

static HANDLE out;
static char msg[1024];

static void say(const char *s) {
    DWORD n;
    SetFilePointer(out, 0, NULL, FILE_END);
    WriteFile(out, s, lstrlenA(s), &n, NULL);
}

static int fail(const char *what) {
    wsprintfA(msg, "w9xprn: %s failed, error %lu\r\n", what, GetLastError());
    say(msg);
    return 2;
}

static void zero(void *p, int n) {
    volatile char *c = (volatile char *)p;
    while (n--) *c++ = 0;
}

static int addmon(char *name, char *dll) {
    MONITOR_INFO_2A m;
    m.pName = name;
    m.pEnvironment = "Windows 4.0"; /* NULL fails with 1805 on Win98 SE */
    m.pDLLName = dll;
    if (!AddMonitorA(NULL, 2, (LPBYTE)&m)) {
        if (GetLastError() == ERROR_PRINT_MONITOR_ALREADY_INSTALLED) {
            wsprintfA(msg, "w9xprn: monitor \"%s\" already installed\r\n", name);
            say(msg);
            return 0;
        }
        return fail("AddMonitor");
    }
    wsprintfA(msg, "w9xprn: monitor \"%s\" (%s) added\r\n", name, dll);
    say(msg);
    return 0;
}

static int adddrv(char **a) {
    static char deps[1024];
    char *d = deps, *p = a[6];
    while (*p && d < deps + sizeof deps - 2) { /* comma list -> MULTI_SZ */
        *d++ = (*p == ',') ? 0 : *p;
        p++;
    }
    *d++ = 0;
    *d = 0;
    DRIVER_INFO_3A di;
    zero(&di, sizeof di);
    di.cVersion = 0x400;
    di.pEnvironment = "Windows 4.0";
    di.pName = a[0];
    di.pDriverPath = a[1];
    di.pDataFile = a[2];
    di.pConfigFile = a[3];
    di.pHelpFile = a[4];
    di.pMonitorName = lstrcmpA(a[5], "-") ? a[5] : NULL;
    di.pDefaultDataType = "RAW";
    di.pDependentFiles = deps;
    if (!AddPrinterDriverA(NULL, 3, (LPBYTE)&di)) return fail("AddPrinterDriver");
    wsprintfA(msg, "w9xprn: driver \"%s\" added\r\n", a[0]);
    say(msg);
    return 0;
}

static int addprn(char *name, char *port, char *drv) {
    HANDLE h;
    if (OpenPrinterA(name, &h, NULL)) {
        ClosePrinter(h);
        wsprintfA(msg, "w9xprn: printer \"%s\" already exists\r\n", name);
        say(msg);
        return 0;
    }
    PRINTER_INFO_2A pi;
    zero(&pi, sizeof pi);
    pi.pPrinterName = name;
    pi.pPortName = port;
    pi.pDriverName = drv;
    pi.pPrintProcessor = "WinPrint";
    pi.pDatatype = "RAW";
    pi.Priority = 1;
    h = AddPrinterA(NULL, 2, (LPBYTE)&pi);
    if (!h) return fail("AddPrinter");
    ClosePrinter(h);
    wsprintfA(msg, "w9xprn: printer \"%s\" on %s (%s) added\r\n", name, port, drv);
    say(msg);
    return 0;
}

static int setdefault(char *name, char *drvfile, char *port) {
    char v[512];
    wsprintfA(v, "%s,%s,%s", name, drvfile, port);
    if (!WriteProfileStringA("windows", "device", v)) return fail("WriteProfileString");
    DWORD r;
    SendMessageTimeoutA(HWND_BROADCAST, WM_WININICHANGE, 0, (LPARAM) "windows", SMTO_ABORTIFHUNG, 5000, &r);
    wsprintfA(msg, "w9xprn: default printer = %s\r\n", v);
    say(msg);
    return 0;
}

static int list(void) {
    DWORD need = 0, n = 0, i;
    EnumPrintersA(PRINTER_ENUM_LOCAL, NULL, 2, NULL, 0, &need, &n);
    BYTE *b = (BYTE *)LocalAlloc(LPTR, need ? need : 1);
    if (!EnumPrintersA(PRINTER_ENUM_LOCAL, NULL, 2, b, need, &need, &n)) return fail("EnumPrinters");
    char def[512];
    GetProfileStringA("windows", "device", "", def, sizeof def);
    PRINTER_INFO_2A *p = (PRINTER_INFO_2A *)b;
    for (i = 0; i < n; i++) {
        int l = lstrlenA(p[i].pPrinterName), isdef;
        char c = def[l];
        def[l] = 0;
        isdef = !lstrcmpA(def, p[i].pPrinterName) && c == ',';
        def[l] = c;
        wsprintfA(msg, "%s\t%s\t%s%s\r\n", p[i].pPrinterName, p[i].pPortName, p[i].pDriverName,
                  isdef ? "\t(default)" : "");
        say(msg);
    }
    return 0;
}

/* Split in place: blanks separate, "..." groups, # starts a comment. */
static int split(char *p, char **av, int max) {
    int n = 0;
    while (*p && n < max) {
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (!*p || *p == '#') break;
        if (*p == '"') {
            av[n++] = ++p;
            while (*p && *p != '"') p++;
        } else {
            av[n++] = p;
            while (*p && *p != ' ' && *p != '\t' && *p != '\r' && *p != '\n') p++;
        }
        if (*p) *p++ = 0;
    }
    return n;
}

static int dispatch(int ac, char **av);

static int script(const char *path) {
    static char text[16384];
    DWORD got = 0;
    HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (f == INVALID_HANDLE_VALUE) return fail("open script");
    ReadFile(f, text, sizeof text - 1, &got, NULL);
    CloseHandle(f);
    text[got] = 0;
    char *line = text, *av[16];
    int rc = 0;
    while (!rc && *line) {
        char *nl = line;
        while (*nl && *nl != '\n') nl++;
        char *next = *nl ? nl + 1 : nl;
        *nl = 0;
        av[0] = "w9xprn";
        int ac = split(line, av + 1, 15) + 1;
        if (ac > 1) rc = dispatch(ac, av);
        line = next;
    }
    return rc;
}

static int is(const char *a, const char *b) { return !lstrcmpiA(a, b); }

static int dispatch(int ac, char **av) {
    if (ac >= 4 && is(av[1], "addmon")) return addmon(av[2], av[3]);
    if (ac >= 9 && is(av[1], "adddrv")) return adddrv(av + 2);
    if (ac >= 5 && is(av[1], "addprn")) return addprn(av[2], av[3], av[4]);
    if (ac >= 5 && is(av[1], "default")) return setdefault(av[2], av[3], av[4]);
    if (ac >= 2 && is(av[1], "list")) return list();
    if (ac >= 3 && is(av[1], "script")) return script(av[2]);
    say("usage: W9XPRN addmon|adddrv|addprn|default|list|script ... (see w9xprn.c)\r\n");
    return 1;
}

void kmain(void) {
    char *av[16];
    /* The first spooler call in a session starts SPOOL32.EXE, which inherits
     * this process's handles. Launched from the exec channel, those include
     * warpnet's capture file C:\WNEXEC.OUT on stdout, and a spooler holding it
     * open silences the exec channel until the guest is reset. Drop them. */
    CloseHandle(GetStdHandle(STD_INPUT_HANDLE));
    CloseHandle(GetStdHandle(STD_OUTPUT_HANDLE));
    CloseHandle(GetStdHandle(STD_ERROR_HANDLE));
    SetStdHandle(STD_INPUT_HANDLE, NULL);
    SetStdHandle(STD_OUTPUT_HANDLE, NULL);
    SetStdHandle(STD_ERROR_HANDLE, NULL);
    out = CreateFileA("C:\\W9XPRN.LOG", GENERIC_WRITE, FILE_SHARE_READ, NULL, OPEN_ALWAYS,
                      FILE_ATTRIBUTE_NORMAL, NULL);
    int ac = split(GetCommandLineA(), av, 16);
    int rc = dispatch(ac, av);
    wsprintfA(msg, "w9xprn: exit %d\r\n", rc);
    say(msg);
    CloseHandle(out);
    ExitProcess((UINT)rc);
}
