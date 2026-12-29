#!/bin/bash
# xserve2008: puts the finished disk into the station folder, as xserve.sh does for the G4. Mac OS X Server was installed
# by hand and set up with xserve2008-net/ (docs/guests/xserve2008.md). XSERVE_DISK names the disk with its checkpoint.
set -euo pipefail
export XSERVE_STATION="${XSERVE2008_STATION:-/data/vms/streamhost/stations/xserve2008}"
exec bash "$(dirname "$0")/xserve.sh"
