#!/bin/sh
# openoffice-profile.sh PACK, in the guest as root: gives demos an OpenOffice.org 1.0.3 profile that has been through its first start,
# so that no visitor meets the address book pilot or the registration question. PACK = the few files a first start writes
# (tar.gz, not in this repo): .sversionrc, .user60.rdb and, below .OpenOffice.org1.0.3, instdb.ins and
# user/config/registry/instance/org/openoffice, saved on a clone after the pilot was cancelled and "Never register" chosen.
# Everything else comes from /usr/OpenOffice/user.
[ -d /usr/OpenOffice/user ] || {
  echo "no OpenOffice here"
  exit 1
}
cd /usr/demos || exit 1
[ -d .OpenOffice.org1.0.3 ] && {
  echo "demos has a profile already"
  exit 0
}
mkdir .OpenOffice.org1.0.3 || exit 1
cp -r /usr/OpenOffice/user .OpenOffice.org1.0.3/ && cp /usr/OpenOffice/README* .OpenOffice.org1.0.3/ 2>/dev/null
gzip -dc "$1" | tar xf - || exit 1
chown -R demos:demos .OpenOffice.org1.0.3 .sversionrc .user60.rdb
find .OpenOffice.org1.0.3 -type f | wc -l
cat .sversionrc
