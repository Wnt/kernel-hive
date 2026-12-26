"""kh-emu-run: what a command line becomes, and what the runner refuses."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import socket
import struct
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent / "host"))

from kh_emu import cli, helpers, plan, qcow2, seccomp  # noqa: E402


def planned(*args: str, cwd: str = "/d", **kw) -> plan.Plan:
    p = plan.Plan(station="x", directory="/d", slot=7, argv=["/usr/bin/qemu-system-i386", *args], **kw)
    return plan.build(p, cwd, {}, [])


class QemuPlanTest(unittest.TestCase):
    def test_host_ends_become_descriptors(self) -> None:
        p = planned(
            "-qmp", "unix:/d/qmp.sock,server=on,wait=off", "-monitor", "unix:/d/hmp,server,nowait",
            "-chardev", "socket,id=s,path=com1.sock,server=on,wait=off", "-serial", "chardev:s",
            "-netdev", "tap,id=n,ifname=t0,script=no,downscript=no", "-pidfile", "/d/qemu.pid",
        )  # fmt: skip
        kinds = [
            ("unix", "/d/qmp.sock"),
            ("unix", "/d/lamps.sock"),
            ("unix", "/d/hmp"),
            ("unix", "/d/com1.sock"),
            ("tap", "t0"),
        ]
        self.assertEqual(p.fds, kinds)
        self.assertEqual(p.pidfile, "/d/qemu.pid")
        text = " ".join(p.argv)
        self.assertNotIn("/d/", text)
        self.assertNotIn("script", text)
        self.assertIn("tap,id=n,fd=@FD4@", text)
        self.assertIn("-sandbox on,", text)

    def test_the_lamps_have_a_monitor_of_their_own(self) -> None:
        argv = planned("-qmp", "unix:/d/qmp.sock,server=on,wait=off", "-qmp", "unix:/d/b.sock,server,nowait").argv
        monitors = [argv[i + 1] for i, word in enumerate(argv) if word == "-mon"]
        self.assertEqual([m for m in monitors if "lamps" in m], ["chardev=khemu-lamps,mode=control"])
        self.assertEqual(len(monitors), 3)

    def test_disks_and_kvm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("a", "b", "c"):
                Path(tmp, name).write_bytes(b"\0" * 512)
            p = planned(
                "-drive", "file=a,format=raw,if=ide", "-drive", f"file={tmp}/b,readonly=on", "-cdrom", "c",
                "-machine", "pc,accel=kvm", cwd=tmp,
            )  # fmt: skip
            self.assertEqual(p.rw, [f"{tmp}/a"])
            self.assertEqual(p.ro, [f"{tmp}/b", f"{tmp}/c"])
        self.assertEqual(p.devices, ["/dev/kvm"])
        self.assertEqual(planned("-accel", "tcg").devices, [])

    def test_forwarded_ports(self) -> None:
        p = planned("-netdev", "user,id=n,restrict=on,hostfwd=tcp:127.0.0.1:5807-:22")
        self.assertEqual((p.ports, p.inet), ([5807], True))

    def test_a_reached_port_needs_no_restrict(self) -> None:
        self.assertEqual(planned("-netdev", "user,id=n,ipv6=off", reach=[6610]).ports, [])
        with self.assertRaises(plan.PlanError):
            planned("-netdev", "user,id=n,ipv6=off")

    def test_refused(self) -> None:
        for args in (
            ("-virtfs", "local,path=/"),
            ("-netdev", "user,id=n"),
            ("-netdev", "user,id=n,restrict=on,guestfwd=tcp:10.0.2.9:1-cmd:x"),
            ("-netdev", "user,id=n,restrict=on,hostfwd=tcp:0.0.0.0:1-:22"),
            ("-netdev", "bridge,id=n"),
            ("-netdev", "tap,id=n"),
            ("-chardev", "socket,id=s,host=127.0.0.1,port=1"),
            ("-chardev", "pipe,id=s,path=/d/p"),
            ("-serial", "/dev/ttyS0"),
            ("-drive", "file=nbd:127.0.0.1:1"),
            ("-blockdev", "file,filename=/d/x"),
            ("-daemonize",),
        ):
            with self.subTest(args=args), self.assertRaises(plan.PlanError):
                planned(*args)

    def test_slot_and_uids(self) -> None:
        self.assertEqual((planned().uid, planned().relay_uid), (400007, 401031))
        for slot in (0, 1024):
            with self.assertRaises(plan.PlanError):
                plan.build(plan.Plan("x", "/d", slot, ["/usr/bin/true"]), "/", {}, [])


class OtherEmulatorPlanTest(unittest.TestCase):
    def test_environment(self) -> None:
        env = {"MAME_SHM_PATH": "/d/fb", "SH_SESSION_KEY": "s", "KH_API_TOKEN": "s", "HOME": "/root", "LD_PRELOAD": "x"}
        p = plan.build(plan.Plan("x", "/d", 7, ["/opt/m/bin/m"]), "/", env, [])
        own = {"HOME": "/tmp", "PATH": "/usr/bin:/bin"}
        self.assertEqual(p.env, {"MAME_SHM_PATH": "/d/fb", **own})
        self.assertEqual(p.ro, ["/opt/m"])

    def test_named_media_stays_below_the_media_roots(self) -> None:
        words = ["-rompath", "/etc/passwd", "/root", "/data/vms/streamhost/assets/../../../etc/passwd", "/data/isos"]
        self.assertEqual(plan.named_media(words, set()), [])


def image(path: Path, backing: str = "", data_file: bool = False) -> None:
    head = struct.pack(">4sIQI", b"QFI\xfb", 3, 512 if backing else 0, len(backing)).ljust(72, b"\0")
    head += struct.pack(">Q", 4 if data_file else 0)
    path.write_bytes(head.ljust(512, b"\0") + backing.encode().ljust(512, b"\0"))


class BackingChainTest(unittest.TestCase):
    def test_chain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image(root / "base.qcow2")
            image(root / "mid.qcow2", "base.qcow2")
            image(root / "top", f"{tmp}/mid.qcow2")
            self.assertEqual(qcow2.chain(str(root / "top"), (tmp,)), [f"{tmp}/mid.qcow2", f"{tmp}/base.qcow2"])
            image(root / "over", f"{tmp}/_disk_image")
            image(root / "_disk_image")
            with self.assertRaises(ValueError):
                qcow2.chain(str(root / "over"), (tmp,))
            with mock.patch.object(qcow2, "BASE_IMAGES", {os.path.realpath(root / "_disk_image")}):
                self.assertEqual(qcow2.chain(str(root / "over"), ()), [f"{tmp}/_disk_image"])
            for bad in ("/etc/passwd", "nbd://h/x", "json:{}", "../../etc/passwd"):
                image(root / "bad", bad)
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    qcow2.chain(str(root / "bad"), (tmp,))


class HelperTest(unittest.TestCase):
    def test_export_links_only_a_file_of_the_emulator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp, "emu")
            work.mkdir()
            self.assertFalse(helpers.export(str(work), tmp, "fb", os.getuid()))
            (work / "fb").write_text("x")
            self.assertTrue(helpers.export(str(work), tmp, "fb", os.getuid()))
            self.assertTrue(os.path.samefile(work / "fb", Path(tmp, "fb")))
            (work / "ln").symlink_to("/etc/passwd")
            with self.assertRaises(RuntimeError):
                helpers.export(str(work), tmp, "ln", os.getuid())
            self.assertFalse(os.path.lexists(Path(tmp, "ln")))

    def test_relay_passes_bytes_both_ways_and_ends_with_the_emulator(self) -> None:
        # Same namespace here, so the listener hands out what it accepts on another port.
        server = socket.create_server(("127.0.0.1", 0))
        front = socket.create_server(("127.0.0.1", 0))

        class Front:
            """The listener, claiming the inner server's port as its own."""

            fileno, accept, setblocking = front.fileno, front.accept, front.setblocking
            getsockname = staticmethod(server.getsockname)

        read, write = os.pipe()  # readable once closed, as a pidfd is once the process ends
        thread = threading.Thread(target=helpers.relay, args=(read, [Front()]), daemon=True)
        thread.start()
        client = socket.create_connection(front.getsockname())
        inner, _ = server.accept()
        payload = os.urandom(300_000)
        for sender, receiver in ((client, inner), (inner, client)):
            threading.Thread(target=sender.sendall, args=(payload,)).start()
            got = b""
            while len(got) < len(payload):
                got += receiver.recv(65536)
            self.assertEqual(got, payload)
        os.close(write)
        thread.join(5)
        self.assertFalse(thread.is_alive())
        for each in (client, inner, server, front):
            each.close()


def _load_confine():
    path = Path(__file__).parent / "build-guests/nextstep/criu-confine.py"
    spec = importlib.util.spec_from_file_location("criu_confine", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CriuImageTest(unittest.TestCase):
    """criu restores what an image names, so an image must name no more than this."""

    def test_groups_capabilities_and_filter(self):
        tool = _load_confine()

        def field(num, val):
            if isinstance(val, int):
                return tool.enc(num << 3) + tool.enc(val)
            return tool.enc(num << 3 | 2) + tool.enc(len(val)) + val

        caps = b"".join(field(num, 0x3000) + field(num, 0x1FF) for num in tool.CAPS)
        creds = field(1, 999) + caps + field(14, 0) + field(18, 1)
        core = field(1, 1) + field(5, field(1, 0) + field(10, creds) + field(13, b"previous"))
        with tempfile.TemporaryDirectory() as tmp:
            program = os.path.join(tmp, "filter")
            seccomp.Filter(inet=True, kvm=False, packet=True).export(program)
            Path(tmp, "core-1.img").write_bytes(bytes(8) + struct.pack("<I", len(core)) + core)
            Path(tmp, "seccomp.img").write_bytes(b"magic123" + bytes(4))

            def run(arg):
                with mock.patch.object(sys, "argv", ["", tmp, arg]), contextlib.redirect_stdout(io.StringIO()):
                    return tool.main()

            self.assertEqual([run("--check"), run(program), run("--check")], [1, 0, 0])
            entry = Path(tmp, "core-1.img").read_bytes()[12:]
            thread = {num: val for num, _, _, val in tool.fields(entry)}[5]
            values = {num: val for num, _, _, val in tool.fields(thread)}
            self.assertEqual((values[11], values[12], values[13]), (2, 0, b"previous"))
            new = [(num, val) for num, _, _, val in tool.fields(values[10])]
            self.assertEqual(new, [(1, 999), *((n, v) for n in tool.CAPS for v in (0x2000, 0)), (18, 1)])
            self.assertIn(Path(program).read_bytes(), Path(tmp, "seccomp.img").read_bytes())


class CommandLineTest(unittest.TestCase):
    def test_named_network(self) -> None:
        def made(*args: str) -> plan.Plan:
            return cli.make_plan(*cli.parse(["--slot", "7", "--dir", "/d", *args, "x", "--", "/usr/bin/env"]))

        self.assertTrue(made("--netns", "x-rn", "--dev", "/dev/net/tun").inet)
        for args in (["--dev", "/dev/net/tun"], ["--netns", "../1"], ["--netns", "x-rn", "--reach", "80"]):
            with self.assertRaises(plan.PlanError):
                made(*args)

    def test_slot_comes_from_the_station_port(self) -> None:
        options, command = cli.parse(["x", "--", "qemu-system-i386", "-m", "4"])
        self.assertEqual(command, ["qemu-system-i386", "-m", "4"])
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "station.env").write_text("SH_FPS=30\nSH_PORT=54187\n")
            self.assertEqual(cli.slot_of(options, tmp), 187)
            Path(tmp, "station.env").write_text("SH_PORT=8443\n")
            with self.assertRaises(plan.PlanError):
                cli.slot_of(options, tmp)


if __name__ == "__main__":
    unittest.main()
