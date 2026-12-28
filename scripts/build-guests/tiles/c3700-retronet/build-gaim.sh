#!/usr/bin/sh
# Runs as root IN a throwaway copy of the c3700 guest: builds gaim.bin and cmaphold in /var/tmp.
# Before: gcc 4.1.1, libgcc, gettext and make 3.81 of the HP-UX porting centre (11.23) under /usr/local,
# the X11 headers (any X11R6 or later) in /usr/local/xinc, and in /var/tmp the gaim-0.59.9 source with
# streamhost/stations/tru64's patch, and cmaphold.c. docs/lab/retronet/STATION-c3700.md
# GTK+ 1.2.10 with its headers is HP's own, in /opt/gnome.
PATH=/usr/local/bin:/opt/gnome/bin:/usr/ccs/bin:/usr/bin:/usr/sbin:/sbin:/usr/contrib/bin
export PATH
rm -f /usr/local/bin/gtk-config /usr/local/bin/glib-config
ln -s /opt/gnome/lib/libiconv.sl.2 /usr/local/lib/libiconv.sl 2>/dev/null
ln -s libX11.3 /usr/lib/libX11.sl 2>/dev/null # the guest has the libraries but no link names
ln -s libXext.3 /usr/lib/libXext.sl 2>/dev/null
cd /var/tmp && gcc -O -I/usr/local/xinc -o cmaphold cmaphold.c -lX11 || exit 1
cd /var/tmp/gaim-0.59.9 || exit 1
find . -type f -exec touch {} + # no automake here
CC=gcc CFLAGS="-O -I/usr/local/xinc" CONFIG_SHELL=/usr/bin/sh MAKE=gmake
export CC CFLAGS CONFIG_SHELL MAKE
sh ./configure --prefix=/usr/local --x-includes=/usr/local/xinc --x-libraries=/usr/lib \
  --disable-perl --disable-nas --disable-esd --disable-artsc --disable-screensaver \
  --disable-gnome --disable-nls --disable-plugins || exit 1
cd src || exit 1
# HP-UX 11.23 has no hstrerror()
echo 'const char *hstrerror(int e){return e==1?"Unknown host":"Name server error";}' >hstrerror.c
gcc -O -c hstrerror.c
sed 's/^LIBS = /LIBS = hstrerror.o /' Makefile >M && mv M Makefile
cd .. && gmake || exit 1
cp src/gaim /var/tmp/gaim.bin && strip /var/tmp/gaim.bin /var/tmp/cmaphold
cksum /var/tmp/gaim.bin /var/tmp/cmaphold
