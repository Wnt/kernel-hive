# shellcheck shell=sh disable=SC2006,SC2009,SC2046,SC2162
# guest-install.sh.in: the exec channel (exec_kind sh_tcp) in a Solaris 2.6 to 10 guest.
# Run as root in the guest by enable-exec.py, after it has written /usr/sbin/kh-exec.
# Safe to run twice. It adds one line per file and starts no other service.
S=/etc/services
I=/etc/inetd.conf
L='khexec stream tcp nowait root /usr/sbin/kh-exec kh-exec'
chown root /usr/sbin/kh-exec
chmod 700 /usr/sbin/kh-exec
grep '^khexec' $S >/dev/null || echo 'khexec 7788/tcp' >>$S
case "`uname -s` `uname -r`" in
  "SunOS 5.10")
    # inetd is part of SMF here and does not read inetd.conf by itself.
    echo "$L" >/tmp/kh.conf
    svcs -H network/khexec/tcp >/dev/null 2>&1 || inetconv -i /tmp/kh.conf
    rm -f /tmp/kh.conf
    # IP Filter: labhost alone, and only this port. "quick" makes the place after the block rule right.
    F=/etc/ipf/ipf.conf
    R='pass in quick on hme0 proto tcp from 10.99.0.1 to any port = 7788 flags S keep state'
    if [ -s $F ] && grep 'port = 7788' $F >/dev/null; then :; elif [ -s $F ]; then
      echo "$R" >>$F
      echo "$R" | ipf -f -
    fi
    ;;
  SunOS*)
    grep '^khexec' $I >/dev/null || echo "$L" >>$I
    kill -HUP `ps -e | awk '$NF == "inetd" {print $1}'`
    ;;
  *) echo "kh-exec: unknown system" ;;
esac
sync
sleep 3
netstat -an | grep '7788 ' | grep LISTEN >/dev/null && echo KH-LISTENS
