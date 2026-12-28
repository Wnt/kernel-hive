#!/usr/bin/env bash
# =============================================================================
# build-guests/emulators/build-iris-cross.sh OUT — the Iris of the five SGI
# stations (indyr4400, indigo2, o2, octane, fuel) for x86-64 Linux, cross-built in an
# arm64 Debian container on a development Mac.
#
# The source is the commit build-iris-native.sh pins (IRIS_FORK_PIN on Wnt/iris
# kernel-hive); SRC=<checkout> builds a local tree instead. The compiler comes
# from its rust-toolchain.toml. The result links against trixie's glibc 2.41.
#
# A snapshot names the binary it was made with. When the state's format did not
# change, start the station's golden once with KH_PROVENANCE=warn and SAVEST it
# again; otherwise bake a new one.
# =============================================================================
set -euo pipefail
OUT=${1:?usage: build-iris-cross.sh OUT}
CTX=${DOCKER_CONTEXT:-colima-museo}
N=iris-build
HERE=$(cd "$(dirname "$0")" && pwd)
if [ -z "${SRC:-}" ]; then
  URL=$(sed -n 's/^IRIS_FORK_URL=.*:-\(.*\)}"$/\1/p' "$HERE/build-iris-native.sh")
  PIN=$(sed -n 's/^IRIS_FORK_PIN=.*:-\(.*\)}"$/\1/p' "$HERE/build-iris-native.sh")
  SRC=$(mktemp -d)
  trap 'rm -rf "$SRC"' EXIT
  git -C "$SRC" init -q
  git -C "$SRC" fetch -q --depth 1 "$URL" "$PIN"
  git -C "$SRC" checkout -q FETCH_HEAD
fi
D() { docker --context "$CTX" "$@"; }
D inspect $N >/dev/null 2>&1 || D run -d --name $N --cpus "${CPUS:-4}" debian:trixie-slim sleep infinity
D exec $N sh -c 'command -v x86_64-linux-gnu-gcc >/dev/null || {
  dpkg --add-architecture amd64; apt-get update -q;
  apt-get install -qy --no-install-recommends ca-certificates curl git gcc g++ libc6-dev make pkg-config python3 \
    gcc-x86-64-linux-gnu g++-x86-64-linux-gnu libc6-dev:amd64 libasound2-dev:amd64 libclang1 clang; }'
tar -C "$SRC" --exclude ./target --exclude ./.git --no-xattrs -cf - . | D exec -i $N sh -c 'mkdir -p /src && tar -C /src -xf -'
# shellcheck disable=SC2016 # expands in the container
D exec -e JOBS="${JOBS:-4}" $N bash -c '
set -e
export PATH=/root/.cargo/bin:$PATH
T=$(sed -n "s/^channel *= *\"\(.*\)\"/\1/p" /src/rust-toolchain.toml)
command -v rustup >/dev/null || curl -fsS https://sh.rustup.rs | sh -s -- -y -q --profile minimal --default-toolchain "$T"
cd /src; rustup target add x86_64-unknown-linux-gnu
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=x86_64-linux-gnu-gcc CC_x86_64_unknown_linux_gnu=x86_64-linux-gnu-gcc \
  CXX_x86_64_unknown_linux_gnu=x86_64-linux-gnu-g++ PKG_CONFIG_ALLOW_CROSS=1 PKG_CONFIG_LIBDIR=/usr/lib/x86_64-linux-gnu/pkgconfig:/usr/share/pkgconfig
export BINDGEN_EXTRA_CLANG_ARGS="--target=x86_64-linux-gnu -I/usr/include/x86_64-linux-gnu"
CARGO_PROFILE_RELEASE_DEBUG=0 cargo build --release --target x86_64-unknown-linux-gnu --features lightning,jitv2,gpujit,idle-pause --bin iris -j "$JOBS"
x86_64-linux-gnu-strip -g -o /iris target/x86_64-unknown-linux-gnu/release/iris'
D cp $N:/iris "$OUT"
file "$OUT"
ls -l "$OUT"
