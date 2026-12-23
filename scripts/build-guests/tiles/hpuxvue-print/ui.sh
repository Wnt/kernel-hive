#!/usr/bin/sh
# Runs IN the hpuxvue guest, after apply.py has copied hpm477-info,
# sd-index.sh, fp.printer, hpm477.vf and Mosaic.print over. The printing
# UX for the hpm477 queue: one printer "HP M477" on the front panel, a
# Printer Information dialog that describes it, SAM's Printer Manager, and
# Mosaic defaults that print. Idempotent; HP's originals are kept as *.prekh.
set -e

# 0. No banner page. rlp sends the BSD "L" (banner) line unless the model
#    passes -h, and hpm477's LPD prints that burst page ("User:root
#    Host:hpuxvue Job:hpm477-N") as a sheet of its own after every job.
#    mkmodel.sh now builds the model banner-off; a queue made from the older
#    model carries its own copy in the interface file, so both are patched.
for f in /usr/lib/lp/model/hpm477 /var/spool/lp/interface/hpm477; do
  if grep -q '^BSDh=""$' $f; then
    sed 's/^BSDh=""$/BSDh="-h"/' $f >/tmp/kh-model
    cp /tmp/kh-model $f
  fi
done
grep -c '^BSDh="-h"' /var/spool/lp/interface/hpm477

# 1. Own names resolve locally. The retronet resolver answers EVERY name with
#    the gateway 10.99.0.2 -- "localhost" and "hpuxvue" included -- so SD,
#    SAM and VUE dialogs reached for the gateway when they meant this host.
#    10.20's resolver honours nsswitch.conf: files first, then DNS. The
#    criterion is not optional here: on 10.20 a plain "files dns" stops at
#    the files NOTFOUND, and every web name became an unknown host.
if [ ! -f /etc/nsswitch.conf ] || grep -q "kernel-hive" /etc/nsswitch.conf; then
  echo "# kernel-hive (hpuxvue-print): own names from /etc/hosts, the rest from DNS" >/etc/nsswitch.conf
  echo "hosts: files [NOTFOUND=continue] dns" >>/etc/nsswitch.conf
fi
if awk '$1 == "127.0.0.1" && $2 == "hpuxvue" {f = 1} END {exit !f}' /etc/hosts; then
  [ -f /etc/hosts.prekh ] || cp -p /etc/hosts /etc/hosts.prekh
  awk '$1 == "127.0.0.1" && $2 == "hpuxvue" && NF == 2 {print "10.99.0.20      hpuxvue"; next} {print}' \
    /etc/hosts.prekh >/etc/hosts
fi

# 2. SD's installed-products index (SAM's Printer Manager checks it).
/tmp/sd-index.sh

# 3. VUE: the Printers subpanel holds one printer, HP M477; the front panel
#    Printer button opens the same HPM477Info dialog.
cd /etc/vue/config/panels
[ -f fp.printer.prekh ] || cp -p fp.printer fp.printer.prekh
chmod 644 fp.printer
cp /tmp/fp.printer fp.printer
chmod 444 fp.printer
cp /tmp/hpm477.vf /etc/vue/config/types/hpm477.vf
chmod 444 /etc/vue/config/types/hpm477.vf
cd /etc/vue/config
[ -f sys.vuewmrc.prekh ] || cp -p sys.vuewmrc sys.vuewmrc.prekh
awk '/^CONTROL Printer$/ {p = 1}
     p && /PUSH_ACTION/ {sub(/f\.action PrintPush/, "f.action HPM477Info")}
     p && /^}/ {p = 0}
     {print}' sys.vuewmrc.prekh >/tmp/sys.vuewmrc
chmod 644 sys.vuewmrc
cp /tmp/sys.vuewmrc sys.vuewmrc
chmod 444 sys.vuewmrc
grep -c "f.action HPM477Info" sys.vuewmrc

# 4. Mosaic prints with lp to hpm477, PostScript on A4.
cd /usr/lib/X11/app-defaults
[ -f Mosaic.prekh ] || cp -p Mosaic Mosaic.prekh
if ! grep -q "kernel-hive (hpuxvue-print)" Mosaic; then
  chmod 644 Mosaic
  cat Mosaic.prekh /tmp/Mosaic.print >Mosaic
  chmod 444 Mosaic
fi

# 5. Mail opens on its messages, not on "create $HOME/.elm (y/n)?".
for d in /.elm /Mail; do
  [ -d $d ] || { mkdir $d && chmod 700 $d; }
done
echo KH_UI_OK
