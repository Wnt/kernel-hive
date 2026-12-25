"""Which retronet addresses get a permanent neighbour entry."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("rn_neigh", Path(__file__).parent / "retronet" / "rn-neigh.py")
rn_neigh = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rn_neigh)


class TestWanted(unittest.TestCase):
    def test_dialled_stations_and_gateway_only(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rows = {
                "beos": {"retronet": {"address": "10.99.0.16"}, "operator": {"exec_host": "10.99.0.16"}},
                "ubuntu": {"retronet": {"address": "10.99.0.30"}},
                "nt4": {"retronet": {"address": "10.99.0.12"}, "operator": {"exec_host": "10.99.0.12"}},
                "lisa": {"retronet": {"address": "10.99.0.33"}},
                "c64": {},
            }
            for name, row in rows.items():
                (root / f"{name}.json").write_text(json.dumps(row))
            env = root / "local.env"
            env.write_text(
                "RN_BEOS_MAC=02:00:00:00:00:10\nRN_UBUNTU_MAC='02:00:00:00:00:1E'\n"
                "RN_LISA_MAC=02:00:00:00:00:21\nRN_NT4_MAC=oops\n"
            )
            conf = root / "951.conf"
            conf.write_text("net0: name=eth0,hwaddr=02:00:00:00:00:02,ip=10.99.0.2/24\n")
            pins, missing = rn_neigh.wanted(root, rn_neigh.local_env(env), ("10.99.0.2", conf))
            self.assertEqual(
                pins,
                {
                    "10.99.0.2": "02:00:00:00:00:02",
                    "10.99.0.16": "02:00:00:00:00:10",
                    "10.99.0.30": "02:00:00:00:00:1e",
                },
            )
            self.assertEqual(missing, ["nt4"])


if __name__ == "__main__":
    unittest.main()
