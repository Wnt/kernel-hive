#!/bin/sh
# pack.sh [OUT]: on the host. Both ProjectBuilder projects and the installer in OUT/hiveoffice-src.tar.gz
set -e
OUT=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
T=$(mktemp -d)
mkdir "$T/hiveoffice" "$T/hiveoffice/projects"
python3 tools/project.py hivepaint hivekit "$T/hiveoffice/projects/HivePaint"
python3 tools/project.py hivewrite hivekit "$T/hiveoffice/projects/HiveWrite"
cp tools/install.sh "$T/hiveoffice/"
COPYFILE_DISABLE=1 tar --format ustar -C "$T" -cf - hiveoffice | gzip -n >"$OUT/hiveoffice-src.tar.gz"
rm -r "$T"
