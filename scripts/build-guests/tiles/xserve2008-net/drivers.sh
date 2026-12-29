#!/bin/sh
# Run once as root in the guest, then restart. Two of Apple's drivers of 10.5.0 do not suit a virtual machine:
# 1. AppleIntelCPUPowerManagement waits for work in a loop, so an idle guest takes a whole core. Without it the kernel halts.
# 2. AppleRTL8139Ethernet does not use the card's receive interrupt but polls with the card's timer, about 1000 times a second.
#    It restarts the timer first and acknowledges the interrupt after that. If the timer runs out in between, which takes only
#    a millisecond away from the core, the interrupt is lost and the card stays deaf until the counter wraps, 128 s later.
#    One byte in enableHardwareInterrupts() (je -> jmp) selects the ordinary interrupts, which the driver uses at 10 Mbit/s.
E=/System/Library/Extensions
K="/Library/Application Support/Kernel Hive/Disabled Extensions"
N=$E/IONetworkingFamily.kext/Contents/PlugIns/AppleRTL8139Ethernet.kext/Contents/MacOS/AppleRTL8139Ethernet
mkdir -p "$K"
[ -d $E/AppleIntelCPUPowerManagement.kext ] && mv $E/AppleIntelCPUPowerManagement.kext "$K/"
perl -0777 -pi -e 'BEGIN { $n = 0 } $n += s/\x80\xb9\x38\x01\x00\x00\x00\x74(\x21\x8b\x81\xd4\x00\x00\x00\xc7\x40\x54\x00\x80\x00\x00)/\x80\xb9\x38\x01\x00\x00\x00\xeb$1/; END { print STDERR "network driver: $n place changed\n" }' $N
chown root:wheel $N
touch $E
rm -f $E.mkext
echo "drivers done; restart"
