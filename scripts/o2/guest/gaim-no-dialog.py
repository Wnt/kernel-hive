#!/usr/bin/env python3
"""gaim-no-dialog.py IN OUT : SGI Freeware's gaim 0.64 (n32) without its "Connection Error" window.

A restored or long paused machine finds its connection dead. Gaim's autorecon plugin
signs in again by itself; the window would be the first thing a visitor sees.
In hide_login_progress_common() the code that makes the window gives way to a branch to
what follows it: the login meter still goes, and the plugins are told as before."""

import hashlib
import sys
from pathlib import Path

SUM = "e198d66591d16b28ba4b80c1493129a31c3ee184e6f7a97f00008d55d4ee579b"
AT = 0x99164  # file offset of 0x10099164
OLD = bytes.fromhex("16600024 00409025 8f99837c 0320f809 24040008 00409825 00405025 02404025")
NEW = bytes.fromhex("00000000 00409025 dfb10008 dfbe0018 16000025 00000000 10000014 00000000")
d = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(d).hexdigest() != SUM or d[AT : AT + 32] != OLD:
    sys.exit("not the gaim this patch is for")
Path(sys.argv[2]).write_bytes(d[:AT] + NEW + d[AT + 32 :])
