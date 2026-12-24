"""Tests for signing in with a passkey, end to end on the server side.

Run like test_auth.py: python3-fido2 must be installed, no browser is needed.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from fido2.cose import ES256
from fido2.utils import websafe_encode
from fido2.webauthn import AttestedCredentialData

from .passkeys import credential_to_b64
from .service import AuthError, AuthService


class TestPasskeyLogin(unittest.TestCase):
    """The whole sign-in ceremony, answered by a software key instead of a
    browser: real options, real signatures, fido2's own verification."""

    RP_ID = "example.test"
    ORIGIN = "https://example.test"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.svc = AuthService(Path(tmp.name) / "auth-state.json", self.RP_ID, "Test Gallery", self.ORIGIN)
        self.keys = {}
        # More passkeys than the 20 ids Firefox accepts in allowCredentials.
        for i in range(25):
            key = ec.generate_private_key(ec.SECP256R1())
            cred_id = f"cred-{i}".encode()
            cred = AttestedCredentialData.create(b"\x00" * 16, cred_id, ES256.from_cryptography_key(key.public_key()))
            user = self.svc.store.add_user_with_id(f"user-{i}", f"User {i}", "viewer")
            self.svc.store.add_credential(user["id"], websafe_encode(cred_id), credential_to_b64(cred), "Test")
            self.keys[cred_id] = (key, user)

    def answer(self, options, cred_id, key, origin=ORIGIN):
        client = json.dumps({"type": "webauthn.get", "challenge": options["challenge"], "origin": origin}).encode()
        # rpIdHash, flags (user present + verified), signature counter 0.
        auth = hashlib.sha256(options["rpId"].encode()).digest() + b"\x05" + bytes(4)
        signature = key.sign(auth + hashlib.sha256(client).digest(), ec.ECDSA(hashes.SHA256()))
        return {
            "id": websafe_encode(cred_id),
            "rawId": websafe_encode(cred_id),
            "type": "public-key",
            "clientExtensionResults": {},
            "response": {
                "clientDataJSON": websafe_encode(client),
                "authenticatorData": websafe_encode(auth),
                "signature": websafe_encode(signature),
            },
        }

    def test_the_login_options_never_list_credentials(self):
        _, options = self.svc.begin_login("1.2.3.4")
        self.assertFalse(options.get("allowCredentials"))
        self.assertEqual(options["rpId"], self.RP_ID)
        json.dumps(options)

    def test_every_registered_passkey_still_signs_in_as_its_owner(self):
        for i, (cred_id, (key, user)) in enumerate(self.keys.items()):
            ip = f"10.0.0.{i}"
            cid, options = self.svc.begin_login(ip)
            who, token = self.svc.finish_login(cid, self.answer(options, cred_id, key), ip, "Firefox")
            self.assertEqual(who["id"], user["id"])
            self.assertTrue(token)

    def assertRefused(self, cid, response):
        with self.assertRaises(AuthError):
            self.svc.finish_login(cid, response, "1.2.3.4", "Firefox")

    def test_an_unregistered_passkey_is_refused(self):
        cid, options = self.svc.begin_login("1.2.3.4")
        self.assertRefused(cid, self.answer(options, b"stranger", self.keys[b"cred-0"][0]))

    def test_another_keys_signature_is_refused(self):
        cid, options = self.svc.begin_login("1.2.3.4")
        self.assertRefused(cid, self.answer(options, b"cred-0", self.keys[b"cred-1"][0]))

    def test_another_origin_is_refused(self):
        cid, options = self.svc.begin_login("1.2.3.4")
        self.assertRefused(cid, self.answer(options, b"cred-0", self.keys[b"cred-0"][0], "https://evil.test"))

    def test_an_answer_works_only_once(self):
        cid, options = self.svc.begin_login("1.2.3.4")
        response = self.answer(options, b"cred-0", self.keys[b"cred-0"][0])
        self.svc.finish_login(cid, response, "1.2.3.4", "Firefox")
        self.assertRefused(cid, response)


if __name__ == "__main__":
    unittest.main()
