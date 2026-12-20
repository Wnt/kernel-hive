#!/bin/bash
# gui.sh <qmp> <shotdir> — keyboard-only Add Printer wizard on nt4 (window positions vary):
# LPR Port 10.99.0.50 queue lp, driver "HP Color LaserJet 5/5M PS" from C:\PRNSRC,
# name "HP Color LaserJet MFP M477fdw", test page YES. UK layout: qcode `less` types '\'.
set -e
Q=$1
S=$2
mkdir -p "$S"
R="$(cd "$(dirname "$0")/../../../dev" && pwd)"
k(){ python3 "$R"/qmp-type.py --qmp "$Q" --keys "$@" >/dev/null; }
t(){ python3 "$R"/qmp-type.py --qmp "$Q" --raw "$1" >/dev/null; }
w(){ python3 "$R"/fb-wait.py --qmp "$Q" --settle "${2:-1.5}" --timeout "${3:-30}" --out "$S/$1.png" | tail -1; }
k ctrl-esc; k r; w 00-run
t "control printers"; k ret; w 01-printers 2
k home; k ret; w 02-wizard 2           # Add Printer
k ret; w 03-ports 2                     # Next (My Computer)
k alt-t; w 04-monitors                  # Add Port...
k end; k alt-p; w 05-lprdlg             # LPR Port -> New Port...
t "10.99.0.50"; k tab; t "lp"; w 06-lprfilled
k ret; w 07-afterok 2                   # OK (runs an LPD queue query)
k esc; w 08-portlist                    # Close
k ret                                   # Next -> loads ntprint.inf
python3 "$R"/fb-wait.py --qmp "$Q" --change --timeout 60 >/dev/null || true
w 09-drivers 3 120
t "hp"; k tab; t "HP Color LaserJet 5/"; w 10-ps 2
k ret; w 11-name
t "HP Color LaserJet MFP M477fdw"; k ret; w 12-share
k ret; w 13-testpage                    # Not shared -> Next
k ret; w 14-insertdisk 2                # Finish (test page Yes)
k ret; w 15-filesneeded                 # OK -> alternate location
t "C:"; k less; t "PRNSRC"; w 16-path
k ret; w 17-done 5 180
