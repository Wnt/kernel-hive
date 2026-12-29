"""What each `stream.pointer.method` implies, as data.

Split out of validate_rules.py when that module reached its size cap: these four
tables are a ledger of the fleet's emulated input hardware, they are read by the
pointer rule and by nothing else, and they change whenever a station gains a new
KIND of pointer -- which is a different rhythm from the rules that consume them.
"""

from __future__ import annotations

# stream.pointer.method -> (the SH_INPUT_BACKEND values that can deliver it,
# device-ledger tokens the station MUST carry, tokens it must NOT carry). The
# backend column mirrors InputBackend in streamhost/streamhost/src/config/
# backends.rs; the ledger columns are what the launcher/emitArgs must show.
POINTER_METHODS: dict[str, tuple[set[str], tuple[str, ...], tuple[str, ...]]] = {
    # "none" admits mamesock and vicesock as well as disabled: a de-bridged
    # keyboard-only station has NO pointer, but its KEYS ride that backend --
    # the MAME module acks pointer verbs as silent no-ops (btns=0 axes=0), and
    # the vicesock sink rejects them outright.
    # x11test joins them for the heritage-terminal lane (vax43bsd, and mvs38 /
    # multics / its behind it): the exhibit is one xterm on a 1986 tty line, so
    # there is genuinely no pointing device to model, but the station's keys are
    # XTEST edges on its own Xvfb and that is the x11test sink.
    "none": (
        {"disabled", "mamesock", "vicesock", "x11test"},
        (),
        ("usb-tablet", "vmmouse", "gallery-hid-pci"),
    ),
    "qemu-usb-tablet": ({"dbus-abs"}, ("usb-tablet",), ()),
    "qemu-vmmouse": ({"dbus-abs"}, ("vmmouse", "vmport=on"), ("usb-tablet",)),
    "qemu-ps2-relative": ({"dbus-rel"}, (), ("usb-tablet",)),
    # The m68k q800's mouse is ADB. Same daemon backend as the PS/2 relative
    # stations and the same abs->rel bridge, but it is NOT a PS/2 mouse and the
    # ledger must not claim it is: the machine has no PS/2 controller, no USB
    # bus to hang a tablet off, and no absolute pointer path of any kind.
    "qemu-adb-relative": ({"dbus-rel"}, (), ("usb-tablet",)),
    # hp370: a graphics tablet on the HIL loop of the HP 9000/300, a property of its human interface board.
    "qemu-hil-tablet": ({"dbus-abs"}, ("hp300-hi.tablet=on",), ("usb-tablet",)),
    # mac99 via=pmu has BUILT-IN USB kbd+mouse and Mac OS 9 has no usb-tablet
    # driver; the launcher must add neither a tablet nor a second usb-mouse.
    "qemu-usb-hid-relative": ({"dbus-rel"}, (), ("usb-tablet", "-device usb-mouse")),
    # sculpt: an EXPLICIT relative USB mouse on an x86 EHCI controller. Genode's
    # usb_hid never binds QEMU's absolute usb-tablet (xHCI: a sprite that never
    # moves; EHCI: none), so the launcher attaches `-device usb-mouse` on
    # purpose and the ledger MUST show it -- the opposite of the mac99 rule.
    "qemu-usb-mouse-relative": ({"dbus-rel"}, ("-device usb-mouse",), ("usb-tablet",)),
    "gallery-hid": ({"gallery-hid"}, ("gallery-hid-pci",), ()),
    "warpd-agent": ({"warpd"}, (), ("usb-tablet",)),
    "mame-ioport": ({"mamecmd", "mamesock"}, (), ()),
    # macsys1: a MAME-native station whose pointer is neither a device nor a
    # closed loop. A Macintosh 128K's mouse is a quadrature encoder read through
    # the VIA -- 8-bit delta ioports, no hardware cursor to read back, and a ROM
    # that ACCELERATES the deltas at VBL (MEASURED 1.83 px/count trickling,
    # ~1.98 in a burst), so no gain is 1:1 and no register can correct one.
    # What is exact is the guest's OWN pointer state: the ctlsock module writes
    # the visitor's pixel into the documented low-memory globals (MTemp $828,
    # RawMouse $82C, Mouse $830) and sets CrsrNew $8CE := CrsrCouple $8CF so the
    # VBL cursor task republishes it. Zero mouse counts are issued. This is the
    # `qemu-guestram-abswrite` idea (rhapsody) carried to MAME, and `absolute:
    # true` is earned the same way -- by reading the guest's own coordinate back
    # after every write. No ledger token: a MAME-native station has no device
    # line to carry one, the binding lives in the fixture's MAME_CTL_ABS_RAM.
    "mame-guestram-abswrite": ({"mamesock"}, (), ()),
    # apple2gs: the same guest RAM, READ instead of written. The IIGS keeps its
    # cursor at $E1/00E9 (X) and $E1/00EB (Y), 16-bit LE, in GUEST pixels --
    # but those words are OUTPUTS: poking them sticks and never redraws, and
    # the next ADB poll republishes them from an accumulator that is in neither
    # banks $00/$01/$E0/$E1 nor the ADB micro's RAM (MEASURED 2026-09-13). So
    # the abswrite route does not transfer; the READ loop does. MOVEA reads
    # those two words through a save-item WINDOW (`m_megaii_ram@0x100E9:2`,
    # mame-ctlsock-ram-cursor.patch) and scales the guest pixel to the
    # published one with MAME_CTL_CAL_X/SX and CAL_Y/SY. `absolute: true` is
    # earned the way irix earns it -- by reading the guest's own coordinate
    # back after every step -- and is bounded by one ADB count == one guest
    # pixel: +-0.73 px on X, +-1.66 px on Y in published pixels.
    "mame-guestram-readloop": ({"mamesock"}, (), ()),
    # c64: GEOS keeps its pointer in mouseXPos/mouseYPos; vicectl's PTR verb
    # writes the visitor's place there, and the button is the emulated 1351's.
    "vice-guestram-abswrite": ({"viceptr"}, (), ()),
    # riscos3: the same closed loop again, but the sensor is a real HARDWARE
    # CURSOR register rather than guest RAM -- the Acorn VIDC1a draws the
    # pointer sprite at m_crtc_regs[CRTC_HCSR]/[CRTC_VCSR], so the machine
    # publishes where its own pointer is, exactly as the SGI's VC2 does for
    # irix. What made it reachable is that those are elements 6 and 14 of a
    # save_pointer'd u32[16], addressed as byte windows 24 and 56 inside the
    # item (mame-ctlsock-item-window-sized.patch), and that the Archimedes
    # keyboard's quadrature emitter had to stop discarding movement magnitude
    # first (mame-archimedes-kbd-mouse-carry.patch). `absolute: true` is
    # earned by measurement -- ten spread targets over two laps within
    # 3 px X / 2 px Y -- and bounded by one quadrature count == 1.84 px
    # across and 3.96 px down. No ledger token: a MAME-native station has no
    # device line to carry one; the binding lives in the fixture's
    # MAME_CTL_PTR_TAGS/CURSOR_ITEMS/CAL_* block.
    "mame-hwcursor-readloop": ({"mamesock"}, (), ()),
    "x11-xtest": ({"x11test"}, (), ()),
    "simh-light-pen": ({"dbus-abs"}, ("usb-tablet",), ()),
    # nextstep: Previous emulates a SummaGraphics MM 1201 digitiser on the NeXT's
    # own SCC serial port B, and NeXTSTEP 3.3's own tablet driver is attached
    # inside the golden, so an absolute target is one tablet_pen_move() and lands
    # on the commanded pixel. There is no QEMU here at all -- no usb-tablet, no
    # PS/2, no ADB -- so the device ledger must name none of them.
    "previous-tablet": ({"mamesock"}, (), ("usb-tablet",)),
    "xl1200-ivpv-abs": ({"mamesock"}, (), ("ivpv-mouse",)),
    # indyr4400: the closed-loop pointer, host-native and with no QEMU anywhere
    # in the path. Iris emulates the Indy's VC2 hardware cursor and computes
    # `cursor_reg - 31 + adjust` for the hotspot (src/compositor.rs) -- the
    # IDENTICAL arithmetic the MAME `irix` sibling's vc2 cursor swap exploits
    # against this same IRIX 6.5 X server. So MOVEA reads the register, emits
    # paced relative counts and converges, and `absolute: true` is earned by
    # reading the guest's own cursor position back, not by a device: the Indy
    # has a PS/2 mouse and no absolute device at all. The ledger token is the
    # launcher's two --setenv lines: the mamectl/1 socket the daemon talks to
    # and the pointer-mode knob that arms the loop inside the container. The
    # ledger reads the LAUNCHER, not the fixture, so those are what can be
    # checked -- the fixture then chooses vc2 or the shipped rel fallback.
    # x11warp is NOT an option here and must not be re-litigated: that sink
    # carries motion only, and buttons and keys on a host-native station have no
    # second channel to ride (the `amix` rollback, 2026-09-09).
    "iris-vc2-closedloop": (
        {"mamesock"},
        ("--setenv=IRIS_CTL_SOCK", "--setenv=IRIS_PTR_MODE"),
        ("usb-tablet",),
    ),
    # aix432: the fleet's second CLOSED-LOOP pointer and the first inside QEMU.
    # The 40p has a PS/2 mouse and no absolute device at all, so on the WIRE
    # this is still relative -- but AIX's X server drives the emulated Matrox
    # HARDWARE cursor, so the device model reads the guest's own pointer
    # position back out of the DAC's CURPOSX/Y registers and converges on it.
    # `absolute: true` is therefore earned by measurement, not by a device. The
    # ledger must show the control chardev the engine serves: without
    # `mga.ptrctl` the loop is not armed and the daemon has nothing to talk to.
    "qemu-mga-closedloop": ({"mgactl"}, ("mga.ptrctl",), ("usb-tablet",)),
    # hpuxvue: the aix432 loop ported to the hppa B160L. The machine has ONE
    # graphics path -- the built-in Artist framebuffer -- and a LASI PS/2 mouse
    # with no absolute device at all, so on the WIRE this is still relative.
    # But HP-UX 10.20's X server drives the Artist HARDWARE cursor, so the
    # device model reads the guest's own pointer position back out of the
    # CURSOR_POS/CURSOR_CTRL registers and converges on it: the Artist cursor
    # registers are the loop's sensor, and `absolute: true` is earned by
    # measurement (framebuffer-verified at 7 targets, --tol 1), not by a
    # device. The ledger must show the control chardev the engine serves:
    # without `artist.ptrctl` the loop is not armed and the daemon has nothing
    # to talk to.
    "qemu-artist-closedloop": ({"artistctl"}, ("artist.ptrctl",), ("usb-tablet",)),
    # v120: the Artist loop as a device of its own. kh-ptr (LEMU, streamhost/qemu-patches/lemu)
    # reads the hardware cursor of whatever card the machine has and converges on the target; the
    # Sun has a serial mouse and no absolute device. The ledger must show the device.
    "qemu-khptr-closedloop": ({"artistctl"}, ("kh-ptr,chardev=",), ("usb-tablet",)),
    # rhapsody: an absolute pointer with NO absolute device and NO control loop.
    # Rhapsody DR2 keeps its own pointer coordinate in a known guest-RAM
    # structure, so the commanded coordinate is simply WRITTEN there and one
    # small relative event is injected to make the window server republish it.
    # The hotspot never enters the path, and the display adapter is not involved
    # at all -- which is why this station's device set and golden are unchanged.
    # `absolute: true` is earned by reading the guest's own coordinate back after
    # every write; the control object refuses to write at all until it has
    # verified its address, so the ledger must show the `kh-ramabs` control
    # object. Without it the daemon has nothing to talk to.
    "qemu-guestram-abswrite": ({"ramabs"}, ("kh-ramabs",), ("usb-tablet",)),
    # sunos414: absolute through the GUEST'S OWN X SERVER, which is the only
    # station that reaches its pointer over the guest's network stack. The SS-5
    # has no absolute device and cg3 has no hardware cursor (hw/display/cg3.c
    # models a Bt458 palette and five FBC scratch registers -- there is nothing
    # to close a loop on), so neither a device nor a register can carry this.
    # What can: xnews runs -noauth on TCP :6000, so XWarpPointer is the actuator
    # and XQueryPointer the sensor, and `absolute: true` is earned by reading
    # the guest's own answer back. The ledger must show the loopback forward
    # that publishes that server -- without it the daemon has nothing to talk to
    # -- and must NOT claim a tablet the machine cannot have.
    # amix: the same actuator/sensor pair, reached through the `x11test` sink
    # with SH_X11TEST_MOTION=warp -- FS-UAE has no D-Bus edge path, so buttons
    # and keys stay on XTEST into the host Xvfb while motion goes to the
    # guest's X11R4 server over the launcher's loopback-only slirp redirect
    # (the patched uae_slirp_redir; stock 3.2.35 drops the option). The ledger
    # token is the same: without the redirect the daemon has nothing to warp.
    # slackware: its only NIC is a retronet tap, so the daemon dials the guest's
    # own bridge address and the ledger shows the tap instead of a forward.
    "x11-warp-absolute": ({"x11warp", "x11test"}, ("10.0.2.15:6000", "rn0,script=no"), ("usb-tablet",)),
    # ubuntu: motion through the guest X server, buttons on the usb-tablet the
    # machine carries. Linux 2.6.8 mousedev turns that tablet's motion into
    # deltas that drift, so the tablet clicks and does not aim. The X server is
    # reached over the retronet bridge; there is no hostfwd for the ledger.
    "x11-warp-tablet-buttons": ({"x11warp"}, ("usb-tablet",), ()),
    # hpm477: the HP M477's touch panel (machine hp-neptune) registers as an
    # absolute pointer of QEMU's input layer when the emulator project's patch
    # 0139 is switched on (-global hp-neptune-panel.abs-input=on), so the
    # daemon's ordinary dbus-abs path reaches it: SetAbsPosition in console
    # pixels, Press/Release(0) is the finger, moves while pressed are a drag.
    # Off by default in the model, so the ledger must show the property -- the
    # same binary without it has no pointer at all. Never a usb-tablet beside
    # it: the firmware has no HID driver, and the console's absolute pointer
    # must be the panel.
    "qemu-panel-abs-touch": ({"dbus-abs"}, ("hp-neptune-panel.abs-input=on",), ("usb-tablet",)),
}

# `pointer_mode` in the labctl matrix is the daemon's own backend -> abs/rel/
# warpd/none projection (InputBackend::pointer_mode()); labctl's `abs x y` and
# the UI's transport choice both key on it, so it must agree with `absolute`.
POINTER_MODE_BY_BACKEND = {
    "disabled": "none",
    "dbus-rel": "rel",
    "warpd": "warpd",
    "dbus-abs": "abs",
    "gallery-hid": "abs",
    "x11test": "abs",
    "mamecmd": "abs",
    "mamesock": "abs",
    "mgactl": "abs",
    "artistctl": "abs",
    "ramabs": "abs",
    "x11warp": "abs",
    # Keyboard-only by construction: InputBackend::pointer_mode() reports
    # "none" for ViceSock, and the sink has no pointer verb at all.
    "vicesock": "none",
    # The same socket with the PTR verb.
    "viceptr": "abs",
}
LEGACY_POINTER_BACKEND = {"abs": "dbus-abs", "rel": "dbus-rel", "warpd": "warpd", "none": "disabled"}
# serenityos gets QEMU's absolute VMware aux mouse from the q35 default
# `vmport=auto`, so its device ledger names neither `vmmouse` nor `vmport=on`
# (verified live: dbus SetAbsPosition lands 1:1, a relative delta is ignored).
POINTER_LEDGER_EXCEPTION = "pointer-vmmouse-implicit"

# Backends that construct NO InputRouter, mirroring the single seam that decides
# it: `InputRouter::from_config` in streamhost/streamhost/src/realtime_input.rs,
# whose first match arm is
#     InputBackend::Disabled | InputBackend::DbusAbs | InputBackend::DbusRel => return None
# Everything else builds a sink and therefore routes.
#
# DELIBERATELY A NEGATIVE SET, so it fails CLOSED: a backend added tomorrow is
# treated as routed on the day it is added rather than the day someone remembers
# to extend a positive list. Only add a name here after checking that arm.
NON_ROUTED_BACKENDS = {"disabled", "dbus-abs", "dbus-rel"}


def constructs_router(backend: str | None) -> bool:
    """Does this backend build an InputRouter? Absent backend -> no."""
    return bool(backend) and backend not in NON_ROUTED_BACKENDS
