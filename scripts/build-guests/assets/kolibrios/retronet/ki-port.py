#!/usr/bin/env python3 -I
# ki-port.py SRC DST: moves "ICQ client for Kolibri" 0.1.30 to the present socket calls and fixes what stopped it
import pathlib
import re
import shutil
import sys

S, D = map(pathlib.Path, sys.argv[1:3])
shutil.rmtree(D, ignore_errors=True)
shutil.copytree(S, D)
here = pathlib.Path(__file__).parent


def edit(name, reps):
    p = D / name
    t = p.read_bytes().replace(b"\r\n", b"\n")
    for a, b, n in reps:
        a, b = (x.encode("cp866") for x in (a, b))
        c = t.count(a)
        if c != n:
            sys.exit(f"{name}: {a!r}: {c} found, {n} expected")
        t = t.replace(a, b)
    p.write_bytes(t)


edit(
    "ki.asm",
    [
        (";mcall 53, 8, ecx", "CLOSE_OLD", 1),
        ("mcall 53,2,[socket]", "call net_avail", 3),
        ("mcall 53,3,[socket]", "call net_getc", 3),
        ("mcall 53,9,ecx", "or eax, 1", 1),
        ("mcall 53, 5, ecx, edx, esi, 1", "call net_open", 1),
        ("mcall 5, 50", "mcall 5, 1", 1),
        ("mcall 53, 6, ecx", "call net_state", 2),
        ("mcall 53, 7, ecx, edx, sbuff", "call net_send", 1),
        ("mcall 53, 8, ecx", "call net_close", 1),
        ("CLOSE_OLD", "call net_close", 1),
        ('include "ssi.inc"', 'include "ssi.inc"\ninclude "netnew.inc"', 1),
        # the icon brings a running client back, it does not start a second one
        (
            "    mov  eax, fname\n    call    parseconf\n",
            "    call only_one\n    mov  eax, fname\n    call    parseconf\n",
            1,
        ),
        # signs on by itself and again when the line is lost
        # an empty line is not sent; after sending the field is empty and keeps the keyboard
        ("  send:\n", "  send:\n  cmp [inputbuff], byte 0\n  jz wait_event\n", 1),
        # the sign-on packet is built on the belief that the buffer is all zeros: true once only
        ("    mov dword [buff], 0x01000000 ;", "    call buff_zero\n    mov dword [buff], 0x01000000 ;", 1),
        # half a packet left when the line went: throw it away, or the program waits for the rest for ever
        ("    r_end:\n", "    r_end:\n    call net_rest\n", 1),
        ("    call sendmsg\n", "    call sendmsg\n    call box_after\n", 2),
        ("    key_edit_box inputbox\n", "    or word [inputbox+40], ed_focus\n    key_edit_box inputbox\n", 1),
        (";    call    sendkeep", "    call    net_idle", 1),
        ("    call showcfg\n", "", 1),  # it printed the password
        # CONNECT: drop the old line first
        (
            "  lea eax, [vtable + vartable.icqip]\n  call ip_parser\n  call htonl\n"
            "  data_debug 'IP:', eax\n\n  ;mov eax, ICQ_IP\n  mov ebx, ICQ_PORT\n  call srv_connect\n",
            "  mov ecx, [socket]\n  call net_close\n  call net_signon\n",
            1,
        ),
        # the password is scrambled in place: put it back after use
        (
            "    inc ebx\n    call strcpy\n    \n    mov [buff+edx+2], 3 ;",
            "    inc ebx\n    call strcpy\n    call roast\n    mov [buff+edx+2], 3 ;",
            1,
        ),
        # unknown parts of a message head: skip them, do not lose the message
        ("    jz m_snac_ch1_mess\n    jmp m_snac_msg_tlv_err", "    jz m_snac_ch1_mess\n    jmp m_snac_ch1_1", 1),
        ("mbuff db 2048 dup 0", "mbuff db 8192 dup 0", 1),
        ("MBUFF_SIZE              = 2048", "MBUFF_SIZE              = 8192", 1),
    ],
)
t = (D / "ki.asm").read_bytes()
# the author's trace lines: off
for s in (
    b"Closing socket",
    b"BOS Address: ",
    b"BOS Port: ",
    b"Unknown SNAC Family 1 recived, type ",
    b"TLV type",
    b"Unknown SNAC Family 13 Recived",
    b"Unknown SNAC recived",
    b"Unknown SNAC Family 9 Recived",
    b"Unknown SNAC Family 4 recived",
    b"Unknown SNAC Family 3 Recived",
):
    t, n = re.subn(rb"\n([ \t]*)((?:write|data)_debug[ \t]+')" + re.escape(s) + rb"'", rb"\n\1;\2" + s + rb"'", t)
    assert n == 1, (s, n)
t, n = re.subn(rb"\n[ \t]*mov eax, cfg_message\n[ \t]*xor ebx, ebx\n[ \t]*call writemsg", b"", t)
assert n == 1, n
# hex dumps meant for the author
t, n = re.subn(rb"\n[ \t]*push ebx\n[ \t]*mov ebx, NAME_LEN\n[ \t]*call print_mem\n[ \t]*pop ebx", b"", t)
assert n == 1, n
t = t.replace(b"UDATA\n", b"UDATA\nnbuf rb NBUF_SIZE\nsentbuff rb 512\n", 1)
assert b"nbuf rb" in t
(D / "ki.asm").write_bytes(t)
edit("parser_data.inc", [("'/sys/ki.cfg'", "'/kolibrios/network/ki.cfg'", 1)])
edit("ssi.inc", [("   data_debug 'SSI items:', ebx", "", 1), ("  mov ebx, 2\n  call print_mem\n", "", 1)])
for p in D.iterdir():
    if p.suffix.lower() in (".inc", ".mac"):
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
(D / "lang.inc").write_text("lang fix en\n")
shutil.copy(here / "netnew.inc", D)
