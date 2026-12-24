#!/bin/sh
# print-bake.sh - runs IN THE GUEST as root: indyr4400 prints to hpm477 (10.99.0.50).
#
# The queue is IRIX's own, as on `irix` (../irix-print-hpm477-bake.sh). What differs is
# the sender: IRIX's BSD sender always asks for a banner sheet, so PostScript and text go
# to the printer's raw port 9100 instead, through /usr/local/bin/hpsend, which is
# ../../common/hpsend.pl and has to be there first. An image still takes IRIX's own way,
# because only `netprint` can convert it.
#
# Idempotent. `lputil addnet` asks port 515 of the printer, so on a clone something must
# answer there.
grep '^10\.99\.0\.50[ 	]' /etc/hosts >/dev/null ||
  echo '10.99.0.50	hpm477	# HP Color LaserJet Pro MFP M477fdw' >>/etc/hosts
I=/usr/spool/lp/interface/hpm477
test -f $I || /usr/lib/lputil addnet hpm477 raw hpm477 bsd </dev/null

if grep hpsend $I >/dev/null; then :; else
  awk '
    /^exec 2>>/ && !done {
      print
      print "# PostScript and text: straight to port 9100, no banner sheet."
      print "raw=1"
      print "nf=0"
      print "for f in ${1+\"$@\"}; do"
      print "  nf=`expr $nf + 1`"
      print "  test $nf -gt 5 || continue"
      print "  case \"`file $f`\" in *ostScript*|*text*|*script*|*program*) ;; *) raw=0 ;; esac"
      print "done"
      print "if [ $raw = 1 -a $nf -gt 5 ]; then"
      print "  n=${4:-1}"
      print "  shift; shift; shift; shift; shift"
      print "  while [ $n -gt 0 ]; do"
      print "    for f do"
      print "      case \"`dd if=$f bs=2 count=1 2>/dev/null`\" in"
      print "        %!) /usr/local/bin/hpsend <$f ;;"
      print "        *) /usr/lib/print/lptops $f | /usr/local/bin/hpsend ;;"
      print "      esac || exit 1"
      print "    done"
      print "    n=`expr $n - 1`"
      print "  done"
      print "  exit 0"
      print "fi"
      done = 1
      next
    }
    { sub(/^SYNC=1$/, "SYNC=0"); print }' $I >/var/tmp/hpm477.if &&
    cat /var/tmp/hpm477.if >$I && rm -f /var/tmp/hpm477.if
fi

/usr/lib/lpadmin -dhpm477
/usr/bin/enable hpm477 >/dev/null 2>&1
/usr/lib/accept hpm477 >/dev/null 2>&1
chmod 755 /usr/local/bin/hpsend
lpstat -t
