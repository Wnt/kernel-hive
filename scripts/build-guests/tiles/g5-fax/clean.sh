#!/bin/sh
# As root, last of all, before ../g5-net/clean.sh: no traces of the test faxes.
rm -f /Users/Shared/Faxes/* /var/spool/fax/* /var/run/kh-fax.seen /var/log/fax/* /Users/visitor/.lpoptions
rm -rf /tmp/*.txt /tmp/*.sh /tmp/*.g3 /tmp/*.pdf /tmp/rc.* /private/var/tmp/kh*
ls -la /tmp /var/spool/fax /Users/Shared/Faxes
