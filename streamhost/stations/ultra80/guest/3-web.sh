#!/bin/sh
# shellcheck disable=SC2196 # Solaris 7: the Bourne shell of 1998, no $(...), no pgrep -a, no grep -E
# 3-web.sh: Netscape: Home button = search.retronet, prints with lp; the page of the station gets links to the museum's web; X only for this machine
pkill -9 netscape
sleep 2
rm -f /.netscape/lock
P=/.netscape/preferences.js
egrep -v 'browser.startup.(homepage|page)|print_command|autoupdate|homepage_override' $P >/tmp/p
cat >>/tmp/p <<'X'
user_pref("autoupdate.enabled", false);
user_pref("browser.startup.homepage", "http://search.retronet/");
user_pref("browser.startup.homepage_override", false);
user_pref("browser.startup.page", 1);
user_pref("print.print_command", "/usr/bin/lp -s");
X
cat /tmp/p >$P
rm /tmp/p
B=/.netscape/bookmarks.html
grep search.retronet $B >/dev/null || {
  nawk '{print} /Personal Toolbar Folder/{getline; print; 
 print "        <DT><A HREF=\"http://search.retronet/\">AltaVista</A>"; print "        <DT><A HREF=\"http://www.sun.com/\">Sun</A>"; print "        <DT><A HREF=\"http://java.sun.com/\">Java</A>"; print "        <DT><A HREF=\"http://www.yahoo.com/\">Yahoo!</A>"}' $B |
    egrep -v 'pt(webmail|contact|people|yellow|download|findsites)' >/tmp/b
  cat /tmp/b >$B
  rm /tmp/b
}
head -14 $B
I=/export/home/web/index.html
nawk '/^<P>This page is stored/{print "<P>This page is stored on the machine itself. The machine is on the museum\47s own network, an internet of the 1990s with no way out:"
 print "<A HREF=\"http://search.retronet/\">search it</A>, or go to <A HREF=\"http://www.sun.com/\">Sun</A>, <A HREF=\"http://java.sun.com/\">Java</A>, <A HREF=\"http://www.sgi.com/\">Silicon Graphics</A> or <A HREF=\"http://www.yahoo.com/\">Yahoo!</A>."
 print "<B>File, Print</B> prints on the museum\47s HP printer. Gaim, at the right, is a messenger: double-click <B>HiveBot</B> and say hello.</P>"; next}
 /^<A HREF="http:..search.retronet/ || /^<B>File, Print/ {next} {print}' $I >/tmp/i
cat /tmp/i >$I
rm /tmp/i
grep -n museum $I
S=/.dt/sessions/sessionetc
sed "s/xhost +[a-z0-9]* >/xhost +local: >/" $S >/tmp/s
cat /tmp/s >$S
rm /tmp/s
cat $S
