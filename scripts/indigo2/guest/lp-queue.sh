#!/bin/sh
# lp-queue.sh, in the guest (IRIX 4.0.5H) as root: lp gets the museum's printer as its default, and Mosaic
# opens at SGI's own page for this machine. IRIX 4 has lpr with its queue already; jot, Showcase, the image
# tools and the Print Manager look at lp's.
D=http://www.sgi.com/Products/hardware/Indigo2/products/
# lp's interface script. IRIX 4's sh knows `...` but not $(...).
cat >/usr/tmp/hpm477 <<'EOF'
#!/bin/sh
# hpm477 - lp's interface to the museum's printer, a neighbour on the network.
# NAME=HP Color LaserJet, DEVICE=REMOTE
# lpr has the printer as its own; jot, Showcase and the image tools use lp. PostScript goes as it is,
# a picture through tops, text through lptops.
TYPE=ColorPostScript
NAME="HP Color LaserJet in the museum's office"
copies=$4
shift; shift; shift; shift; shift
T=/usr/tmp/lpq.$$
trap 'rm -f $T' 0
for f in $*; do
  case "`dd if=$f bs=2 count=1 2>/dev/null`" in
  %!) cat $f >$T ;;
  *)
    case "`file $f`" in
    *imglib* | *image*) /usr/sbin/tops $f -rgb >$T 2>/dev/null ;;
    *) /usr/lib/print/lptops $f >$T 2>/dev/null ;;
    esac
    ;;
  esac
  n=${copies:-1}
  while [ $n -gt 0 ]; do
    /usr/bsd/lpr -Phpm477 $T
    n=`expr $n - 1`
  done
done
exit 0
EOF
/usr/lib/lpshut
sleep 1
/usr/lib/lpadmin -phpm477 -i/usr/tmp/hpm477 -v/dev/null
/usr/lib/lpadmin -dhpm477
/usr/lib/accept hpm477
rm -f /usr/spool/lp/SCHEDLOCK
/usr/lib/lpsched
sleep 1
/usr/bin/enable hpm477
rm -f /usr/tmp/hpm477
F=/usr/lib/X11/app-defaults/Mosaic
sed "s|^\(Mosaic.homeDocument:[^h]*\).*|\1$D|" $F >/usr/tmp/m.$$
test -s /usr/tmp/m.$$ && cat /usr/tmp/m.$$ >$F
rm -f /usr/tmp/m.$$
grep homeDocument $F
lpstat -t
