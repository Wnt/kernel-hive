#!/usr/bin/env bash
# =============================================================================
# build-guests/emulators/build-iris-onyx2.sh SRC OUT — the Onyx2 station's Iris
# for x86-64 Linux, cross-built in an arm64 Debian container on a development Mac.
#
# SRC is Wnt/iris, branch onyx2-b, 64188fb2 or later. The compiler comes from its
# rust-toolchain.toml. The software rasterizer gains from AVX2, so the build is
# for x86-64-v3 (any Intel server since 2013). The result links against
# trixie's glibc 2.41. A new binary needs a new golden: a snapshot names the
# binary it was made with.
# =============================================================================
set -euo pipefail
SRC=$(cd "$1" && pwd)
OUT=$2
CTX=${DOCKER_CONTEXT:-colima-museo}
N=onyx2-build
D() { docker --context "$CTX" "$@"; }
D inspect $N >/dev/null 2>&1 || D run -d --name $N --cpus "${CPUS:-4}" debian:trixie-slim sleep infinity
D exec $N sh -c 'command -v x86_64-linux-gnu-gcc >/dev/null || {
  dpkg --add-architecture amd64; apt-get update -q;
  apt-get install -qy --no-install-recommends ca-certificates curl git gcc g++ libc6-dev make pkg-config python3 \
    gcc-x86-64-linux-gnu g++-x86-64-linux-gnu libc6-dev:amd64 libasound2-dev:amd64 libclang1 clang; }'
tar -C "$SRC" --exclude ./target --exclude ./.git --no-xattrs -cf - . | D exec -i $N sh -c 'mkdir -p /src && tar -C /src -xf -'
# shellcheck disable=SC2016 # expands in the container
D exec $N bash -c '
set -e
export PATH=/root/.cargo/bin:$PATH
T=$(sed -n "s/^channel *= *\"\(.*\)\"/\1/p" /src/rust-toolchain.toml)
command -v rustup >/dev/null || curl -fsS https://sh.rustup.rs | sh -s -- -y -q --profile minimal --default-toolchain "$T"
cd /src; rustup target add x86_64-unknown-linux-gnu
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUSTFLAGS="-C target-cpu=x86-64-v3"
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=x86_64-linux-gnu-gcc CC_x86_64_unknown_linux_gnu=x86_64-linux-gnu-gcc \
  CXX_x86_64_unknown_linux_gnu=x86_64-linux-gnu-g++ PKG_CONFIG_ALLOW_CROSS=1 PKG_CONFIG_LIBDIR=/usr/lib/x86_64-linux-gnu/pkgconfig:/usr/share/pkgconfig
export BINDGEN_EXTRA_CLANG_ARGS="--target=x86_64-linux-gnu -I/usr/include/x86_64-linux-gnu"
CARGO_PROFILE_RELEASE_DEBUG=0 cargo build --release --target x86_64-unknown-linux-gnu --features lightning,jitv2,gpujit,idle-pause --bin iris -j "${JOBS:-4}"
x86_64-linux-gnu-strip -g -o /iris target/x86_64-unknown-linux-gnu/release/iris'
D cp $N:/iris "$OUT"
file "$OUT"
ls -l "$OUT"
