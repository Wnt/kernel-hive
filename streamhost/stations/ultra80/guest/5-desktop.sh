#!/bin/sh
# shellcheck disable=SC2006,SC2196 # Solaris 7: its Bourne shell has no $() and its /usr/bin/grep no -E
# 5-desktop.sh: the front panel and the menus without dead ends (docs/guests/ultra80.md). Safe to run twice. Log in again afterwards.
A=/etc/dt/appconfig/types/C
B=/usr/dt/share/examples/bookmarks
echo http://search.retronet/ >$B/Find_Web_Page
echo http://www.sun.com/service/support/ >$B/Solaris_Support
# the workspace menu: the system's and root's own copy
for d in /usr/dt/config/C/wsmenu /.dt/wsmenu; do
  cd $d || continue
  cat $B/Find_Web_Page >Links/Find_Web_Page
  cat $B/Solaris_Support >Help/Solaris_Support
  rm -f Help/SunSolve_Online Hosts/This_Host Folders/OpenFloppy Folders/OpenCD-ROM Tools/SDTpowermgr
done
# "Netscape Communicator" and "Java demos" asked about the lock file of the Netscape that runs: a new window of that one instead.
# Fish Tank draws in 8 bits only, and this screen has 24.
nawk '/^(ACTION|CONTROL) UltraFish/ {skip = 1} !skip {print} /^}/ {skip = 0}' $A/ultra80.dt |
  sed 's;EXEC_STRING.*/opt/NSCPcom/netscape \(file:[^"]*\)".*;EXEC_STRING /usr/dt/bin/sdtwebclient \1;' >/tmp/dt
nawk '/^(ACTION|CONTROL) UltraFish/ {skip = 1} !skip {print} /^}/ {skip = 0}' $A/ultra80.fp >/tmp/fp
[ -s /tmp/dt ] && cat /tmp/dt >$A/ultra80.dt
[ -s /tmp/fp ] && cat /tmp/fp >$A/ultra80.fp
rm -f /tmp/dt /tmp/fp
# AnswerBook2: no books on the disk; the museum's web has Sun's documentation site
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
# SunSolve is not in the museum's web; there is no disc and no diskette to open
poista() { printf 'CONTROL %s\n{\n\tTYPE\t\t%s\n\tCONTAINER_NAME\t%s\n\tCONTAINER_TYPE\tSUBPANEL\n\tDELETE\t\tTrue\n}\n' "$1" "$2" "$3"; }
{
  poista SunSolve_Online file HelpSubpanel
  poista OpenFloppy icon Home
  poista OpenCD-ROM icon Home
  # "This Host" asked dtspcd, which is off with the rest of inetd: a terminal directly
  poista ThisHost file Applications
  cat <<'X'
CONTROL ThisHostTerminal
{
	TYPE		icon
	CONTAINER_NAME	Applications
	CONTAINER_TYPE	SUBPANEL
	POSITION_HINTS	2
	ICON		Fpterm
	LABEL		This Host
	PUSH_ACTION	Terminal
}
X
} >$A/retronet.fp
# Application Manager: what needs a diskette, a disc, a PC card, powerd, dtspcd, or books that are not here
cd /usr/dt/appconfig/appmanager/C || exit 1
rm -f System_Admin/*Floppy System_Admin/*CD-ROM System_Admin/SDTab2admin System_Admin/SDTpowermgr ./*/*Dtspcd OpenWindows/OWanswerbook OpenWindows/OWprinttool
rm -f Desktop_Apps/OpenInRemotePC Desktop_Apps/OpenInSoftWindows Desktop_Apps/OpenInSunPCI Desktop_Controls/ConfigurePClauncher
sync
cat $B/Solaris_Support $A/ultra80.dt $A/retronet.fp
