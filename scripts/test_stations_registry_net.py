"""Guest containment lint: open user-mode networks are refused, in every spelling."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from stations_registry import validate_net as vn

HEAD = "nohup qemu-system-x86_64 \\\n  -machine pc \\\n"
TAIL = '  -qmp unix:$D/qmp.sock,server=on \\\n  -pidfile $D/qemu.pid &\necho "net none"\n'


def problems(network: str, before: str = "") -> int:
    return len(vn.launcher_problems(before + HEAD + network + TAIL))


class LauncherNetworkTest(unittest.TestCase):
    def test_contained_forms_pass(self) -> None:
        for network in (
            "  -net nic -net user,restrict=on \\\n",
            "  -nic none \\\n",
            "  -nodefaults \\\n",
            "  -netdev user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:5816-:22 -device e1000,netdev=n0 \\\n",
            '  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:"$P"-:22,restrict=on \\\n',
            "  -netdev tap,id=n0,ifname=x0,script=no \\\n",
        ):
            self.assertEqual(problems(network), 0, network)

    def test_open_forms_are_refused(self) -> None:
        for network in (
            "  -net nic -net user \\\n",
            "  -nic user \\\n",
            "  -nic user,model=e1000 \\\n",
            "  -netdev type=user,id=n0 \\\n",
            "  -netdev user,id=n0,restrict=off \\\n",
            '  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:"$P"-:22,hostfwd=tcp:127.0.0.1:"$Q"-:6000 \\\n',
        ):
            self.assertEqual(problems(network), 1, network)

    def test_no_network_option_is_refused(self) -> None:
        self.assertEqual(problems(""), 1)
        self.assertEqual(problems("", before="# -net nic -net user,restrict=on\n"), 1)

    def test_a_network_spliced_in_by_name_counts(self) -> None:
        self.assertEqual(problems("  $NETDEV \\\n", before='NETDEV="-netdev user,id=n0,restrict=on"\n'), 0)
        self.assertEqual(problems("  $NETDEV \\\n", before='NETDEV="-netdev user,id=n0"\n'), 1)
        self.assertEqual(problems("  $LOADVM \\\n", before='LOADVM="-loadvm golden"\n'), 1)

    def test_registry_arguments_and_guestfwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            errors: list[str] = []
            row = {"id": "t", "runtime": {"qemu": {"emitArgs": ["--extra", "-netdev user,id=n0 -device e1000"]}}}
            vn.validate_net([row], errors, root)
            self.assertEqual(len(errors), 1)
            (root / "t").mkdir()
            net = "  -netdev user,id=n0,restrict=on,guestfwd=tcp:10.0.2.9:80-cmd:true \\\n"
            (root / "t/qemu-streamhost.sh").write_text(HEAD + net + TAIL)
            errors = []
            vn.validate_net([], errors, root)
            self.assertEqual(len(errors), 1)

    def test_fsuae_needs_a_network_namespace(self) -> None:
        run = '"$BIN" \\\n  --amiga_model=A500 &\n'
        self.assertEqual(len(vn.fsuae_problems("nohup " + run)), 1)
        self.assertEqual(vn.fsuae_problems('nohup ip netns exec "$NS" ' + run), [])
        self.assertEqual(vn.fsuae_problems('WRAP=(unshare --net --)\nnohup "${WRAP[@]}" ' + run), [])
        self.assertEqual(len(vn.fsuae_problems('WRAP=()\nnohup "${WRAP[@]}" ' + run)), 1)

    def test_the_fleet_is_contained(self) -> None:
        errors: list[str] = []
        vn.validate_net([], errors)
        self.assertEqual(errors, [])
        self.assertEqual(vn.OPEN_USER_NET, {})


if __name__ == "__main__":
    unittest.main()
