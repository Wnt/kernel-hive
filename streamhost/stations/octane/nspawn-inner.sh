#!/bin/bash
# PID 2 inside the Octane station's container: iris, headless, on its own planes.
set -euo pipefail
cd "${IRIS_WORK:-/work}"
exec "${IRIS_BIN:?}" --config iris.toml --no-window
