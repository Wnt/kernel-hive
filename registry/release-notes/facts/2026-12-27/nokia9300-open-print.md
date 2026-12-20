# nokia9300-open-print — facts for release notes

**What arrived:**
1. On the Nokia 9300, File manager opens the documents the device saves:
   - Documents files, Word `.doc` and text files open in Documents.
   - Sheet workbooks and Excel `.xls` files open in Sheet.
   - PowerPoint files open in Presentations.
   - Pictures open in Images, music in Music player, saved web pages in the
     web browser, and calendar invitations in the meeting viewer.
   - A file saved while File manager is open now shows up in its list at once.
     Before, the list only changed when File manager was restarted.
2. The 9300 prints to the lab's emulated HP LaserJet Pro M477 (station
   hpm477), over the network, from Documents, Sheet, Presentations,
   Calendar, Images and the web browser.
   - It uses the phone's own "Network (Raw)" connection and its own HP Mobile
     Printing driver, which sends the page as a 600 dpi picture. The paper
     shows the app's own fonts.

**When:** live on 2026-12-20 at /os/nokia9300 (emulator fork s80-integration
@ d9bd13ac9, golden v5).

**What a visitor can do:**
- Write something in Documents, save it, and open it again from File manager.
- Press Ctrl+P, then Print, then Done. The page appears in the printer's
  output tray on the hpm477 station.
- Print settings come preset: Network (Raw), the HP driver, and the printer's
  address.

**What is not there, and why:**
1. Infrared printing, the phone's factory default, has no printer to reach.
   It now says "Problem detected, printing discontinued" instead of
   pretending the job was sent.
2. Network (LPR) is not set up. The phone sends LPR from a reserved port
   that the exhibit's network cage does not grant.
3. Printing a web page prints its text and images, not its background
   pictures.

**What was hard:**
1. File manager's Open asked the emulator for a service it did not have,
   which produced "System: Operation is not supported". The request's shape
   was read from Nokia's 2005 developer kit, the service was written, and
   the phone's own document types were taught to the file-type lookup. The
   Excel type had to carry the exact name the phone's own Excel reader
   accepts.
2. The HP driver starts every job by sending nothing at all, and the
   emulator treated that empty send as an error. The emulator now accepts
   it, as the phone does. Closing a connection also used to cut it off
   mid-job; it now ends it cleanly, so a page's last lines are not lost.
