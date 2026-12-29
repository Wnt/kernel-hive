#!/bin/sh
# start-view.sh MACHINE 1|2: the start view of an SGI station other than the Fuel (scripts/fuel/guest/start-view.sh), run as
# root in the guest on the restored golden, then saved as the new golden. "1" sets the colours and restarts 4Dwm, which asks
# "Restart 4Dwm?" on the screen: click OK. "2" opens the windows. The O2 and the Indy have only "2", the Indigo2 only "1".
# The settings go to the golden's overlay, not to the disk. Programs start detached, so they stay when the console logs out.
X=/usr/demos/.x.sh
D() { su demos -c "/bin/sh $X '$1'" </dev/null >>/var/tmp/x.out 2>&1 & }
helper() {
  cat >$X <<'EE'
DISPLAY=:0; HOME=/usr/demos; PATH=/usr/demos:/usr/sbin:/usr/bsd:/sbin:/usr/bin:/usr/bin/X11; export DISPLAY HOME PATH; cd
case $1 in exec*) set -- $1; shift; exec perl -MPOSIX -e 'fork&&exit; POSIX::setsid(); exec @ARGV' "$@" ;; esac
eval "$1"
EE
  chown demos $X
}
# saver SECONDS COMMAND: also after a new login
saver() {
  S=$1 C=$2 perl -pi -e 's/xset s off/xset s $ENV{S}/; s/^(\(sleep 8)/$ENV{C} >\/dev\/null 2>&1 &\n$1/' .sgisession
  chown demos .sgisession
}
# colours SCHEME BITMAP COLOUR...: the scheme and the background of the first desk
colours() {
  scheme=$1 bitmap=$2
  shift 2
  B="-xpm /usr/include/X11/bitmaps/sgidesktop/$bitmap -colors $*" perl -pi -e 's/^(4DWm.Desk 1.backgroundDescription:).*/$1\t$ENV{B}/' .Sgiresources
  echo "*scheme:	$scheme" >>.Sgiresources
  chown demos .Sgiresources
}
toolchest() {
  killall toolchest
  sleep 1
  D "exec toolchest -name ToolChest"
  sleep 3
}
finish() {
  sleep 15
  cat /var/tmp/x.out
  rm -f /var/tmp/x.out $X
}
cd /usr/demos || exit 1
case $1-$2 in
  octane-1)
    helper
    saver 300 "/usr/sbin/haven -n /usr/sbin/ep"
    colours Mendocino greenmarblesmall.xpm '#2c4a44 #33544d #3b5f57 #446b62'
    D "xrdb -merge .Sgiresources; xset s 300; tellwm restart"
    ;;
  octane-2)
    toolchest
    D "exec iconcatalog -geometry 440x60+290+60 DesktopTools"
    D "exec gmemusage"
    D "exec haven -n /usr/sbin/ep"
    finish
    ;;
  onyx2-1)
    helper
    # xlock without -nolock would ask a visitor for a password.
    saver 180 "/usr/bin/X11/xlock -nolock -mode flame -besaver"
    colours Arizona granite2small.xpm '#4a3a34 #56443c #624e45 #6e594e'
    D "xrdb -merge .Sgiresources; xset s 180; tellwm restart"
    ;;
  onyx2-2)
    toolchest
    cat >.hinv.sh <<'EE'
#!/bin/sh
/sbin/hinv
exec /bin/csh
EE
    chmod 755 .hinv.sh
    chown demos .hinv.sh
    D "exec iconcatalog -geometry 400x60+230+560 Applications"
    D "exec xwsh -name winterm -title winterm -geometry 84x26+230+90 -e /usr/demos/.hinv.sh"
    D "exec xlock -nolock -mode flame -besaver"
    finish
    ;;
  o2-2)
    helper
    saver 240 "/usr/sbin/haven -n /usr/sbin/glfalls -m rotate -c"
    D "xset s 240"
    # imgview first: it opens over the Icon Catalog otherwise.
    D "exec imgview /usr/share/Performer/data/iris.rgb"
    sleep 5
    D "exec iconcatalog -geometry 420x240+300+60 MediaTools"
    D "exec xclock -update 1 -geometry 170x170+650+590"
    D "exec haven -n /usr/sbin/glfalls -m rotate -c"
    finish
    ;;
  indy-2)
    helper
    cat >.t.sh <<'EE'
TERM=iris-ansi; export TERM
/usr/sbin/top
exec /bin/csh
EE
    chown demos .t.sh
    D "xset s 60"
    D "exec iconcatalog -geometry 308x435+508+112 Demos"
    D "exec winterm -name winterm -title winterm -geometry 80x15+14+787 -e /bin/sh /usr/demos/.t.sh"
    D "exec haven -n /usr/sbin/bongo"
    finish
    ;;
  indigo2-1)
    # IRIX 4: no perl, no /var/tmp, and no "xset s activate" (try the saver with a short "xset s 5").
    ed - .xsession <<'EE'
/^exec .*reaper/i
/usr/bin/X11/xset s 240
(cd /usr/demos/bin; /usr/sbin/haven /usr/demos/bin/atlantis -b) >/dev/null 2>&1 &
/usr/demos/bin/xdpsclock -geometry 220x220+920+760 &

.
w
q
EE
    chown demos .xsession
    cat >/usr/tmp/i.sh <<'EE'
DISPLAY=:0; export DISPLAY; cd /usr/demos/bin
/usr/bin/X11/xset s 240
/usr/demos/bin/xdpsclock -geometry 220x220+920+760 >/dev/null 2>&1 &
/usr/sbin/haven /usr/demos/bin/atlantis -b >/dev/null 2>&1 &
sleep 8
EE
    su demos -c "sh /usr/tmp/i.sh" </dev/null >/dev/null 2>&1
    rm -f /usr/tmp/i.sh
    ;;
  *)
    echo "usage: start-view.sh octane|onyx2 1|2, o2|indy 2, indigo2 1" >&2
    exit 2
    ;;
esac
