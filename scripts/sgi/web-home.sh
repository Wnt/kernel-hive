#!/bin/sh
# web-home.sh, in the guest (octane, o2, fuel, onyx2) as root: Mozilla's home page and its icons. Safe to run again.
# Mozilla takes the default of this one setting for the address of a file with the setting in it: a plain address
# gave an empty page, also behind the Home button.
F=/var/netscape/mozilla/defaults/pref/aa-museum.js
perl -pi -e 's#(browser.startup.homepage", ")http#${1}data:text/plain,browser.startup.homepage=http#' $F
grep 'startup.homepage"' $F
# The Icon Catalog started a second Mozilla beside a running one, which asks for a profile. Its icons are now the
# desktop's Web_Browser, which opens a window in the running one.
test -f /usr/demos/Desktop/Web_Browser || exit 1
cd /usr/lib/desktop/iconcatalog/pages/C || exit 1
for d in Applications WebTools; do
  rm -f $d/Mozilla $d/mozilla
  test -d $d && ln -s /usr/demos/Desktop/Web_Browser $d/Web_Browser 2>/dev/null
  ls -l $d/Web_Browser
done
