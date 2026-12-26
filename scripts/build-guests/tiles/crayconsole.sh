#!/bin/bash
# crayconsole shows the other console of craystation's machine: one builder makes both.
exec "$(dirname "${BASH_SOURCE[0]}")/craystation.sh" "$@"
