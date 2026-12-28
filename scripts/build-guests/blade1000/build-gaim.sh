#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# Runs on Solaris 7 SPARC with gcc 3.4.6: glib and GTK+ 1.2.10 static, Gaim on them. Sources unpacked in /var/tmp/b
W=/var/tmp/b; exec >$W/log 2>&1; set -x
PATH=/usr/local/bin:/opt/sfw/bin:/usr/ccs/bin:/usr/bin:/usr/sbin:/usr/openwin/bin; export PATH; unset LD_LIBRARY_PATH
CONFIG_SHELL=/bin/ksh; CC=gcc; CFLAGS=-O2; MAKE=/usr/ccs/bin/make; export CONFIG_SHELL CC CFLAGS MAKE
cd $W || exit 1
P=$W/inst; mkdir $P
cd $W/glib-1.2.10 && /bin/ksh ./configure --prefix=$P --disable-shared --enable-static && make && make install || { echo VIKA glib; exit 1; }
cd $W/gtk+-1.2.10 && /bin/ksh ./configure --prefix=$P --with-glib-prefix=$P --disable-shared --enable-static --disable-nls --disable-xim --disable-debug && make && make install || { echo VIKA gtk; exit 1; }
cd $W/gaim-0.59.9 && PATH=$P/bin:$PATH /bin/ksh ./configure --prefix=/opt/icq --with-gtk-prefix=$P --with-glib-prefix=$P --disable-prpls --disable-plugins --disable-perl --disable-gnome \
 --disable-pixbuf --disable-esd --disable-artsc --disable-nls --disable-screensaver --enable-debug=no || { echo VIKA gaim-configure; exit 1; }
make || { echo VIKA gaim; exit 1; }
ls -l src/gaim; strip src/gaim; ls -l src/gaim; ldd src/gaim; pvs -r src/gaim; echo VALMIS
