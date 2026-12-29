#!/bin/sh
# Build and install BochsFB inside Rhapsody DR2, as root, from this directory.
H=/System/Library/Frameworks/System.framework/Headers
cc -O2 -Wall -static -fno-common -DKERNEL -DKERNEL_PRIVATE -DDRIVER_PRIVATE -DMACH_USER_API -I. -I$H -I$H/bsd -c BochsFB.m || exit 1
kl_ld -n BochsFB -l Load_Commands.sect -i BochsFB_instance -o BochsFB_reloc BochsFB.o || exit 1
D=/private/Drivers/i386/BochsFB.config
rm -rf $D
mkdir $D
cp -r BochsFB_reloc Default.table Display.modes English.lproj $D
cp Default.table $D/Instance0.table
chown -R root.wheel $D
chmod 755 $D $D/English.lproj
chmod 644 $D/*.* $D/*_reloc $D/English.lproj/*
ls -l $D
