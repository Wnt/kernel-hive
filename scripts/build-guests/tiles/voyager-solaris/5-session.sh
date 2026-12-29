#!/bin/ksh
# 5-session.sh: what CDE opens at login, and HotJava's settings
mkdir -p /etc/dt/config/C /.dt/sessions
echo '# nothing here: /.dt/sessions/sessionetc opens the programs' >/etc/dt/config/C/sys.session
cat >/etc/dt/config/C/sys.resources <<'X'
Dtwm*ws0*backdrop*image: NoBackdrop
Dtwm*ws1*backdrop*image: NoBackdrop
Dtwm*ws2*backdrop*image: NoBackdrop
Dtwm*ws3*backdrop*image: NoBackdrop
X
sed 's/^dtsession.saverTimeout:.*/dtsession*saverTimeout: 0/;s/^dtsession.lockTimeout:.*/dtsession*lockTimeout: 0/' /usr/dt/config/C/sys.resources >>/etc/dt/config/C/sys.resources
rm -rf /.dt/sessions/* /.dt/startlog
cat >/.dt/sessions/sessionetc <<'X'
#!/bin/ksh
PATH=/usr/dt/bin:/usr/openwin/bin:/usr/bin:/usr/sbin; export PATH
# kh-ptr needs a pointer without acceleration; the screen never goes black
xset m 1 1; xset s off; xset s noblank; xset b 0
xsetroot -solid '#5c8ac6'
# keeps the greys of Gaim's windows in the colour map; before every other program
/opt/icq/bin/cmaphold >/dev/null 2>&1 &
dtfile -geometry 420x300+0+0 &
dtterm -geometry 60x18+8+210 -title Terminal &
sleep 8
hotjava doc:/lib/hotjava/welcome.html &
# HotJava takes its colours first: both programs want most of the 256
sleep 40
/opt/icq/bin/gaim-loop &
X
chmod 755 /.dt/sessions/sessionetc
# Home goes to the museum's search page; the session itself opens the welcome page
mkdir -p /.hotjava
P=/.hotjava/properties
touch $P
# shellcheck disable=SC2196  # Solaris 2.6 /usr/bin/grep has no -E
egrep -v '^(www.home|awt.print.paperSize|hotjava.gohome)=' $P >/tmp/p
echo 'www.home=http://search.retronet/
awt.print.paperSize=a4
hotjava.gohome=true' >>/tmp/p
cat /tmp/p >$P
rm -f /tmp/p
rm -f /.hotjava/cookies /.hotjava/urlpool
# the workspace menu without Suspend System and Power Manager: they would stop the machine for good
sed '/[Ss]uspend/d;/SDTpowermgr/d' /usr/dt/config/C/sys.dtwmrc >/etc/dt/config/C/sys.dtwmrc
[ -f /usr/openwin/bin/sys-suspend ] && chmod 0 /usr/openwin/bin/sys-suspend
