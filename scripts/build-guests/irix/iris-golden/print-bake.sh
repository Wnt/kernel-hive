#!/bin/sh
# print-bake.sh - runs IN THE GUEST as root: indyr4400 prints to hpm477 (10.99.0.50).
#
# The queue is IRIX's own, as on `irix` (../irix-print-hpm477-bake.sh). What differs is
# the sender: IRIX's BSD sender always asks for a banner sheet, so every job goes to the
# printer's raw port 9100 instead, through /usr/local/bin/hpsend, which is
# ../../common/hpsend.pl and has to be there first.
#
# Idempotent. `lputil addnet` asks port 515 of the printer, so on a clone something must
# answer there.
grep '^10\.99\.0\.50[ 	]' /etc/hosts >/dev/null ||
  echo '10.99.0.50	hpm477	# HP Color LaserJet Pro MFP M477fdw' >>/etc/hosts
I=/usr/spool/lp/interface/hpm477
test -f $I || /usr/lib/lputil addnet hpm477 raw hpm477 bsd </dev/null

# A picture becomes PostScript here, as on the O2: IRIX's `netprint` would ask Impressario for that,
# which this disk does not have, and the sheet never came ("Cannot convert file ... of type SGIImage").
cat >/usr/local/bin/ppm2ps <<'EOF'
# ppm2ps FILE : a P6 picture as one PostScript page, as large as A4 takes it.
open(F,$ARGV[0]) || exit 1;
while (@h<4) { $_=<F>; defined($_) || exit 1; s/#.*//; push(@h,split); }
($m,$w,$h)=@h;
exit 1 if $m ne "P6" || $w<1 || $h<1;
$s=523/$w; $s=770/$h if 770/$h<$s; $s=1 if $s>1;
($a,$b)=(int($w*$s),int($h*$s)); $x=int((595-$a)/2); $y=806-$b;
print "%!PS-Adobe-3.0\n%%BoundingBox: $x $y ",$x+$a," ",$y+$b,"\n%%Pages: 1\n%%EndComments\n%%Page: 1 1\n";
print "gsave $x $y translate $a $b scale /r ",$w*3," string def\n";
print "$w $h 8 [$w 0 0 -$h 0 $h] {currentfile r readhexstring pop} false 3 colorimage\n";
while (read(F,$d,$w*3)) { print unpack("H*",$d),"\n"; }
print "grestore showpage\n%%EOF\n";
EOF

if grep ppm2ps $I >/dev/null; then :; else
  cat >/var/tmp/hpm477.new <<'EOF'
# Every file: as PostScript straight to port 9100, no banner sheet.
if [ $# -gt 5 ]; then
  n=${4:-1}
  title=$3
  T=/var/tmp/hp$$
  trap 'rm -f $T.ps $T.ppm' 0
  shift; shift; shift; shift; shift
  for f do
    p=$T.ps
    case "`dd if=$f bs=2 count=1 2>/dev/null`" in
      %!) p=$f ;;
      *) case "`file $f | sed 's/^[^:]*://'`" in # without the name, which may be .../textures/x.rgb
          *text*|*script*|*program*|*mpty*) /usr/lib/print/lptops $f >$p ;;
          *) /usr/sbin/imgcopy -fppm $f $T.ppm >/dev/null 2>&1 </dev/null && test -s $T.ppm &&
               /usr/sbin/perl /usr/local/bin/ppm2ps $T.ppm >$p ||
               echo "This file is neither text, PostScript nor a picture: $title" | /usr/lib/print/lptops >$p ;;
        esac ;;
    esac
    i=0
    while [ $i -lt $n ]; do
      /usr/local/bin/hpsend <$p || exit 1
      i=`expr $i + 1`
    done
    rm -f $T.ps $T.ppm
  done
  exit 0
fi
EOF
  # after "exec 2>>", in place of the block an earlier version of this script put there
  awk '
    /^# PostScript and text: straight to port 9100/ { old = 1 }
    old { if ($0 == "fi") old = 0; next }
    { sub(/^SYNC=1$/, "SYNC=0"); print }
    /^exec 2>>/ && !done { while ((getline l <"/var/tmp/hpm477.new") > 0) print l; done = 1 }' $I >/var/tmp/hpm477.if &&
    cat /var/tmp/hpm477.if >$I && rm -f /var/tmp/hpm477.if /var/tmp/hpm477.new
fi

/usr/lib/lpadmin -dhpm477
/usr/bin/enable hpm477 >/dev/null 2>&1
/usr/lib/accept hpm477 >/dev/null 2>&1
chmod 755 /usr/local/bin/hpsend
lpstat -t
