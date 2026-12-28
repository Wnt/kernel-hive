#!/bin/sh
# shellcheck disable=SC2006,SC2196 # Solaris 9: its Bourne shell has no $() and its /usr/bin/grep no -E
# 6 of 6: the globe and the web links of the desktop open Firefox, the calendar finds its server, and the items for devices
# this machine does not have are gone (docs/guests/v120.md). Safe to run twice. Log in again afterwards.
# The original looks for "netscape" and "mozilla" and speaks to a running browser in a form that Firefox does not know.
[ -f /usr/dt/bin/sdtwebclient.orig ] || cp -p /usr/dt/bin/sdtwebclient /usr/dt/bin/sdtwebclient.orig
cat >/usr/dt/bin/sdtwebclient <<'X'
#!/bin/sh
# Opens Firefox, or a window in the one that runs. Options of the original (-u, -b browser, -o options) are accepted and dropped.
while getopts ub:o: f; do :; done
shift `expr $OPTIND - 1`
[ -n "$1" ] || set -- http://search.retronet/
exec /usr/local/bin/firefox "$1"
X
chmod 555 /usr/dt/bin/sdtwebclient
for d in /usr/dt/share/examples/bookmarks /usr/dt/config/C/wsmenu/Links; do echo http://search.retronet/ >$d/Find_Web_Page; done
for d in /usr/dt/share/examples/bookmarks /usr/dt/config/C/wsmenu/Help; do echo http://www.sun.com/service/support/ >$d/Solaris_Support; done
# AnswerBook2: no books on the disk; the museum's web has Sun's documentation site
A=/etc/dt/appconfig/types/C
mkdir -p $A /etc/dt/config/C
cat >$A/retronet.dt <<'X'
set DtDbVersion=1.0
ACTION SDTab2
{
	LABEL		AnswerBook2
	ICON		SDtab2
	TYPE		COMMAND
	WINDOW_TYPE	NO_STDIO
	EXEC_STRING	/usr/dt/bin/sdtwebclient http://docs.sun.com/
	DESCRIPTION	Opens docs.sun.com in the web browser.
}
X
# SunSolve is not in the museum's web; no sound device, no floppy drive
poista() { printf 'CONTROL %s\n{\n\tTYPE\t\t%s\n\tCONTAINER_NAME\t%s\n\tCONTAINER_TYPE\tSUBPANEL\n\tDELETE\t\tTrue\n}\n' "$1" "$2" "$3"; }
{
  poista SunSolve_Online file HelpSubpanel
  poista Record icon PersAppsSubpanel
  poista OpenFloppy icon Home
} >$A/retronet.fp
egrep -v '"(Voice Note|Open Floppy|SunSolve Online)"' /usr/dt/config/C/sys.dtwmrc >/etc/dt/config/C/sys.dtwmrc
rm -f /usr/dt/config/C/wsmenu/Applications/Record /usr/dt/config/C/wsmenu/Help/SunSolve_Online /usr/dt/config/C/wsmenu/*/OpenFloppy /usr/dt/appconfig/appmanager/C/System_Admin/OpenFloppy
# RPC asks ipnodes first; without the machine's own name there it asked the name server, which answers every name with the gateway
for n in '10.99.0.204	sunfire' '10.99.0.50	hpm477'; do grep "$n" /etc/inet/ipnodes >/dev/null || echo "$n" >>/etc/inet/ipnodes; done
[ -d /var/spool/calendar ] || mkdir /var/spool/calendar
chown daemon /var/spool/calendar
chgrp daemon /var/spool/calendar
chmod 3777 /var/spool/calendar
cat /usr/dt/share/examples/bookmarks/Solaris_Support $A/retronet.fp /etc/inet/ipnodes
