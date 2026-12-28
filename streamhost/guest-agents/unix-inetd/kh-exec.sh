#!/bin/sh
# kh-exec: the guest half of exec_kind "sh_tcp". inetd starts one per call, with
# the socket as stdin, stdout and stderr. Install as root, mode 0700, with
# @TOKEN@ replaced (EXEC_TOKEN_<ID> in the box-side local.env; never in the repo).
# Old Bourne shells only: no $(...), no printf, no test -x.
PATH=/sbin:/usr/sbin:/bin:/usr/bin:/usr/local/bin:/usr/X11R6/bin:/usr/openwin/bin
export PATH
# shellcheck disable=SC2162 # read -r is younger than these shells
read t
case "$t" in
  @TOKEN@) ;;
  *) exit 1 ;;
esac
t=
HOME=/
export HOME
echo KHX1
exec /bin/sh
