#!/bin/sh
# shellcheck disable=SC2006 # the Bourne shell of Solaris 9 has no $()
# 3 of 4: Firefox home page, and both programs in the CDE session.
P=`ls -d /.mozilla/firefox/*.default`
sed 's|http://sunfire/|http://search.retronet/|' "$P/user.js" > /tmp/u && cat /tmp/u > "$P/user.js"
grep -c keyword.enabled "$P/user.js" || cat >> "$P/user.js" <<'X'
user_pref("network.dns.disableIPv6", true);
user_pref("network.prefetch-next", false);
user_pref("network.http.keep-alive.timeout", 20);
user_pref("print.postscript.paper_size", "A4");
user_pref("security.warn_entering_secure", false);
X
cat "$P/user.js"; grep -i -c sunfire "$P/bookmarks.html"
sed -e 's|firefox http://sunfire/ &|firefox http://search.retronet/ \&|' /.dt/sessions/sessionetc > /tmp/s && cat /tmp/s > /.dt/sessions/sessionetc
grep icq /.dt/sessions/sessionetc || echo '/usr/local/bin/icq &' >> /.dt/sessions/sessionetc; cat /.dt/sessions/sessionetc
