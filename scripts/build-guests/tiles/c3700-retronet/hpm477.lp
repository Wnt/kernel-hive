#!/usr/bin/sh
# lp interface of the museum's printer: request-id user title copies options file ...
# Each file goes to the raw port of 10.99.0.50, so no banner sheet follows the page.
copies=$4
shift 5
while [ "${copies:-1}" -gt 0 ]; do
  for f; do
    until /usr/bin/perl /usr/local/bin/hpsend <"$f"; do sleep 5; done
  done
  copies=$((copies - 1))
done
exit 0
