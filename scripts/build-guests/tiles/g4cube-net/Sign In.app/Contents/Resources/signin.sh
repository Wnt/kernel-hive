#!/bin/sh
# shellcheck disable=SC2006,SC2009,SC2012,SC2046,SC2086,SC2164,SC2003 # written for /bin/sh of Mac OS X 10.1
# Login item. Opens Fire once the gateway answers, and opens it again when its connection has died
# (a long pause of the station). A visitor who quits Fire is left alone.
gw=10.99.0.2
# Made when the account has its password (finish.sh): without it every try would be a failed login.
[ -f '/Library/Application Support/Kernel Hive/account-ready' ] || exit 0
up() { [ -n "$(/usr/bin/curl -s -m 5 http://$gw/ 2>/dev/null)" ]; }
pid() { /bin/ps -axww | /usr/bin/grep 'Fire.app/Contents/MacOS/Fire' | /usr/bin/grep -v grep | /usr/bin/awk '{print $1}'; }
conn() { /usr/sbin/netstat -an | /usr/bin/grep "$gw.5190 .*ESTABLISHED" >/dev/null; }
loop() {
  until up; do sleep 5; done
  /usr/bin/open -a /Applications/Fire.app
  sleep 60
  n=0
  while :; do
    if [ -n "$(pid)" ] && ! conn; then n=$(expr $n + 1); else n=0; fi
    if [ $n -ge 3 ] && up; then
      kill $(pid)
      sleep 3
      /usr/bin/open -a /Applications/Fire.app
      sleep 60
      n=0
    fi
    sleep 15
  done
}
loop </dev/null >/dev/null 2>&1 &
