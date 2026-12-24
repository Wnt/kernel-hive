#!/usr/bin/perl
# lpd input filter: the job goes to the museum printer's raw port, no banner.
use Socket;
socket(S,PF_INET,SOCK_STREAM,6);
connect(S,sockaddr_in(9100,inet_aton("10.99.0.50"))) || (sleep(10), exit(1));
undef $/;
$_ = <STDIN>;
unless (/^(%!|\e|\004)/) { s/\r?\n/\r\n/g; $_ .= "\f"; }
select(S); $| = 1;
print;
shutdown(S,1);
read(S,$x,1);
exit(0);
