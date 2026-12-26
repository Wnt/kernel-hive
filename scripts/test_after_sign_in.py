"""Where the sign-in page goes afterwards: only ever to a page of the same site."""

from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

COMMON = Path(__file__).resolve().parent / "serve" / "authui" / "common.js"
SITE = "https://gallery.example.com"
CASES = {
    "": f"{SITE}/",
    "?next=/admin": f"{SITE}/admin",
    "?next=/admin/observability%3Fclass%3Dhuman%26limit%3D50": f"{SITE}/admin/observability?class=human&limit=50",
    "?next=//elsewhere.example.net/x": "/",
    "?next=/%5Celsewhere.example.net": "/",
    "?next=/%09/elsewhere.example.net": "/",
    "?next=https://elsewhere.example.net/": "/",
    "?next=https://gallery.example.com@elsewhere.example.net/": "/",
    "?next=javascript:alert(1)": "/",
    "?next=blob:https://gallery.example.com/x": "/",
    "?next=data:text/html,x": "/",
    "?next=http://[": "/",
}


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestAfterSignIn(unittest.TestCase):
    def test_only_this_site(self):
        script = (
            "const [src, site, cases] = process.argv.slice(1);"
            "import('data:text/javascript;base64,' + src).then((m) => console.log(JSON.stringify("
            "JSON.parse(cases).map((search) => m.afterSignIn({ search, origin: site })))));"
        )
        source = subprocess.run(["base64", "-w0", str(COMMON)], capture_output=True, text=True, check=True).stdout
        args = ["node", "-e", script, source, SITE, json.dumps(list(CASES))]
        got = json.loads(subprocess.run(args, capture_output=True, text=True, check=True, timeout=30).stdout)
        self.assertEqual(dict(zip(CASES, got, strict=True)), CASES)


if __name__ == "__main__":
    unittest.main()
