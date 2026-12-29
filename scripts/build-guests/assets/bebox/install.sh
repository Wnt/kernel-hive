# shellcheck shell=bash disable=SC2006,SC2046,SC2086,SC2162,SC2015,SC3037
# Run in the guest (BeOS 1.1d7), in /boot/tmp, with the other files of this directory beside it.
export PATH=/boot/bin:/boot/develop/tools
sum() { cksum $1 | (
  read a b
  echo $a
); }

# Orb sends "GET /path" and no Host, which only a server with one site can answer. This makes it
# ask as one asks a proxy, "GET http://host/path". The text and its format string go over two error
# messages, the code over the branches that printed them. Orb of the CD: 60409 bytes.
if [ $(sum /boot/apps/Orb) = 2021640928 ]; then
  echo -ne '\220\201\004\314' | dd of=/boot/apps/Orb bs=1 seek=45448 conv=notrunc 2>/dev/null
  echo -ne '\001\144' | dd of=/boot/apps/Orb bs=1 seek=45522 conv=notrunc 2>/dev/null
  echo -ne '\101\202\377\324\110\000\000\010\200\101\000\024' | dd of=/boot/apps/Orb bs=1 seek=45532 conv=notrunc 2>/dev/null
  echo -ne '\020\110\000\000\130' | dd of=/boot/apps/Orb bs=1 seek=45643 conv=notrunc 2>/dev/null
  echo -ne '\073\342\027\210\070\202\016\153\070\242\024\117\177\106\323\170\177\247' | dd of=/boot/apps/Orb bs=1 seek=45656 conv=notrunc 2>/dev/null
  echo -ne '\110\000\000\050\200\201\004\314\070\142\024\117\110\000\020\105\113\377\376\244' | dd of=/boot/apps/Orb bs=1 seek=45872 conv=notrunc 2>/dev/null
  echo -ne '\000\107\105\124\040\150\164\164\160\072\057\057\045\163\045\163\040\045\163\015\012\015\012\000' | dd of=/boot/apps/Orb bs=1 seek=55408 conv=notrunc 2>/dev/null
  echo -ne '\000' | dd of=/boot/apps/Orb bs=1 seek=56363 conv=notrunc 2>/dev/null
fi
[ $(sum /boot/apps/Orb) = 1605703523 ] && echo Orb ok || echo Orb BAD

for p in Writer dress settype; do
  mwcc -o $p.o -c $p.cpp
  mwld -o $p $p.o
  chmod 755 $p # the exit status of mwld means nothing
done
cp Writer /boot/apps/Writer
./dress /boot/apps/Edit /boot/apps/Writer >/dev/null
setfile /boot/apps/Writer

B="/boot/documentation/The Be Book/HTML"
S="/boot/documentation/Shell Tools/HTML"
for d in "$B" "$B"/*Kit "$B/Intro" "$S" "$S/man1"; do
  ./settype "$d"/*.html | tail -1
done
