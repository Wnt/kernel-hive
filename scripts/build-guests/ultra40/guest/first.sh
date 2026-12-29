#!/bin/ksh
# first.sh: run once in the freshly installed guest as root, after the galleryhid driver (streamhost/guest-agents/solaris-galleryhid)
# is built and installed. Sound, the screen's device, the login screen. Then desk.sh and scripts/retronet/guest/ultra40-retronet.sh
P=$(dirname "$0")
# QEMU's AC97 is an Intel 82801AA; Solaris' driver knows the later ones by name and works with this one
grep pci8086,2415 /etc/driver_aliases || update_drv -a -i '"pci8086,2415"' audio810
# Xorg opens /dev/fb, and the installation leaves only /dev/fb0
[ -h /dev/fb ] || ln -s fb0 /dev/fb
cp "$P/xorg.conf" /etc/X11/xorg.conf
# without this the login screen steps aside whenever the serial console has a shell
mkdir -p /etc/dt/config
sed 's/local_uid@console/local_uid@none/' /usr/dt/config/Xservers >/etc/dt/config/Xservers
# a UTF-8 locale brings an "IME Status" window onto the desktop
grep -v '^LANG' /etc/default/init >/tmp/i && cat /tmp/i >/etc/default/init
# it complains every minute that the machine has no mail domain
svcadm disable sendmail
