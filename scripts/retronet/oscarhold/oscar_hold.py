#!/usr/bin/env python3
"""Keep a sleeping machine's messenger signed in.

A station nobody watches is paused, and its TCP with it. The OSCAR server gives a
silent client up after 2 to 16 minutes. Most messengers then sign in again by
themselves; ICQ 3.4 for the Mac does not: it still shows "Available", and the first
message a visitor sends fails ("The send operation has time out").

So these stations reach the server through this relay. It runs beside the server,
which sees a client that always answers, and it waits a day for the machine itself.
What the server sends meanwhile is delivered when the machine wakes.

The kernel redirects the stations of OSCAR_HOLD_CLIENTS here (retronet-oscar-hold.service);
without the relay they reach the server directly, as before. A machine that was reset
signs in anew, and the server then closes the old session, which ends its relay too.
"""

from __future__ import annotations

import asyncio
import os
import socket

LISTEN = int(os.environ.get("OSCAR_HOLD_PORT", "5290"))
SERVER = os.environ.get("OSCAR_HOLD_SERVER", "10.99.0.2:5190")
PATIENCE_MS = int(os.environ.get("OSCAR_HOLD_PATIENCE_SECS", "86400")) * 1000
BUFFER = 1 << 20  # what may wait for one sleeping machine; more ends its session


async def pump(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    while data := await reader.read(65536):
        writer.write(data)
        if writer.transport.get_write_buffer_size() > BUFFER:
            raise ConnectionError("too much waits for a machine that does not read")


async def relay(client_in: asyncio.StreamReader, client_out: asyncio.StreamWriter) -> None:
    peer = "{}:{}".format(*client_out.get_extra_info("peername")[:2])
    client_out.get_extra_info("socket").setsockopt(socket.IPPROTO_TCP, socket.TCP_USER_TIMEOUT, PATIENCE_MS)
    host, _, port = SERVER.rpartition(":")
    why, server_out = "closed", None
    try:
        server_in, server_out = await asyncio.open_connection(host, int(port))
        print(f"{peer} connected", flush=True)
        ways = [asyncio.create_task(pump(client_in, server_out)), asyncio.create_task(pump(server_in, client_out))]
        done, rest = await asyncio.wait(ways, return_when=asyncio.FIRST_COMPLETED)
        for way in rest:
            way.cancel()
        await asyncio.gather(*rest, return_exceptions=True)
        why = "machine closed" if ways[0] in done else "server closed"
        for way in done:
            way.result()
    except OSError as exc:
        why = f"{why}: {exc}"
    finally:
        for writer in (client_out, server_out):
            if writer:
                writer.close()
        print(f"{peer} {why}", flush=True)


async def main() -> None:
    server = await asyncio.start_server(relay, "0.0.0.0", LISTEN)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
