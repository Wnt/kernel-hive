#!/bin/bash
# PID 2 inside the Indigo2 station's container: iris, headless, on its own planes.
set -euo pipefail
cd "${IRIS_WORK:-/work}"
exec "${IRIS_BIN:?}" --config iris.toml --no-window
