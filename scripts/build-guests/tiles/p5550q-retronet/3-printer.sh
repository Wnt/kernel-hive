#!/bin/sh
# p5550q, in the guest as root: the queue hpm477, which is also the default one.
PATH=/usr/bin:/usr/sbin:/usr/dt/bin:/usr/bin/X11
export PATH
cat >/usr/lib/lpd/hpm477 <<'X'
#!/bin/sh
# Queue backend for the museum's HP printer: PostScript and PCL go as they are, plain text gets PCL's
# A4 page and "a line feed also returns the carriage". Sent over LPD by the Perl below, not by IBM's
# rembak: its control file has an L line, and the printer makes a banner page of that for every job.
for f in "$@"; do :; done
t=/var/spool/lpd/hpm477.$$; trap 'rm -f $t' 0
e=`printf '\033'`
case "`dd if="$f" bs=2 count=1 2>/dev/null`" in
%!|$e*) cat "$f" ;;
*) printf '\033E\033&l26A\033&k2G\033(s12H'; cat "$f"; printf '\033E' ;;
esac > $t
/usr/bin/perl -e '
use Socket;
($t) = @ARGV; $n = sprintf("%03d", $$ % 1000); $h = "p550q";
($u) = split(/@/, $ENV{PIOFROM} || "root"); $j = $ENV{PIOTITLE} || "print"; $j =~ s/[^ -~]//g; $j = substr($j, 0, 60);
$c = "H$h\nP$u\nJ$j\nldfA$n$h\nUdfA$n$h\nN$j\n";
sub ack { sysread(S, $a, 1) == 1 && $a eq "\0" or die "printer: refused\n" }
sub put { my $d = shift; while (length $d) { $w = syswrite(S, $d, length $d) or die "printer: $!\n"; substr($d, 0, $w) = "" } }
$SIG{ALRM} = sub { die "printer: no answer\n" }; $SIG{PIPE} = "IGNORE"; alarm 300;
socket(S, PF_INET, SOCK_STREAM, 6) && connect(S, sockaddr_in(515, inet_aton("10.99.0.50"))) or die "printer: $!\n";
put("\002lp\n"); ack(); put("\002" . length($c) . " cfA$n$h\n"); ack(); put("$c\0"); ack();
put("\003" . (-s $t) . " dfA$n$h\n"); ack(); open(F, $t); put($b) while sysread(F, $b, 32768); put("\0"); ack();
' $t || exit 64
X
chmod 755 /usr/lib/lpd/hpm477
grep qdaemon /etc/inittab || mkitab -i cons 'qdaemon:23456789:wait:/usr/bin/startsrc -sqdaemon'
startsrc -s qdaemon
mkque -qhpm477 -D -a 'up = TRUE'
mkquedev -qhpm477 -dlan -a 'backend = /usr/lib/lpd/hpm477'
grep LPDEST /etc/environment || echo 'LPDEST=hpm477' >>/etc/environment
