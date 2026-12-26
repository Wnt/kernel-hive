"""The admin trace reads, when the store takes too long."""

from __future__ import annotations

import unittest
from unittest import mock

import traces_reads

from . import routes


class TestSlowTraceRead(unittest.TestCase):
    def test_a_stopped_read_is_an_error_and_not_tracing_is_off(self):
        """spa's traceApi.ts reads a 503 as "no trace store is bound"."""
        store = mock.Mock()
        store.facets.side_effect = traces_reads.TooSlow("stopped after 10 s")
        replies = []
        with (
            mock.patch.object(routes, "_TRACES", store),
            mock.patch.object(routes, "_reply", lambda _h, code, body, *_: replies.append((code, body))),
        ):
            user = {"id": "u1", "name": "wnt", "role": "admin"}
            handler = mock.Mock(client_address=("127.0.0.1", 1), headers={})
            routes._route(handler, "/auth/traces/facets", mock.Mock(), user, {"sinceMs": 1})
        self.assertEqual(replies[0][0], 500)
        self.assertIn("stopped after 10 s", replies[0][1]["error"])


if __name__ == "__main__":
    unittest.main()
