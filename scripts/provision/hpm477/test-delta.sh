#!/bin/bash
# test-delta.sh — the delta-row codec of a patched QEMU source tree, on its own.
#
#   test-delta.sh <qemu source dir>
#
# Cuts the codec out of hw/misc/hp-neptune-delta.c (it needs nothing of QEMU but a few
# macros), builds it with the address and undefined-behaviour sanitizers, and checks that
# every random image comes back from compress + decompress, that damaged streams are
# refused or decoded inside the row, and that a count longer than any row is refused.
set -euo pipefail
SRC="${1:?usage: test-delta.sh <qemu source dir>}/hw/misc/hp-neptune-delta.c"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
{
  cat <<'C'
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define g_realloc realloc
#define g_malloc0(n) calloc(1, n)
static void freep(void *p) { free(*(void **)p); }
#define g_autofree __attribute__((cleanup(freep)))
C
  sed -n '/^\/\* -* codec \*\/$/,/^\/\* -* device \*\/$/p' "$SRC"
  cat <<'C'
#define ROWS 6
static bool unpack(const uint8_t *in, size_t len, uint32_t w, uint8_t *want)
{
    /* exact heap copies: one byte outside either is an error of the sanitizer */
    uint8_t *i = malloc(len ? len : 1), *o = malloc((size_t)w * ROWS);
    uint32_t done;
    bool ok;

    memcpy(i, in, len);
    ok = hpn_delta_unpack(i, len, o, w, ROWS, &done);
    if (want) {
        assert(ok && done == ROWS && !memcmp(o, want, (size_t)w * ROWS));
    }
    free(i);
    free(o);
    return ok;
}

int main(void)
{
    static uint8_t img[ROWS * 4096];
    int refused = 0, n;

    srand(1);
    for (n = 0; n < 20000; n++) {
        uint32_t w = 1 + rand() % (n % 10 ? 300 : 4096), r, x, same = 1 + rand() % 40;
        DeltaOut out = { .limit = 1 << 20 };
        DeltaEnc enc = { 0xff, 0xff };
        uint8_t *seed = calloc(1, w), *cut;

        for (x = 0; x < w * ROWS; x++) {
            img[x] = x && rand() % same ? img[x >= w && rand() % 2 ? x - w : x - 1] : rand();
        }
        for (r = 0; r < ROWS; r++) {
            uint8_t *cur = malloc(w);
            memcpy(cur, img + r * w, w);
            delta_enc_row(&enc, &out, cur, seed, w, 1);
            memcpy(seed, cur, w);
            free(cur);
        }
        unpack(out.buf, out.len, w, img);
        cut = malloc(out.len);
        memcpy(cut, out.buf, out.len);
        cut[rand() % out.len] = rand() % 2 ? 0xff : rand();
        refused += !unpack(cut, out.len, w, NULL);
        free(cut);
        free(out.buf);
        free(seed);
    }
    /* a seed copy and a run whose count is 2^32 + a few: refused, not taken as the few */
    for (n = 0; n < 2; n++) {
        const size_t ff = 0xffffffffu / 0xff;
        uint8_t *b = malloc(ff + 8), *p = b;

        *p++ = n ? 0x87 : 0x18;
        if (n) {
            *p++ = 0x55;
        }
        memset(p, 0xff, ff);
        p += ff;
        memset(p, 0, 5);
        p += n ? 1 : 5;
        assert(!unpack(b, p - b, n ? 8 : 4, NULL));
        free(b);
    }
    printf("delta codec: 20000 images, %d damaged streams refused, oversized counts refused\n", refused);
    return 0;
}
C
} >"$T/t.c"
cc -std=gnu11 -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -o "$T/t" "$T/t.c"
"$T/t"
