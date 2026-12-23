# nokia9300-connections — facts for release notes

**What arrived:**
1. On the Nokia 9300, the Nokia.com link on the Desk opens the web browser on
   the address the phone shipped with, `http://am.mobile.nokia.com/am`. Before,
   opening it did nothing.
2. Tools › Conn. manager opens. It lists the web browser's connection with the
   data received and sent and a running duration, and Disconnect ends it.
   Before, it froze the whole phone for about a minute.
3. The clock shows Helsinki time in winter too. It ran one hour ahead, because
   the phone's saved settings remembered September's summer time.

**When:** live on 2026-12-23 at /os/nokia9300 (emulator fork s80-integration @ cad16c8cb,
golden v5 unchanged).

**What a visitor can do:**
- Open a page in Web, then look at Tools › Conn. manager.

**What is not there, and why:**
1. The page behind the Nokia.com link is not in the museum's internet, so the
   browser shows the museum's "Not in the Museum's Internet" page.
2. The connection's Details box leaves "Applications" empty.

**What was hard:**
1. The phone's connection monitor asks to be told when a network interface
   comes up, and waits. The emulator answered at once with nothing in it, so the
   phone asked again, thousands of times. The request's shape and its answers
   were read from the phone's own network code.
