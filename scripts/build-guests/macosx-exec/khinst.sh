#!/bin/sh
# khinst.sh: the guest half of `labctl exec` (exec_kind sh_tcp) on Mac OS X.
# On the CD that make-cd.sh builds; in Terminal:  sudo sh /Volumes/KH/khinst.sh
# 10.3 has xinetd, 10.4 and later launchd; either starts one kh-exec per call on
# TCP 7788. No other service is turned on.
set -e
here=$(dirname "$0")
port=7788
[ "$(id -u)" = 0 ] || {
  echo "khinst: not root" >&2
  exit 1
}

mkdir -p /usr/local/sbin
cp "$here/kh-exec" /usr/local/sbin/kh-exec
chown root:wheel /usr/local/sbin/kh-exec
chmod 700 /usr/local/sbin/kh-exec

if [ -x /sbin/launchd ]; then
  plist=/Library/LaunchDaemons/kh-exec.plist
  cat >$plist <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple Computer//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>kh-exec</string>
  <key>ProgramArguments</key><array><string>/usr/local/sbin/kh-exec</string></array>
  <key>inetdCompatibility</key><dict><key>Wait</key><false/></dict>
  <key>Sockets</key>
  <dict><key>Listeners</key><dict>
    <key>SockServiceName</key><string>$port</string>
    <key>SockFamily</key><string>IPv4</string>
  </dict></dict>
</dict>
</plist>
EOF
  chown root:wheel $plist
  chmod 644 $plist
  launchctl unload $plist 2>/dev/null || true
  launchctl load $plist
else
  grep "^khexec" /etc/services >/dev/null || echo "khexec $port/tcp" >>/etc/services
  cat >/etc/xinetd.d/khexec <<EOF
service khexec
{
	disable     = no
	type        = UNLISTED
	port        = $port
	socket_type = stream
	protocol    = tcp
	wait        = no
	user        = root
	groups      = yes
	server      = /usr/local/sbin/kh-exec
	only_from   = 10.99.0.1
	cps         = 100 5
	instances   = 20
	log_type    = FILE /dev/null
}
EOF
  chmod 600 /etc/xinetd.d/khexec
  [ -f /var/run/xinetd.pid ] || {
    echo "khinst: xinetd does not run" >&2
    exit 1
  }
  kill -HUP "$(cat /var/run/xinetd.pid)"
fi
sleep 2
echo "Listening now; only $port may be new:"
netstat -an | grep LISTEN
