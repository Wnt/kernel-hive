#!/bin/sh
# start-view.sh: the Fuel's start view, run as root in the guest on the restored golden, then saved as the new golden
# (docs/guests/fuel.md). Called twice: "start-view.sh 1" sets the scheme and restarts 4Dwm, which asks "Restart 4Dwm?"
# on the screen: click OK. "start-view.sh 2" then opens the windows. The settings go to the golden's overlay, not to the disk.
# Programs start detached (fork and setsid), so they stay when the console logs out.
X=/usr/demos/.x.sh
D() { su demos -c "/bin/sh $X '$1'" </dev/null >>/var/tmp/x.out 2>&1 & }
case $1 in
  1)
    cat >$X <<'EE'
DISPLAY=:0; HOME=/usr/demos; PATH=/usr/sbin:/usr/bsd:/sbin:/usr/bin:/usr/bin/X11; export DISPLAY HOME PATH; cd
case $1 in exec*) set -- $1; shift; exec perl -MPOSIX -e 'fork&&exit; POSIX::setsid(); exec @ARGV' "$@" ;; esac
eval "$1"
EE
    cd /usr/demos || exit 1
    # Diatoms after three minutes, also after a new login.
    perl -pi -e 's/xset s off/xset s 180/; s/^(\(sleep 8)/\/usr\/sbin\/haven -n \/usr\/sbin\/noof >\/dev\/null 2>&1 &\n$1/' .sgisession
    perl -pi -e 's/^(4DWm.Desk 1.backgroundDescription:).*/$1\t-xpm \/usr\/include\/X11\/bitmaps\/sgidesktop\/bg03.xpm -colors #12123a #16163c #1a1a42 #222256/' .Sgiresources
    cat >.grosview <<'EE'
opt interval(10) origin(290,250) winsize(500,200)
cpu strip samples(60)
rmem
gfx
EE
    echo '*scheme:	Gotham' >>.Sgiresources
    chown demos .grosview .Sgiresources .sgisession $X
    D "xrdb -merge .Sgiresources; xset s 180; tellwm restart"
    ;;
  2)
    killall toolchest
    sleep 1
    D "exec toolchest -name ToolChest"
    sleep 3
    D "exec iconcatalog -geometry 340x200+290+70 Demos"
    D "exec gr_osview -D.grosview"
    D "exec haven -n /usr/sbin/noof"
    sleep 16
    cat /var/tmp/x.out
    rm -f /var/tmp/x.out $X
    ;;
  *)
    echo "usage: start-view.sh 1|2" >&2
    exit 2
    ;;
esac
