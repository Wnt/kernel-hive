"""The invite: a link that lets a viewer in, a passkey ceremony for an admin.

Split out of test_auth.py, which carries the codes, the store and the device links.
"""

from __future__ import annotations

import time

from . import codes
from .passkeys import credential_from_b64
from .service import AuthError, AuthService
from .test_auth import StoreCase, _stored_credential


class _FinishedCeremony:
    """A registration the authenticator has completed, without an authenticator."""

    def __init__(self, ceremonies, cid: str):
        self._meta = ceremonies._pending[cid][1]

    def finish_registration(self, cid, response):
        return credential_from_b64(_stored_credential()), self._meta


class TestInviteLinks(StoreCase):
    """The invite as a LINK: it lets its holder in with no passkey at all, and
    keeps working until it expires."""

    def service(self) -> AuthService:
        return AuthService(self.path, "example.test", "Gallery", "https://example.test")

    def _issued(self, svc: AuthService, name: str = "Guest", role: str = "viewer") -> dict:
        admin = svc.store.add_user_with_id("u1", "Root", "admin")
        return svc.create_invite(admin, name, role)

    def test_the_url_carries_the_code_in_the_fragment(self):
        # A fragment is never sent to a server: not in the access log, not in a
        # Referer, not in any proxy between. That matters more here than for a
        # device link, because this URL is meant to be KEPT.
        svc = self.service()
        issued = self._issued(svc)
        self.assertEqual(issued["url"], f"https://example.test/login#{issued['code']}")

    def test_entering_creates_the_account_with_no_passkey(self):
        svc = self.service()
        issued = self._issued(svc, "Guest", "viewer")
        user, token, info = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual((user["name"], user["role"]), ("Guest", "viewer"))
        self.assertEqual(svc.store.credentials(user["id"]), [])
        self.assertEqual(svc.store.session_user(token)["id"], user["id"])
        self.assertFalse(info["returning"])
        self.assertFalse(info["hasPasskey"])

    def test_reopening_the_link_returns_the_SAME_person(self):
        # Not a second account with the same name — the bug the whole invite
        # design exists to avoid, now reachable by simply refreshing.
        svc = self.service()
        issued = self._issued(svc)
        first, _t1, _i1 = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        again, _t2, info = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual(first["id"], again["id"])
        self.assertEqual(len(svc.store.users()), 2)  # the admin, and the guest
        self.assertTrue(info["returning"])

    def test_a_passkey_less_session_cannot_outlive_the_invite(self):
        svc = self.service()
        issued = self._issued(svc)
        _u, _t, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        expiry = svc.store._doc["invites"][0]["expiresAtTs"]
        self.assertLessEqual(svc.store._doc["sessions"][0]["expiresAtTs"], expiry)

    def test_a_passkey_frees_the_session_from_the_invite(self):
        svc = self.service()
        issued = self._issued(svc)
        user, _t, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        svc.store.add_credential(user["id"], "cred1", _stored_credential(), "iPhone")
        _u2, _t2, info = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertTrue(info["hasPasskey"])
        expiry = svc.store._doc["invites"][0]["expiresAtTs"]
        self.assertGreater(svc.store._doc["sessions"][-1]["expiresAtTs"], expiry)

    def test_an_expired_link_lets_nobody_in(self):
        svc = self.service()
        issued = self._issued(svc)
        svc.store._doc["invites"][0]["expiresAtTs"] = int(time.time()) - 1
        with self.assertRaises(AuthError) as caught:
            svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual(caught.exception.status, 403)

    def test_a_revoked_link_lets_nobody_in(self):
        svc = self.service()
        issued = self._issued(svc)
        svc.revoke_invite(svc.store._doc["invites"][0]["tokenHash"][:16])
        with self.assertRaises(AuthError):
            svc.enter_invite(issued["code"], "1.2.3.4", "curl")

    def test_revoking_a_link_ends_the_sessions_it_opened(self):
        svc = self.service()
        issued = self._issued(svc)
        user, by_link, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        other = svc.store.add_user_with_id("u9", "Other", "viewer")
        theirs = svc.store.new_session(other["id"], "1.2.3.4", "curl")
        # The person has since registered a passkey and signed in with it.
        svc.store.add_credential(user["id"], "cred1", _stored_credential(), "iPhone")
        by_passkey = svc.store.new_session(user["id"], "1.2.3.4", "iPhone")
        svc.revoke_invite(svc.store._doc["invites"][0]["tokenHash"][:16])
        self.assertIsNone(svc.store.session_user(by_link))
        self.assertIsNotNone(svc.store.session_user(by_passkey))
        self.assertIsNotNone(svc.store.session_user(theirs))

    def test_revoking_ends_a_session_that_does_not_say_how_it_was_opened(self):
        svc = self.service()
        issued = self._issued(svc)
        user, _t, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        older = svc.store.new_session(user["id"], "1.2.3.4", "curl")
        svc.revoke_invite(svc.store._doc["invites"][0]["tokenHash"][:16])
        self.assertIsNone(svc.store.session_user(older))

    def test_an_admin_invite_is_redeemed_with_a_passkey_never_entered(self):
        svc = self.service()
        issued = self._issued(svc, "Second", "admin")
        with self.assertRaises(AuthError) as caught:
            svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual(caught.exception.status, 403)
        self.assertEqual(svc.store._doc["sessions"], [])
        cid, _options = svc.begin_redeem(issued["code"], "", "1.2.3.4")
        svc.ceremonies = _FinishedCeremony(svc.ceremonies, cid)
        user, token = svc.finish_redeem(cid, {}, "1.2.3.4", "curl")
        self.assertEqual((user["name"], user["role"]), ("Second", "admin"))
        self.assertEqual(len(svc.store.credentials(user["id"])), 1)
        self.assertEqual(svc.store.session_user(token)["id"], user["id"])
        # Once.
        with self.assertRaises(AuthError):
            svc.begin_redeem(issued["code"], "", "1.2.3.4")

    def test_a_revoked_admin_invite_cannot_finish_a_ceremony_it_began(self):
        svc = self.service()
        issued = self._issued(svc, "Second", "admin")
        cid, _options = svc.begin_redeem(issued["code"], "", "1.2.3.4")
        svc.revoke_invite(svc.store._doc["invites"][0]["tokenHash"][:16])
        svc.ceremonies = _FinishedCeremony(svc.ceremonies, cid)
        with self.assertRaises(AuthError):
            svc.finish_redeem(cid, {}, "1.2.3.4", "curl")
        self.assertEqual(len(svc.store.users()), 1)

    def test_a_promotion_needs_a_passkey_and_a_fresh_sign_in(self):
        svc = self.service()
        issued = self._issued(svc)
        admin = svc.store.user("u1")
        user, token, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        with self.assertRaises(AuthError) as caught:
            svc.set_role(admin, user["id"], "admin")
        self.assertEqual(caught.exception.status, 409)
        svc.store.add_credential(user["id"], "cred1", _stored_credential(), "iPhone")
        svc.set_role(admin, user["id"], "admin")
        self.assertIsNone(svc.store.session_user(token))
        with self.assertRaises(AuthError):
            svc.enter_invite(issued["code"], "1.2.3.4", "curl")

    def test_deleting_the_person_kills_their_link(self):
        # Otherwise the same URL would silently re-create the account an admin
        # had just removed, and the removal would mean nothing.
        svc = self.service()
        issued = self._issued(svc)
        user, _t, _i = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        svc.store.delete_user(user["id"])
        with self.assertRaises(AuthError):
            svc.enter_invite(issued["code"], "1.2.3.4", "curl")

    def test_days_left_counts_the_part_day_as_one(self):
        svc = self.service()
        issued = self._issued(svc)
        svc.store._doc["invites"][0]["expiresAtTs"] = int(time.time()) + 3600
        _u, _t, info = svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual(info["daysLeft"], 1)

    def test_a_junk_code_opens_nothing(self):
        svc = self.service()
        self._issued(svc)
        for junk in ("", "nope", codes.generate()):
            with self.assertRaises(AuthError):
                svc.enter_invite(junk, "1.2.3.4", "curl")

    def test_an_invite_code_is_refused_by_the_ceremony_path(self):
        # There is exactly ONE way an invite is used, so a stale client cannot
        # take the old route and create a second account from the same link.
        svc = self.service()
        issued = self._issued(svc)
        with self.assertRaises(AuthError):
            svc.begin_redeem(issued["code"], "", "1.2.3.4")

    def test_the_admin_list_says_whether_a_link_is_in_use(self):
        svc = self.service()
        issued = self._issued(svc)
        self.assertEqual([i["claimed"] for i in svc.people()["invites"]], [False])
        svc.enter_invite(issued["code"], "1.2.3.4", "curl")
        self.assertEqual([i["claimed"] for i in svc.people()["invites"]], [True])
