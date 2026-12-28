#!/bin/sh
# shellcheck disable=SC2006,SC2196 # Solaris 9: its Bourne shell has no $() and its /usr/bin/grep no -E
# 5 of 6: icons, menu entries and file types of programs that are no longer on the disk (docs/guests/v120.md).
# Safe to run twice. Log out or restart afterwards: the front panel reads its files at login.
[ -d /opt/staroffice7 ] && {
  echo 'StarOffice is on this disk: nothing removed'
  exit 1
}
cd /.dt/types || exit 1
for f in *.dt *.fp; do [ -f "$f" ] && grep StarOffice "$f" >/dev/null && {
  echo "$f"
  rm -f "$f"
}; done
rm -f /.dt/icons/StarOffice_7_*
rm -rf '/.gnome/apps/StarOffice 7'
rm -f /.desktop/so7*.desktop
# GNOME's own lists: remove a file only when it holds nothing but StarOffice
for f in application-info/user.applications mime-info/user.keys mime-info/user.mime; do
  grep StarOffice "/.gnome/$f" >/dev/null 2>&1 && {
    echo "$f"
    rm -f "/.gnome/$f"
  }
done
if [ -f /.mailcap ]; then
  grep -v /opt/staroffice7/ /.mailcap >/tmp/m
  cat /tmp/m >/.mailcap
  [ -s /.mailcap ] || rm -f /.mailcap
fi
if [ -f /.mime.types ]; then
  egrep -v 'vnd\.(sun\.xml|stardivision)\.' /.mime.types >/tmp/m
  cat /tmp/m >/.mime.types
  [ -s /.mime.types ] || rm -f /.mime.types
fi
rm -f /tmp/m
# links to programs that are gone
for d in /usr/local/bin /opt/sfw/bin; do
  for l in "$d"/*; do [ -h "$l" ] && [ ! -r "$l" ] && [ ! -x "$l" ] && {
    echo "$l"
    rm -f "$l"
  }; done
done
# "Text Document" stays first on the front panel and opens the desktop's own editor
cat >/.dt/types/TextDocument.fp <<'X'
CONTROL TextDocument
{
  TYPE			icon
  CONTAINER_NAME	Top
  CONTAINER_TYPE	BOX
  POSITION_HINTS	first
  ICON			Fppenpd
  LABEL			Text Document
  PUSH_ACTION		Dtpad
  DROP_ACTION		Dtpad
  HELP_TOPIC		FPOnItemTextEditor
  HELP_VOLUME		FPanel
}
X
ls /.dt/types
