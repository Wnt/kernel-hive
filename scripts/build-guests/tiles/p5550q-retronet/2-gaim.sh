#!/bin/sh
# p5550q, in the guest as root: Gaim 0.59.9 with AIX's own gcc 4.8.4 (from the kit). The CD has gaim.tar, the source
# with tru64/gaim-0.59.9-icq-ssi.patch and then p5550q/gaim-0.59.9-aix.patch, and glib-devel 1.2.10-2 and
# gtkplus-devel 1.2.10-3 of IBM's Linux Toolbox as glibdev.rpm and gtkdev.rpm. About three minutes.
PATH=/opt/freeware/bin:/usr/bin:/usr/sbin:/usr/bin/X11
export PATH
mkdir -p /mnt/cd /opt/b
mount -v cdrfs -o ro /dev/cd0 /mnt/cd
cd /opt/b || exit 1
rpm -i --nodeps /mnt/cd/glibdev.rpm /mnt/cd/gtkdev.rpm
tar xf /mnt/cd/gaim.tar
umount /mnt/cd
rmdir /mnt/cd
cd gaim-0.59.9 || exit 1
cat >../go.sh <<'X'
L="-Wl,-brtl,-bbigtoc,-blibpath:/opt/freeware/lib:/usr/lib:/lib -L/opt/freeware/lib"
CONFIG_SHELL=/bin/ksh CC=gcc CFLAGS="-O1 -std=gnu89 -w -maix32" LDFLAGS="$L" /bin/ksh ./configure --prefix=/opt/freeware --disable-prpls --disable-plugins --disable-perl --disable-gnome --disable-pixbuf --disable-esd --disable-artsc --disable-nls --disable-screensaver
gmake LDFLAGS="$L -liconv"; echo MAKE=$?
X
sh ../go.sh
cp src/gaim /opt/freeware/bin/gaim && strip /opt/freeware/bin/gaim && chmod 755 /opt/freeware/bin/gaim
cat >/usr/bin/gaim <<'X'
#!/bin/sh
unset LANG LC_ALL
exec /opt/freeware/bin/gaim "$@"
X
chmod 755 /usr/bin/gaim
cd / && rpm -e glib-devel gtk+-devel && rm -rf /opt/b
