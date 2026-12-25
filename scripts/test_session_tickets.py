"""The gateway's ticket for a bounded session, byte for byte as the station reads it
(streamhost/streamhost/src/session_ticket.rs, `reads_what_the_gateway_mints`)."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from unittest import mock

# By path: the auth package itself needs the serving venv, this module does not.
SPEC = importlib.util.spec_from_file_location("tickets", Path(__file__).parent / "serve" / "auth" / "tickets.py")
tickets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tickets)

KEY = b"a-shared-secret-between-gateway-and-streamhost"


class TestTheSharedFormat(unittest.TestCase):
    def test_both_ends_agree(self):
        with (
            mock.patch.object(tickets.time, "time", return_value=1_800_000_000),
            mock.patch.object(tickets.secrets, "token_urlsafe", return_value="nonce"),
        ):
            play = tickets.mint_until(KEY, "win95", 1_800_003_620, view=False)
            view = tickets.mint_until(KEY, "win95", 0, view=True)
        self.assertEqual(play, "/wt/1800000300.nonce.tSSWrF4f6Vztx9aa99kfW4aRCXS8b_06XqpcFDNWphc.1800003620.p")
        self.assertTrue(view.endswith(".0.v"))


if __name__ == "__main__":
    unittest.main()
