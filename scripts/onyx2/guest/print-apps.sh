#!/bin/sh
# print-apps.sh, in the guest (IRIX 6.5) as root: OpenOffice and the PDF viewer print to the museum's printer.
# lp, lpr, jot, imgview and Mozilla use the queue hpm477 already. These two have settings of their own, and both had an
# empty command, so a page went nowhere:
#   OpenOffice 1.0  its only printer was a "Generic Printer"
#   xpdf            (also started as acroread) "Print with command" was empty
# Safe to run again. A machine without the program is left as it is.
# shellcheck disable=SC2196 # IRIX has no grep -E
Q=hpm477
T=/tmp/pa.$$
put() { # the new text into the old file, which keeps its owner and mode
  test -s $T && cat $T >"$1"
  rm -f $T
}

F=/usr/OpenOffice/share/psprint/psprint.conf
if test -f $F; then
  nawk '
/^\[/ { on = ($0 == "[Generic Printer]" || $0 == "['$Q']"); if (on) $0 = "['$Q']" }
on && /^Printer=/ { $0 = "Printer=SGENPRT/'$Q'" }
on && /^DefaultPrinter=/ { $0 = "DefaultPrinter=1" }
on && /^Location=/ { $0 = "Location=The museum'"'"'s office" }
on && /^Comment=/ { $0 = "Comment=HP Color LaserJet Pro MFP M477fdw" }
on && /^Command=/ { $0 = "Command=/usr/bin/lp -d '$Q'" }
{ print }' $F >$T
  put $F
  sed -n "/^\[$Q\]/,\$p" $F | egrep '^(\[|Printer|DefaultPrinter|Location|Comment|Command)'
fi

F=/usr/etc/xpdfrc
if test -f $F; then
  {
    sed '/^psFile/d' $F
    echo "psFile \"|/usr/bin/lp -d $Q\""
  } >$T
  put $F
  grep '^psFile' $F
fi

# GSview's "Queue" is a command; its own is a bare lp with data for an old DeskJet. The settings are per person.
F=/usr/demos/.gsview.ini
if test -x /usr/bin/gsview; then
  if test -f $F; then
    sed -e 's/^PrinterQueue=.*/PrinterQueue=lp -d '$Q'/' -e 's/^PrintMethod=.*/PrintMethod=2/' $F >$T
  else
    cat >$T <<E
[GSview-4.6]
Version=4.6
GSversion=704
Configured=1
GhostscriptDLL=libgs.so
GhostscriptEXE=gs

[Options]
Language=en
Media=A4
PrinterQueue=lp -d $Q
PrintMethod=2
E
  fi
  put $F
  chown demos:demos $F
  egrep '^Print(erQueue|Method)' $F
fi
