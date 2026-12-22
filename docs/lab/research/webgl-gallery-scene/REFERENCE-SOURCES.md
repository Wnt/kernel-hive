# Reference sources for machine modelling

Where a modelling agent gets photos, brochures, manuals and dimensions of a
machine. Probed from the dev box on 2026-12-22 with small samples of the Sun
SPARCstation 5, SGI Indy and a few Macintosh and HP machines. "Tested" means the
bytes were fetched and looked at; anything else says so.

## Rules

- References are for looking at. Never commit or publish them; keep them under
  `~/scene-v2-reference/<your-new-subdir>/` with a `SOURCES.md` (URL, author,
  licence). Probe samples: `~/scene-v2-reference/source-access-2026-12-22/`.
- A file being downloadable does not make it free. Brochures, manuals and most
  hobbyist and museum photos are copyrighted. Commons and Openverse state a
  licence per file.
- A 403, captcha, bot check or login is a stop: use another source. No browser
  user-agent spoofing. Send an honest generic user agent with no personal data.
- One request at a time per host, with a pause. Many modelling agents in
  parallel should share one fetched set per machine, not each fetch their own.

## Start here

| Need | First | Then |
|---|---|---|
| Case, front, rear | Wikimedia Commons | hobbyist sites, Openverse |
| Insides | hobbyist sites, Commons ("inside", "open") | service manual, iFixit |
| Dimensions, part layout | service manual, CHM catalogue entry | brochure spec page |
| Original look, bundled peripherals | brochures (archive.org, Bitsavers mirror) | Wayback |
| Keyboards | deskthority wiki | Commons |

## Tested and working (plain `curl`, no login)

| Source | Got | Limits |
|---|---|---|
| Wikimedia Commons API | SS5 2500x1661, IIci inside 4565x3679, Indy front/back/open 6000x4000 | CC per file. Search often answers `cirrussearch-too-busy-error`: back off and retry |
| Openverse API | Openly licensed Flickr + Commons, no key; Flickr file 1024x683 | Mostly 1024 px for Flickr |
| archive.org API | SS5 data sheet and service manual, Indy product guide (includes an open-case photo), Sun and Mac brochures; frames out of an mp4 without downloading it | Rights vary, often unstated. Thin for HP |
| Bitsavers mirror `bitsavers.trailing-edge.com` | HP 9000 and SGI IRIS brochures; 1,925 index rows under `brochures/` | `bitsavers.org` itself answered 403; use the mirror. mirrorservice.org also answered |
| docs.oracle.com | SS5 model 110 service manual, 180 pages, line drawings of interior and rear | Sun only; find PDFs by web search |
| Wayback Machine | 1997 sun.com and sgi.com pages | Images tiny (68x161 sample). CDX gave one 503, then worked |
| computers.popcorn.cx | SS5 set incl. open case, 1200x900 | Hobbyist copyright |
| archive.irixnet.org/sgistuff | Indy front 2500x1674, boards | SGI only |
| zx.net.nz obsolyte mirror | SS5 interior 429x312 | Low resolution |
| openpa.net | HP PA-RISC B180L with peripherals | Sample was 320x240 |
| deskthority.net wiki | Sun Type 5 keyboard 4912x2094 | Keyboards and mice |
| digibarn, computinghistory.org.uk, carleton.ca | Indy 896x582, 583x375, 2560x1922 | Few angles per machine |
| iFixit API 2.0 | SGI Onyx teardown (25 steps, 2888x2166), Mac Classic | Few old machines. robots.txt shuts out Claude's crawlers but not other agents; keep to single lookups |
| Sketchfab search API | Macintosh Classic models, CC BY | Nothing for Indy or SPARCstation; downloading needs an account token (not tested) |
| vtda.org | Sun hardware manual listing | Listing only; no file fetched |
| 1000bit.it | Listing of 13,301 brochures; 200x300 thumbnail | Full-size files not tested; a second headless visit failed |

Pages that answered 200 but were not searched: hpmuseum.net, vt100.net,
minuszerodegrees.net, macintoshrepository.org, lowendmac.com, everymac.com.

## Needs a (headless) browser, no login

**Computer History Museum** — the catalogue is rendered by script. Headless
Chrome on the dev box works: 143 hits for "sparcstation", image 800x602, and the
SPARCstation 10 entry carries real dimensions and weight.
`https://www.computerhistory.org/collections/catalog/search-catalog/search/keyword%3Asparcstation/`

## Do not use, or not usable as is

| Source | Why |
|---|---|
| YouTube in bulk | See [Frames from a video](#frames-from-a-video). Single videos through the counted downloader only |
| Flickr pages by script | robots.txt shuts out unlisted agents; use Openverse |
| ManualsLib | robots.txt shuts out ClaudeBot, and `/download/` for everyone |
| archive.retro.co.za | Bot check |
| Science Museum Group, americanhistory.si.edu | 403 |
| old-computers.com | Connection reset |
| Smithsonian Open Access API | Works with `DEMO_KEY`, but 2 hits and no images in the test |
| eBay | Handled separately; the user agreement forbids automated means without eBay's permission |

YouTube videos re-uploaded to archive.org are reachable there, but the uploader
may not hold the rights. Prefer films archive.org hosts itself, such as
*Computer Chronicles* (640x480: good for context, weak for detail).

## Frames from a video

Two steps, on Jonni's M5 Mac:

1. **Download**, only with `~/kernel-hive-3d/videot/lataa.py <URL>` on the M5. It
   counts against Jonni's limit of 20 videos a day. Never download from YouTube
   on the dev box or with a bare `yt-dlp`: that skips the count.
2. **Choose frames** with `scripts/dev/video-frames.py`: a few sharp frames, all
   different, sorted by topic. It reads local files and archive.org, and
   downloads nothing else.

```sh
scripts/dev/video-frames.py scan video.mp4 --page 'https://www.youtube.com/watch?v=...'
# LOOK at sheet-*.jpg (numbered candidates); scan.json has what is said at each
scripts/dev/video-frames.py find <DIR> 'power supply' motherboard
# more numbered candidates, from where those words are said: LOOK at find-*.jpg
scripts/dev/video-frames.py pick <DIR> 119=case-front 32=case-rear:ports 49=pcb:mainboard
```

- `<DIR>` is `~/scene-v2-reference/video-frames/<id>/`, or `--out`. The tool
  refuses to write inside a git repo. Needs python 3.11+ with `numpy` and
  `opencv-python-headless`, plus `ffmpeg`.
- Topics used so far: `case-front`, `case-side`, `case-rear`, `ports`,
  `peripherals`, `pcb`, `internals`. The tool finds sharp and different frames;
  it does not know what they show. Choosing and naming is yours, by looking.
- Scan a small copy and pick from a large one of the same video with
  `pick ... --video large.mp4`; the times still apply.
- `find` needs words with times: captions next to the video (`<name>*.srt`, vtt,
  json3), or `<DIR>/transcript.srt` (also vtt, json with `segments`, or lines
  starting with a time). `audio <DIR>` writes `audio.m4a` for transcribing; the
  M5 has `~/kernel-hive-3d/litterointi/litteroi.sh`. Matching is loose, because
  speech-to-text writes "SunSpark Station". A part is often shown before or
  after it is named.
- A 16-minute 360p file scanned in 34 s on the dev box; over a minute when the box is busy.
- YouTube's terms forbid downloading and automated access without permission.
  Jonni decided on this knowing that, for single videos as private references.
  No cookies, logins or tokens: if YouTube refuses, stop and tell Jonni. On
  2026-12-22 a 2160p download was refused on the dev box (403 after 41 MB, yt-dlp
  2026.08.19) and worked on the M5 (2026.11.23).

## Commands

```sh
UA='kernel-hive-ref/1.0 (generic research client)'
# Commons: title, size, licence, URL
curl -sS -A "$UA" -G https://commons.wikimedia.org/w/api.php \
  -d 'action=query&generator=search&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url|size|extmetadata&format=json&maxlag=5' \
  --data-urlencode 'gsrsearch=SGI Indy' |
  jq -r '.error.code // empty, (.query.pages//{}|.[]|[.title,.imageinfo[0].width,.imageinfo[0].extmetadata.LicenseShortName.value,.imageinfo[0].url]|@tsv)'
# Openverse
curl -sS -A "$UA" -G https://api.openverse.org/v1/images/ -d page_size=20 \
  --data-urlencode 'q=sgi indy' | jq -r '.results[]|[.title,.license,.width,.url]|@tsv'
# archive.org: search, list an item's files, fetch one
curl -sS -G https://archive.org/advancedsearch.php -d 'fl[]=identifier&rows=20&output=json' \
  --data-urlencode 'q=title:(sun) AND title:(brochure)' | jq -r '.response.docs[].identifier'
curl -sS https://archive.org/metadata/sun-sparcstation-5-promotion-data-sheet | jq -r '.files[]|[.name,.format,.size]|@tsv'
curl -sSLO https://archive.org/download/sun-sparcstation-5-promotion-data-sheet/ss5_promo.pdf
# one frame from an archive.org film, without downloading the film
ffmpeg -ss 300 -i https://archive.org/download/episode_909/episode_909.mp4 -frames:v 1 frame.jpg
# Bitsavers: fetch the index once, then grep it
curl -sSO https://bitsavers.trailing-edge.com/pdf/IndexByDate.txt
grep -i 'sgi/brochures' IndexByDate.txt   # fetch: https://bitsavers.trailing-edge.com/pdf/<path>
# PDF: embedded photos at native resolution, or rendered pages for line art
pdfimages -all in.pdf img ; pdftoppm -r 200 -png -f 20 -l 21 in.pdf page
# iFixit
curl -sS -A "$UA" https://www.ifixit.com/api/2.0/guides/12546 | jq -r '.steps[].media.data[]?.original'
```
