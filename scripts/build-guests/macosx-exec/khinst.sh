#!/bin/sh
# khinst.sh: the guest half of `labctl exec` (exec_kind sh_tcp) on Mac OS X 10.3, as
# root; enable-exec.sh sends it, after /usr/local/sbin/kh-exec. xinetd starts one
# kh-exec per call on TCP 7788. No other service is turned on.
set -e
port=7788
chown root:wheel /usr/local/sbin/kh-exec
chmod 700 /usr/local/sbin/kh-exec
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
# With no service on, no xinetd runs. This line is the one of the startup item IPServices.
if [ -f /var/run/xinetd.pid ]; then
  kill -HUP "$(cat /var/run/xinetd.pid)"
else
  /usr/sbin/xinetd -inetd_compat -pidfile /var/run/xinetd.pid
fi
