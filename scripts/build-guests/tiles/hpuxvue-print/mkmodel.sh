#!/usr/bin/sh
# Runs IN the hpuxvue guest. Builds the lp model /usr/lib/lp/model/hpm477:
# HP-UX's own remote model (rmodel, BSD rlp) with the data file passed through
# /usr/local/bin/hpm477-pcl first, so plain text gets PCL CR/LF handling, and
# with the banner page off by default (BSDh="-h", what "-o nb" does per job):
# hpm477's LPD otherwise prints every job's burst page as a sheet of its own.
# shellcheck disable=SC2016 # the $ and backquotes are for the guest's sed, literally
sed -e 's#\$BSDh \$1$#$BSDh `/usr/local/bin/hpm477-pcl $1`#' \
  -e 's#^BSDh=""$#BSDh="-h"#' /usr/lib/lp/model/rmodel >/usr/lib/lp/model/hpm477
chmod 755 /usr/lib/lp/model/hpm477
grep -c -e hpm477-pcl -e '^BSDh="-h"' /usr/lib/lp/model/hpm477
