#!/usr/bin/sh
# Runs IN the hpuxvue guest. Rebuilds the SD installed-products index
# /var/adm/sw/products/INDEX from the per-product and per-fileset INDEX files
# SD itself wrote during the install. The install's final swmodify was
# interrupted (docs/guests/hpuxvue.md, Install log) and left INDEX empty, so
# swlist said "The depot hpuxvue:/ exists but is currently empty" and SAM's
# Printers and Plotters refused to start. Each product contributes its
# pfiles/INDEX (product, subproducts, vendor) followed by one INDEX per
# installed fileset. Lines holding control characters are dropped: the
# interrupted patch run left binary junk at the end of PHKL_15240's fileset
# INDEX. The empty original is kept as INDEX.empty.
cd /var/adm/sw/products || exit 1
[ -f INDEX.empty ] || cp -p INDEX INDEX.empty
for d in *; do
    [ -f $d/pfiles/INDEX ] || continue
    awk '/[\001-\010\016-\037]/ {next} {print}' $d/pfiles/INDEX
    for f in $d/*/INDEX; do
        [ "$f" = "$d/pfiles/INDEX" ] && continue
        awk '/[\001-\010\016-\037]/ {next} {print}' $f
    done
done > /tmp/INDEX.new
cp /tmp/INDEX.new INDEX
chmod 644 INDEX
swlist -l fileset PrinterMgmt.LP-SPOOL 2>&1 | grep -c "LP-SPOOL"
