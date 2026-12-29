#!/bin/esh
# shellcheck shell=sh disable=SC1008

# A root shell on COM1 for the lab's `labctl exec`; see /etc/kh-serial.krk.
/bin/kuroko /etc/kh-serial.krk &
