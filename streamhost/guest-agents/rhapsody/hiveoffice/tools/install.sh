#!/bin/sh
# install.sh: run as root in Rhapsody, in the folder that pack.sh's archive makes.
# Compiles HivePaint and HiveWrite as guest, puts the finished programs in /Local/Applications
# and in guest's home, and leaves their ProjectBuilder projects in ~guest/HivePaint and ~guest/HiveWrite.
HOME_DIR=/Local/Users/guest
cd "$(dirname "$0")" || exit 1
for N in HivePaint HiveWrite; do
  P=$HOME_DIR/$N
  rm -rf "$P"
  mkdir "$P" && cp projects/$N/* "$P" || exit 1
  # The sources must be older than what is made from them, and all of it older than the
  # clock at which the machine starts, or make cannot see what a visitor has changed.
  touch -t 199805010900 "$P"/*
  chown -R guest.staff "$P"
  chmod -R u+rw,go-w,a+r "$P"
  su guest -c "cd $P; gnumake" >/tmp/$N.log 2>&1 || {
    tail -20 /tmp/$N.log
    exit 1
  }
  for d in /Local/Applications $HOME_DIR; do
    rm -rf "$d/$N.app"
    cp -r "$P/$N.app" "$d/" && strip "$d/$N.app/$N"
  done
  chown -R root.wheel /Local/Applications/$N.app
  chmod -R a+rX,go-w /Local/Applications/$N.app
  chown -R guest.staff "$HOME_DIR/$N.app"
  find "$P/$N.app" "$P/$N.build" "$HOME_DIR/$N.app" /Local/Applications/$N.app -exec touch -t 199805011000 {} \;
  ls -ld "$P" /Local/Applications/$N.app "$HOME_DIR/$N.app"
done
