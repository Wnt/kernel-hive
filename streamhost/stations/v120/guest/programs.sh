#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2162 # the Bourne shell of Solaris 9 has no $() and no read -r; the names have no odd characters
# 2 of 4: Pidgin from the CD of pack-pidgin.py (pg.tar). Nothing in /usr/local is overwritten.
mkdir -p /mnt/cd; mount -F hsfs -o ro /dev/dsk/c0t2d0s0 /mnt/cd 2>/dev/null || mount -F hsfs -o ro /dev/dsk/c0t2d0s2 /mnt/cd 2>/dev/null
F=`ls /cdrom/*/*.[Tt][Aa][Rr]* /cdrom/*/*/*.TAR* /mnt/cd/*.[Tt][Aa][Rr]* 2>/dev/null | head -1`; echo "file $F"
mkdir -p /var/tmp/pg; cd /var/tmp/pg && tar xf "$F"; ls -a
mkdir -p /opt/pidgin; cp -r opt/pidgin/lib opt/pidgin/fonts.conf /opt/pidgin/
cd /var/tmp/pg/usr/local || exit 1; find . -type d | while read d; do [ -d "/usr/local/$d" ] || mkdir -p "/usr/local/$d"; done
find . -type f | while read f; do if [ -f "/usr/local/$f" ]; then echo "kept: $f"; else cp -p "$f" "/usr/local/$f"; fi; done | tee /var/tmp/kept | head -20; wc -l /var/tmp/kept
cd /usr/local/lib/purple-2 || exit 1; for l in liboscar.so.0 liboscar.so; do [ -f $l ] || ln -s liboscar.so.0.0.0 $l; done
cp -r /var/tmp/pg/.purple /; chmod 700 /.purple; chmod 600 /.purple/*; chown -R root:root /opt/pidgin /.purple 2>/dev/null
cd /; rm -rf /var/tmp/pg /var/tmp/kept
LD_LIBRARY_PATH=/opt/pidgin/lib ldd /usr/local/bin/pidgin | grep -v '/opt/pidgin'
