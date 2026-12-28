#!/bin/sh
# launchers.sh - IN THE GUEST as root, before retronet-bake.sh: the programs on the
# desktop. SGI's light Open Inventor demos come first; the ones that fill a whole
# InfiniteReality are in a folder, because they are slow here (docs/guests/onyx2.md).
# IRIX's Bourne shell. Idempotent. The Performer demos' own files ask for a
# control panel (-g 1), which does not fit in a small window: use copies without it.
D=/usr/demos/Desktop B=/usr/demos/Desktop/Big_3D_demos
mkdir -p $B
rm -f $D/*.demo $B/*.demo
# launcher FILE FOLDER COMMAND : one icon
launcher() {
  cat >"$1" <<X
#!/bin/sh
# kernel-hive: a program on the visitors' desktop.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd $2 && exec $3
X
  chmod 755 "$1"
}
I=/usr/demos/Inventor M=/usr/share/data/models P=/usr/share/Performer/data
launcher $D/Windmill.demo $I "./gview /usr/demos/data/Inventor/windmill.iv"
launcher $D/Faces.demo $I "./qmorf $M/CyberHeads/*.iv"
launcher $D/Wright_Flyer.demo $I "ivview $M/vehicles/kittyHawk.iv"
launcher $D/Maze.demo $I ./maze
launcher $D/OpenOffice.demo /usr/demos soffice
launcher $D/NEdit.demo /usr/demos nedit
launcher $D/Mozilla.demo /usr/demos /usr/local/bin/web
launcher $B/Quake.demo /usr/games/sgiquake "./quake.gl.r10k -nofullscreen +_windowed_mouse 1"
for f in tux town; do sed "s/^cmdline -g 1/cmdline -g 0/" $P/$f.perfly >$P/kh-$f.perfly; done
launcher $B/Tux_and_Iris.demo $P "perfly -W 480,384 kh-tux.perfly"
launcher $B/Town.demo $P "perfly -W 480,384 kh-town.perfly"
chown -R demos.demos $D
sync
echo LAUNCHERS-DONE
