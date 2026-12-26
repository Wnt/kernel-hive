"""The museum's public addresses: which one a request came to, and what that one does.

  the main one    PUBLIC_HOST. Every link the server makes names it.
  the first one   PASSKEY_HOST. Passkeys are bound to a host name for good, and all of ours are
                  bound to this one. It serves the whole museum, and `OLD_HOST_MOVES=1` makes it
                  send visitors on to the main one. The sign-in pages stay, and so does whoever is
                  signed in there: a session is a cookie, and cookies do not go along.
  the others      PUBLIC_ALIASES, and `www.` before any of them: they only send on.

A passkey of the first address opens the main one because the browser reads
https://PASSKEY_HOST/.well-known/webauthn (Related Origin Requests) and finds the main
address listed there. So the first address has to go on working for as long as there are passkeys.

Whoever is sent on arrives with `?came=<host>`, which spa/src/data/presence.ts reads and takes out
of the address bar; visits.py counts it. The site they came from needs no such help, because a
browser keeps the referrer through a redirect.
"""

from __future__ import annotations

import json
import os
from urllib.parse import urlencode, urlsplit

from config import PUBLIC_HOST, PUBLIC_ORIGIN

PASSKEY_HOST = os.environ.get("PASSKEY_HOST", "") or PUBLIC_HOST
ALIASES = tuple(h for h in os.environ.get("PUBLIC_ALIASES", "").split(",") if h)
OLD_HOST_MOVES = os.environ.get("OLD_HOST_MOVES", "0") == "1"

WELL_KNOWN = "/.well-known/webauthn"
#: Pages that a passkey is used on, and the way out for a browser that cannot use it elsewhere.
_SIGN_IN = ("/login", "/link", "/account", "/admin")


def host_of(headers) -> str:
    """The host name a request was sent to, without the port."""
    try:
        return (urlsplit(f"//{headers.get('Host') or ''}").hostname or "").rstrip(".")
    except ValueError:
        return ""


def plain(host: str) -> str:
    return host.removeprefix("www.")


def ours() -> tuple[str, ...]:
    """Every name of the museum, the main one first."""
    return tuple(dict.fromkeys(h for h in (PUBLIC_HOST, PASSKEY_HOST, *ALIASES) if h))


def served(headers) -> str:
    """The address whose pages this request belongs to: the first one, or else the main one."""
    return PASSKEY_HOST if host_of(headers) == PASSKEY_HOST else PUBLIC_HOST


def origin(headers) -> str:
    return PUBLIC_ORIGIN if served(headers) == PUBLIC_HOST else f"https://{PASSKEY_HOST}"


def origins() -> tuple[str, ...]:
    """The origins whose pages may use the passkeys."""
    return tuple(dict.fromkeys((PUBLIC_ORIGIN, f"https://{PASSKEY_HOST}")))


def sent_by(said: object) -> str:
    """The address that sent a visitor on, as their page tells it; '' for none of ours."""
    name = plain(said.lower()) if isinstance(said, str) else ""
    return name if name in ours() else ""


def moved(headers, target: str, signed_in) -> str:
    """Where to send a GET that came to another address than it should; '' to answer it here."""
    host = host_of(headers)
    sent = urlsplit(target)
    path = sent.path if sent.path.startswith("/") else "/"
    page = "text/html" in (headers.get("Accept") or "")
    sign_in = any(path == p or path.startswith(p + "/") for p in _SIGN_IN)
    if host == PASSKEY_HOST != PUBLIC_HOST:
        if not (OLD_HOST_MOVES and page) or sign_in or path.startswith("/auth/") or signed_in():
            return ""
    elif host == PUBLIC_HOST or plain(host) not in ours():
        return ""
    query = sent.query
    if page and not sign_in and plain(host) != PUBLIC_HOST:
        query = "&".join(q for q in (query, urlencode({"came": plain(host)})) if q)
    return PUBLIC_ORIGIN + path + (f"?{query}" if query else "")


def answer(handler, path: str, signed_in) -> bool:
    """The requests that are about the addresses themselves. Whether this was one."""
    if path == WELL_KNOWN:
        body = json.dumps({"origins": list(origins())})
        handler._send(200, body, "application/json", extra={"Cache-Control": "max-age=300"})
        return True
    to = moved(handler.headers, handler.path, signed_in)
    if to:
        # The first address goes on working, so a browser must not remember that it sent one on.
        code = 302 if served(handler.headers) == PASSKEY_HOST != PUBLIC_HOST else 301
        handler._send(code, "", "text/plain", cache=False, extra={"Location": to})
    return bool(to)
