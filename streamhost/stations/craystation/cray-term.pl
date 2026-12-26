#!/usr/bin/perl
# =============================================================================
# stations/craystation/cray-term.pl — one of the two terminals of the Cray X-MP.
#
# Runs as the command of the station's xterm and joins it to the machine's unix
# socket (scripts/cray/cray-machine.py, docs/lab/CRAY-MACHINE.md). The machine
# draws the present screen when a terminal comes, so this keeps nothing itself.
#
# Once a second it sends a NUL. The daemon SIGSTOPs this process when nobody
# watches the station, the NULs end, and a machine with no terminal alive stops.
#
# Perl, not Python: the container's Debian is a minbase and has no python3.
# =============================================================================
use strict;
use warnings;
use IO::Socket::UNIX;
use IO::Select;

my $path = $ENV{CRAY_SOCKET} || '/run/cray/tty.sock';
$| = 1;
$SIG{PIPE} = 'IGNORE';
system('stty raw -echo 2>/dev/null');

while (1) {
    my $sock = IO::Socket::UNIX->new(Peer => $path);
    if (!$sock) { sleep 1; next; }
    $sock->autoflush(1);
    my $sel  = IO::Select->new($sock, \*STDIN);
    my $beat = 0;
    LINE: while (1) {
        if (time != $beat) {
            $beat = time;
            last LINE unless syswrite($sock, "\0");
        }
        for my $h ($sel->can_read(0.5)) {
            my $got = sysread($h, my $chunk, 65536);
            if (!$got) {
                exit 0 if $h != $sock;    # the xterm has gone
                last LINE;                # the machine's keeper restarts: come back
            }
            if ($h == $sock) { print $chunk; }
            else             { $chunk =~ tr|\n|\r|; last LINE unless syswrite($sock, $chunk); }
        }
    }
    close $sock;
    sleep 1;
}
