#!/bin/sh
# printer.sh: run as root inside Rhapsody after the walk-in seed was saved: the museum's own
# machine prints on the hpm477, a walk-in copy has no printer in its network.
niutil -create . /machines/hpm477
niutil -createprop . /machines/hpm477 ip_address 10.99.0.50
P=/printers/hpm477
niutil -create . $P
niutil -createprop . $P lp
niutil -createprop . $P rm hpm477
niutil -createprop . $P rp raw
niutil -createprop . $P sd /private/var/spool/lpd/hpm477
niutil -createprop . $P lf /var/log/lpr.log
niutil -createprop . $P mx 0
niutil -createprop . $P ty "HP DeskJet 1200C/PS"
niutil -createprop . $P note "HP Color LaserJet M477"
niutil -createprop . $P nxformat 3.0
niutil -createprop . $P sh
su guest -c "defaults write NSGlobalDomain NSPrinter hpm477"
su guest -c "defaults write NSGlobalDomain NSPrinterHost hpm477"
niutil -read . $P
sync
