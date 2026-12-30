#!/usr/bin/perl
# ps2fix.pl [root]: repair DR2's PS/2 drivers in place, or say that it was done.
#
# Two faults in Apple's drivers put the mouse driver out of step with the 3-byte
# packets, and a held button then looks released (docs/guests/rhapsody.md):
#
#   PS2Mouse     A packet starts again when more than 250 ms went by since the
#                last byte. The clock can step back by one 10 ms tick, and the
#                unsigned compare takes that for a very long time.  ja -> jg
#   PS2Keyboard  "Is there a byte from the keyboard?" looks at bit 0 of port
#                0x64 only, which a mouse byte sets too. The keyboard thread then
#                waits for a byte and takes the next one of the mouse. Now bit 5
#                (the byte is the mouse's) must be clear, in the check and in the
#                interrupt handler.
#
# Needs a cold boot, or the same bytes in the memory of a running guest.
$root = shift || "";
@fix = (
  ["PS2Mouse", 2286488124,
   "85c9770a754381fa80b2e60e", "85c97f0a754381fa80b2e60e"],
  ["PS2Keyboard", 2852463077,
   "ba64000000ec83e00189ec5dc3", "e46483e0213c010f94c0c9c390"],
  ["PS2Keyboard", 0,
   "ba64000000eca801743f", "e46424213c0175419090"],
);
foreach $f (@fix) {
  ($n, $sum, $old, $new) = @$f;
  $p = "$root/usr/Devices/$n.config/${n}_reloc";
  open(F, $p) || die "$p: $!\n"; binmode(F); undef $/; $d = <F>; close(F);
  $o = pack("H*", $old); $w = pack("H*", $new);
  if (index($d, $w) >= 0) { print "$n: already done\n"; next; }
  $i = index($d, $o);
  die "$n: the bytes are not there once\n" if $i < 0 || index($d, $o, $i + 1) >= 0;
  if ($sum) {
    ($s) = split(/ /, `cksum $p`);
    die "$n: not Apple's file (cksum $s)\n" if $s != $sum;
  }
  substr($d, $i, length($o)) = $w;
  chmod(0644, $p); open(F, ">$p") || die "$p: $!\n"; binmode(F);
  print F $d; close(F) || die "$p: $!\n"; chmod(0444, $p);
  print "$n: repaired at $i\n";
}
