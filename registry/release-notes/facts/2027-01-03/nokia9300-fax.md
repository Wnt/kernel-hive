# nokia9300-fax: facts for release notes

**What changed for visitors:** the Nokia 9300 sends faxes. Write in Documents and choose Send, Via fax, or write in Messaging;
the museum's fax numbers are in the phone's Contacts, and the page comes out of the HP printer or on another machine's screen.
Before, the program closed at "Via fax". Insert object in Documents shows its list and icons in place, and saving a new contact
no longer restarts the phone. The paper guide beside the phone has a page about faxing.

**Under the hood:** the phone's own fax program, message server and page renderer run from its ROM. The emulator got a model of
the phone's fax modem, which gives the finished pages to the museum's telephone exchange over a socket.

Links: https://kernelhive.madekivi.fi/os/nokia9300
