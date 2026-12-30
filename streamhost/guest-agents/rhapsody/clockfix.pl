#!/usr/bin/perl
# clockfix.pl [root]: repair the clock of DR2's kernel in place, or say that it was done.
#
# The time is the ticks that were counted plus what the timer chip has done since the last
# one. When the chip has started again but its interrupt has not been taken yet, the kernel
# sees a count above the one it read before and adds a tick to the result. It does that once:
# the next reading looks ordinary, and the time steps back by 10 ms. On a real PC there is
# hardly ever room for two readings there; in a virtual machine it happened 28 times a second
# to a program that did nothing else. QuickTime then jumps to the end of a film or stands
# still, and the mouse driver loses its place in a packet (ps2fix.pl).
#
# Now the kernel keeps how many restarts it has seen before their interrupts (the unused two
# bytes after the last count), adds all of them, and each interrupt takes one away.
#
# Needs a boot.
$root = shift || "";
$p = "$root/mach_kernel";
$early = "1a5c2300"; $last = "185c2300";
%new = (
  # the timer interrupt: call the piece below in place of "the last count is a full one"
  0xc8e84, "e843050000" . "90" x 9,
  # the reading: %bx is the last count, 0xfc(%ebp) the nanoseconds
  0xc932e, "ec88c1ec88c5"            # inb %dx,%al; movb %al,%cl; inb %dx,%al; movb %al,%ch
    . "0fb7f1" . "6639de"            # movzwl %cx,%esi; cmpw %bx,%si
    . "668935$last"                  # movw %si,last
    . "7607" . "66ff05$early"        # jbe over; incw early
    . "0fb71d$early"                 # movzwl early,%ebx
    . "57" . "e8bddeffff"            # pushl %edi; call _splx
    . "69db80969800" . "015dfc"      # imull $10000000,%ebx; addl %ebx,0xfc(%ebp)
    . "eb18" . "90" x 24,
  # _event_get had a copy of the same code: call the first one, other half first
  0xc93c4, "e827ffffff" . "92" . "c3" . "90"
    # the interrupt's piece
    . "66833d${early}00" . "7408"    # cmpw $0,early; je over
    . "66ff0d$early" . "c3"          # decw early; ret
    . "66c705${last}9c2e" . "c3",    # movw $0x2e9c,last; ret
);
open(F, $p) || die "$p: $!\n"; binmode(F); undef $/; $d = <F>; close(F);
$done = 1;
foreach $a (keys %new) {
  $b = pack("H*", $new{$a});
  $done = 0 if substr($d, $a, length($b)) ne $b;
  substr($d, $a, length($b)) = $b;
}
if ($done) { print "mach_kernel: already done\n"; exit 0; }
($s) = split(/ /, `cksum $p`);
die "mach_kernel: not Apple's file (cksum $s)\n" if $s != 2596133152;
chmod(0644, $p); open(F, ">$p") || die "$p: $!\n"; binmode(F);
print F $d; close(F) || die "$p: $!\n"; chmod(0444, $p);
print "mach_kernel: repaired\n";
