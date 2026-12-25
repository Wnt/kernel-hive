# Load test of the public museum

How many visitors the web side carries, measured from outside it: `load.mjs` on another
computer (the M5) makes the visitors, `watch.py` on CT950 watches labhost and says when to
stop, and `burn.sh` fills labhost's CPU to see when the machines begin to wait.

Ask for the turn first, and look that nobody is in the museum: with a real visitor there the
watcher stops the test by itself.

## The mark

Every request of the test carries a secret in `X-KH-Load-Test`. The web server then leaves it
out of the visitor statistics, analytics, logs and traces the page sends. It gives no right and
lifts no limit. Without the file on the server nothing is marked, and `load.mjs` refuses to start
until the server says that it knows the mark.

```sh
umask 077; openssl rand -hex 32 > loadtest.token      # on the M5, never in the repository
```

The same line goes to `state/loadtest.token` beside the server (`LOADTEST_TOKEN` in
`scripts/serve/config.py`), readable by the web server's user alone. Remove both files when the
tests are over.

## A run

```sh
python3 scripts/dev/load-test/watch.py --out watch.jsonl          # CT950, port 8791

ulimit -n 10240                                                    # M5
node load.mjs --token loadtest.token --watch http://<ct950>:8791 --kind pages
node load.mjs --token loadtest.token --watch http://<ct950>:8791 --kind files
```

* `pages`: 10 to 2000 open pages that load the front page and its documents and go on asking as
  a page does. `--poll-secs` sets how often, to compare.
* `files`: 4 to 384 simultaneous downloads of what a visitor loads first.

It stops at the first of: more than 2 % errors, a slow 95th percentile, `--max-gb` (2) downloaded,
or the watcher's no. The watcher stops at 85 % CPU, 400 Mbit/s sent from home, 80 ms ping, a real
visitor, or when labhost does not answer.

The M5 is in the home network, so each byte leaves through the home line, comes back through the
edge, and counts in the edge's monthly transfer. Files from the edge's own cache only come in.

## Where the files come from

The same `files` steps with and without the edge's cache tell whether it should keep the files or
only pass them on from home. The switch is `FORWARDER_CACHE_MB` in the forwarder's
`deploy/server.env` (0 is off); that deploy restarts only the edge's daemon.

## Reading it

| | |
|---|---|
| `stationsDelay` | what the load guard goes by: the share of the time the machines wanted a core and waited |
| `emulatorDelay` | the same from the scheduler's own per-thread count, which is higher as every thread's wait adds up |
| `cpu`, `hostWait` | the whole host, builds and backups included |
| `webCpu`, `tunnelCpu` | the web server and the agent of the tunnel, percent of one core |
| `edgeCpu`, `edgeFreeMB`, `edgeDiskMbit` | the edge: its one core with TLS and all else, free memory, disk |
| `edgeInMbit`, `edgeOutMbit`, `upMbit` | the edge's line both ways, and what leaves home |
| `edgeHits` | files the edge gave from its own disk |
