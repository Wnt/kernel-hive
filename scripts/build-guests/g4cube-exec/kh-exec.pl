# kh-exec.pl: the guest half of exec_kind "sh_tcp" where the visitor cannot become root
# (g4cube, Mac OS X 10.1): one /bin/sh per call as the visitor, behind the station's token.
# enable-exec.sh sends it to a perl that evals it, so neither it nor @TOKEN@ is in a file of
# the guest. It lives in the checkpoint only.
use IO::Socket;
use POSIX 'setsid';
exit if fork;
setsid;
exit if fork;
$0 = 'kh-exec';
chdir '/';
$SIG{CHLD} = 'IGNORE';
open STDIN,  '</dev/null';
open STDOUT, '>/dev/null';
open STDERR, '>/dev/null';
$l = IO::Socket::INET->new(LocalPort => 7788, Listen => 5, Reuse => 1) or exit 1;
while (1) {
    $c = $l->accept or next;
    if ($c->peerhost ne '10.99.0.1' or fork) { close $c; next }
    close $l;
    $SIG{CHLD} = 'DEFAULT';
    alarm 20;
    $t = '';
    while (length $t < 99 and sysread($c, $b, 1) and $b ne "\n") { $t .= $b }
    alarm 0;
    exit 1 if $t ne '@TOKEN@';
    syswrite $c, "KHX1\n", 5;
    open STDIN,  '<&' . fileno $c;
    open STDOUT, '>&' . fileno $c;
    open STDERR, '>&' . fileno $c;
    close $c;
    exec '/bin/sh';
}
