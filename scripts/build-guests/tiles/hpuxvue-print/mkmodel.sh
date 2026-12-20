#!/usr/bin/sh
# Runs IN the hpuxvue guest. Builds the lp model /usr/lib/lp/model/hpm477:
# HP-UX's own remote model (rmodel, BSD rlp) with the data file passed through
# /usr/local/bin/hpm477-pcl first, so plain text gets PCL CR/LF handling.
# shellcheck disable=SC2016 # the $ and backquotes are for the guest's sed, literally
sed 's#\$BSDh \$1$#$BSDh `/usr/local/bin/hpm477-pcl $1`#' /usr/lib/lp/model/rmodel >/usr/lib/lp/model/hpm477
chmod 755 /usr/lib/lp/model/hpm477
grep -c hpm477-pcl /usr/lib/lp/model/hpm477
