#!/usr/bin/env python3
"""Lays SunFreeware packages out as one tree for `programs.sh` and packs it as pg.tar.

    pack-pidgin.py PACKAGES_DIR PASSWORD_FILE OUT_DIR

PACKAGES_DIR holds the .gz packages of docs/lab/retronet/STATION-v120.md. The password goes into OUT_DIR
only: never into the repo. Make a CD of the tar with any ISO 9660 tool, one file, name pg.tar.
"""

import fnmatch
import gzip
import os
import shutil
import subprocess
import sys

UIN = "12000"
KEEP = (
    "bin/pidgin lib/pidgin/*.so lib/gtk-2.0/*.so lib/pango/*.so etc/fonts/* etc/gtk-2.0/* etc/pango/* "
    "share/pixmaps/pidgin/* share/sounds/* share/themes/* share/purple/*"
).split()
PLUGINS = "autoaccept idle joinpart libaim libicq liboscar offlinemsg psychic statenotify".split()
NOT_LIBS = "libstdc libg2c libgnt libmenu libpanel libform libncurses preload libexpat.so.1 libgdk_pixbuf_xlib".split()

WRAPPER = """#!/bin/sh
# Pidgin 2.2.1 with its own GTK+ 2.12 libraries in /opt/pidgin/lib
LD_LIBRARY_PATH=/opt/pidgin/lib; LC_ALL=iso_8859_1; HOME=/; FONTCONFIG_FILE=/opt/pidgin/fonts.conf
export LD_LIBRARY_PATH LC_ALL HOME FONTCONFIG_FILE
exec /usr/local/bin/pidgin "$@"
"""
FONTS = """<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/openwin/lib/X11/fonts/TrueType</dir>
<dir>/usr/openwin/lib/X11/fonts/Type1</dir>
<cachedir>/var/tmp/pidgin-fontconfig</cachedir>
<match target="font"><edit name="antialias" mode="assign"><bool>true</bool></edit></match>
</fontconfig>
"""
SETTINGS = [
    ("server", "string", "10.99.0.2"),
    ("port", "int", 5190),
    ("authorization", "bool", 0),
    ("web_aware", "bool", 0),
    ("use_rv_proxy", "bool", 0),
    ("encoding", "string", "ISO-8859-1"),
]
PREFS = {
    "purple": {
        "away": {"idle_reporting": "none", "away_when_idle": False, "auto_reply": "never"},
        "savedstatus": {"startup_current_status": True},
        "logging": {"log_ims": False, "log_chats": False},
    },
    "pidgin": {
        "blist": {
            "show_offline_buddies": True,
            "show_empty_groups": False,
            "list_visible": True,
            "x": 1030,
            "y": 330,
            "width": 235,
            "height": 300,
        },
        "docklet": {"show": "never"},
        "sound": {"method": "none"},
    },
}


def cpio(b):
    """The members of a package data stream: two cpio archives with ASCII headers (070701), four-byte aligned."""
    i = 0
    while (i := b.find(b"070701", i)) >= 0:
        field = [int(b[i + 6 + 8 * k : i + 14 + 8 * k], 16) for k in range(13)]
        mode, size, name_size = field[1], field[6], field[11]
        name = b[i + 110 : i + 109 + name_size].decode("latin-1")
        data = (i + 110 + name_size + 3) & ~3
        i = data + size
        if name != "TRAILER!!!":
            yield name, mode, b[data:i]


def unpack(package, out):
    modes = {}
    with gzip.open(package) as f:
        members = list(cpio(f.read()))
    for name, mode, data in members:
        parts = name.split("/")
        if name == "pkgmap":
            for q in map(str.split, data.decode("latin-1").splitlines()):
                if len(q) > 4 and q[1] == "f" and q[4].isdigit():
                    modes[q[3]] = int(q[4], 8)
                if len(q) > 3 and q[1] == "s" and "=" in q[3]:
                    link, to = q[3].split("=", 1)
                    if link.startswith("/") or ".." in link.split("/"):
                        continue
                    path = os.path.join(out, link)
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    if not os.path.lexists(path):
                        os.symlink(to, path)
        elif parts[0] == "reloc" and mode & 0o170000 == 0o100000 and ".." not in parts:
            path = os.path.join(out, *parts[1:])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            os.chmod(path, modes.get("/".join(parts[1:]), 0o644) & 0o777 | 0o200)


def prefs(d, depth=1):
    r = ""
    for k, v in d.items():
        p = " " * depth
        if isinstance(v, dict):
            r += f"{p}<pref name='{k}'>\n{prefs(v, depth + 1)}{p}</pref>\n"
        else:
            t = "bool" if isinstance(v, bool) else "int" if isinstance(v, int) else "string"
            r += f"{p}<pref name='{k}' type='{t}' value='{v if t == 'string' else int(v)}'/>\n"
    return r


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, mode)


def main(packages, password_file, out):
    raw, pk = f"{out}/all", f"{out}/pk"
    for p in sorted(os.listdir(packages)):
        if p.endswith(".gz"):
            unpack(f"{packages}/{p}", raw)
    os.makedirs(f"{pk}/opt/pidgin/lib")
    for n in os.listdir(f"{raw}/lib"):
        if ".so" in n and not n.startswith(tuple(NOT_LIBS)):
            shutil.copy2(f"{raw}/lib/{n}", f"{pk}/opt/pidgin/lib/{n}", follow_symlinks=False)
    for d, _, files in os.walk(raw):
        for n in files:
            r = os.path.relpath(f"{d}/{n}", raw)
            plugin = r.startswith("lib/purple-2/") and ".so" in n and n.startswith(tuple(PLUGINS))
            if plugin or any(fnmatch.fnmatch(r, k) for k in KEEP):
                os.makedirs(os.path.dirname(f"{pk}/usr/local/{r}"), exist_ok=True)
                shutil.copy2(f"{d}/{n}", f"{pk}/usr/local/{r}", follow_symlinks=False)
    with open(password_file, encoding="ascii") as f:
        password = f.read().strip()
    rows = "".join(f"   <setting name='{n}' type='{t}'>{v}</setting>\n" for n, t, v in SETTINGS)
    head = "<?xml version='1.0' encoding='UTF-8' ?>\n\n"
    write(
        f"{pk}/.purple/accounts.xml",
        f"""{head}<account version='1.0'>
 <account>
  <protocol>prpl-icq</protocol>
  <name>{UIN}</name>
  <password>{password}</password>
  <alias>v120</alias>
  <settings>
{rows}  </settings>
  <settings ui='gtk-gaim'>
   <setting name='auto-login' type='bool'>1</setting>
  </settings>
  <proxy><type>none</type></proxy>
 </account>
</account>
""",
        0o600,
    )
    write(f"{pk}/.purple/prefs.xml", f"{head}<pref version='1' name='/'>\n{prefs(PREFS)}</pref>\n", 0o600)
    write(f"{pk}/usr/local/bin/icq", WRAPPER, 0o755)
    write(f"{pk}/usr/local/lib/charset.alias", "646 ASCII\nISO8859-1 ISO-8859-1\nISO646-US ASCII\n")
    write(f"{pk}/opt/pidgin/fonts.conf", FONTS)
    subprocess.check_call(
        ["tar", "--format", "ustar", "-cf", f"{out}/pg.tar", "-C", pk, "."], env={**os.environ, "COPYFILE_DISABLE": "1"}
    )


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
