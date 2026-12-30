# addlib.pl <program> <library>: print the Mach-O program with one more LC_LOAD_DYLIB,
# in the room that the linker left between the load commands and the code.
open(F, $ARGV[0]) || die "$ARGV[0]: $!\n";
binmode(F); binmode(STDOUT);
read(F, $prog, -s $ARGV[0]);
($magic, $cpu, $sub, $type, $n, $size, $flags) = unpack("V7", $prog);
die "not a little-endian Mach-O program\n" unless $magic == 0xfeedface;
$name = $ARGV[1] . "\0" x (4 - length($ARGV[1]) % 4);
$cmd = pack("V6", 0xc, 24 + length($name), 24, 0, 0, 0) . $name;
$at = 28 + $size;
die "no room\n" if substr($prog, $at, length($cmd)) =~ /[^\0]/;
substr($prog, $at, length($cmd)) = $cmd;
substr($prog, 0, 28) = pack("V7", $magic, $cpu, $sub, $type, $n + 1, $size + length($cmd), $flags);
print $prog;
