#!/bin/sh
# cmaphold.sh: compiles cmaphold.c here (clang, any host) and prints a script for the guest, which links it with 2.6's own ld
# into /opt/icq/bin/cmaphold. Use: labctl exec voyager "$(./cmaphold.sh)"
set -e
cd "$(dirname "$0")"
O=$(mktemp)
trap 'rm -f "$O"' EXIT
clang -target sparc-sun-solaris2.6 -mcpu=v8 -O1 -ffreestanding -fno-pic -fno-asynchronous-unwind-tables -Wall -c cmaphold.c -o "$O"
echo "cd /tmp; cat >cmaphold.uu <<'U'"
python3 - "$O" <<'P'
import binascii, sys
data = open(sys.argv[1], "rb").read()
print("begin 644 cmaphold.o")
for i in range(0, len(data), 45):
    print(binascii.b2a_uu(data[i : i + 45], backtick=True).decode(), end="")
print("`\nend")
P
cat <<'G'
U
uudecode cmaphold.uu && /usr/ccs/bin/ld -o /opt/icq/bin/cmaphold.new cmaphold.o -R /usr/openwin/lib -L /usr/openwin/lib -lX11 -lc &&
  mv /opt/icq/bin/cmaphold.new /opt/icq/bin/cmaphold && chmod 755 /opt/icq/bin/cmaphold
R=$?; rm -f cmaphold.uu cmaphold.o; ls -l /opt/icq/bin/cmaphold; (exit $R)
G
