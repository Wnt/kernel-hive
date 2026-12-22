#!/usr/bin/env python3
"""Find the best reference frames in a video: sharp, still, all different.

  video-frames.py scan <file|archive.org URL>     candidates + contact sheets
  video-frames.py audio <DIR>                     audio.m4a, to transcribe elsewhere
  video-frames.py find <DIR> "power supply" ...   more candidates, by what is said
  video-frames.py pick <DIR> 12=case-front 40=pcb:main-board ...   full-res frames

scan cuts the video into shots, takes the sharpest and
stillest frame of each, drops look-alikes, and writes numbered contact sheets.
LOOK at the sheets, then pick by number with a topic (topic or topic:note).
find reads the site's captions, or <DIR>/transcript.* (srt, vtt, json, or lines that
start with a time) made from audio.m4a by any speech-to-text tool. It matches
loosely, since such tools misspell model names, and adds a numbered sheet.
pick takes the sharpest frame near each time from the scanned file, or from a larger
copy given with --video FILE, and writes <topic>/*.jpg, SOURCES.md and picked.jpg.

It downloads nothing except from archive.org. Other videos are fetched one at a
time by the counted downloader named in
docs/lab/research/webgl-gallery-scene/REFERENCE-SOURCES.md, then scanned as files.
Private modelling reference only; output must stay outside any git repo.

This one file runs anywhere, macOS too. Needs python 3.11+ with numpy and
opencv-python-headless, plus ffmpeg and ffprobe on PATH.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

import cv2
import numpy as np

ROOT = Path.home() / "scene-v2-reference" / "video-frames"
VIDEO_EXT = (".mp4", ".mkv", ".webm", ".ogv", ".mpg", ".mpeg", ".avi", ".mov", ".m4v")
CAPTIONS = (".json3", ".vtt", ".srt")
THUMB_W = 426
# Tiny pictures: OpenCV and ffmpeg default to every core and mostly spin.
cv2.setNumThreads(1)


def run(cmd: list[str]) -> None:
    if subprocess.run(["nice", "-n", "19", *cmd], check=False).returncode:
        sys.exit(f"FAILED: {' '.join(cmd[:3])} ... ")


def stamp(t: float) -> str:
    return f"{int(t) // 60:02d}:{t % 60:04.1f}"


def archive_file(url: str) -> dict | None:
    """Resolve an archive.org item or file URL to its files; None for other hosts."""
    u = urllib.parse.urlparse(url)
    if u.hostname not in ("archive.org", "www.archive.org"):
        return None
    parts = u.path.strip("/").split("/")
    if len(parts) < 2 or parts[0] not in ("details", "download"):
        sys.exit("archive.org: give a /details/<item> or /download/<item>/<file> URL")
    item = parts[1]
    with urllib.request.urlopen(f"https://archive.org/metadata/{item}", timeout=60) as r:
        meta = json.load(r)
    files = [f for f in meta.get("files", []) if f["name"].lower().endswith(VIDEO_EXT)]
    if len(parts) > 2:
        want = urllib.parse.unquote("/".join(parts[2:]))
        files = [f for f in files if f["name"] == want]
    if not files:
        sys.exit(f"archive.org: no video file in {item}")
    files.sort(key=lambda f: int(f.get("size", 0)))
    # 64kb derivatives are mush; MPEG/Ogg have no index, so remote seeks crawl.
    small = [f for f in files if "_64kb" not in f["name"]] or files
    large = [f for f in files if f["name"].lower().endswith((".mp4", ".m4v", ".mkv", ".webm", ".mov"))] or files
    base = f"https://archive.org/download/{item}/"
    m = meta.get("metadata", {})
    return {
        "id": item,
        "title": m.get("title", item),
        "author": m.get("creator", "unknown"),
        "license": m.get("licenseurl") or "not stated",
        "small": base + urllib.parse.quote(small[0]["name"]),
        "large": base + urllib.parse.quote(large[-1]["name"]),
    }


def fetch_small(src: str, out: Path | None, page: str | None) -> tuple[Path, dict]:
    f = Path(src)
    if f.is_file():
        # Facts written next to the file by the downloader (yt-dlp --write-info-json).
        side = f.with_suffix(".info.json")
        meta = json.loads(side.read_text()) if side.is_file() else {}
        info = {"id": meta.get("id") or f.stem, "title": meta.get("title") or f.name}
        info["author"] = meta.get("uploader") or "unknown"
        info["license"] = meta.get("license") or "not stated: assume all rights reserved"
        info["source"] = page or meta.get("webpage_url") or str(f.resolve())
        info |= {"small": str(f.resolve()), "large": str(f.resolve())}
    else:
        info = archive_file(src)
        if not info:
            sys.exit("only files and archive.org are read here; download other videos first (see the docs)")
        info["source"] = src
    d = out or ROOT / re.sub(r"[^\w.-]", "_", info["id"])
    guard(d)
    return d, info


def guard(d: Path) -> None:
    if any((p / ".git").exists() for p in [d.resolve(), *d.resolve().parents]):
        sys.exit("refusing to write frames inside a git repo (they are copyrighted)")
    d.mkdir(parents=True, exist_ok=True)


def seconds(clock: str) -> float:
    t = 0.0
    for part in clock.replace(",", ".").split(":"):
        t = t * 60 + float(part)
    return t


def transcript(d: Path, video: str) -> list[tuple[float, str]]:
    """(start second, text) lines, from transcript.*, else captions lying next to the video."""
    own = sorted(d.glob("transcript.*"))
    v = Path(video)
    if not own and v.is_file():
        own = sorted(p for p in v.parent.glob("*") if p.name.startswith(v.stem + ".") and p.suffix in CAPTIONS)
    if not own:
        return []
    f = own[0]
    raw = f.read_text(errors="replace")
    rows: list[tuple[float, str]] = []
    if f.suffix in (".json", ".json3"):
        doc = json.loads(raw)
        if isinstance(doc, dict) and "events" in doc:
            for e in doc["events"]:
                rows.append((e["tStartMs"] / 1000, "".join(x.get("utf8", "") for x in e.get("segs", []))))
        else:
            segs = doc if isinstance(doc, list) else doc.get("segments") or doc.get("sentences") or []
            rows = [(float(x["start"]), x["text"]) for x in segs]
    else:
        clock = r"(?:\d+:)?\d+:\d\d(?:[.,]\d+)?"
        for line in raw.splitlines():
            m = re.match(rf"\W*({clock})(?:\s*(?:-->|-|–)\s*{clock})?\W*(.*)", line)
            if m:
                rows.append((seconds(m[1]), m[2]))
            elif rows and line.strip() and not line.strip().isdigit():
                rows[-1] = (rows[-1][0], f"{rows[-1][1]} {line}")
    return [(t, " ".join(x.split())) for t, x in rows if x.strip()]


def hits(said: list[tuple[float, str]], phrase: str) -> list[float]:
    """Times the phrase is said, spelling and word breaks forgiven, 8 s apart at least."""
    want = re.sub(r"[\W_]", "", phrase.lower())
    text, times = "", []
    for t, line in said:
        flat = re.sub(r"[\W_]", "", line.lower())
        text += flat
        times += [t] * len(flat)
    out: list[float] = []
    n = len(want)
    for i in range(max(0, len(text) - n + 1)):
        if out and times[i] - out[-1] < 8:
            continue
        chunk = text[i : i + n]
        if chunk == want or (n >= 8 and SequenceMatcher(None, chunk, want, autojunk=False).ratio() >= 0.85):
            out.append(times[i])
    return out


def frames_of(path: str, fps: float, start: float = 0, length: float = 0) -> Iterator[np.ndarray]:
    """Small BGR frames, one at a time (an hour of them does not fit in memory)."""
    probe = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-of", "json"]
    probe += ["-show_entries", "stream=width,height,sample_aspect_ratio", path]
    s = json.loads(subprocess.check_output(probe))["streams"][0]
    sar = [int(x) for x in (s.get("sample_aspect_ratio") or "1:1").split(":")]
    aspect = s["width"] / s["height"] * (sar[0] / sar[1] if all(sar) else 1)
    h = int(round(THUMB_W / aspect / 2)) * 2
    cmd = [
        "nice",
        "-n",
        "19",
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "2",
        "-filter_threads",
        "1",
        "-ss",
        str(start),
        "-i",
        path,
    ]
    cmd += ["-t", str(length)] if length else []
    cmd += ["-vf", f"fps={fps},scale={THUMB_W}:{h}", "-an", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
    size = h * THUMB_W * 3
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as p:
        while len(raw := p.stdout.read(size)) == size:
            yield np.frombuffer(raw, np.uint8).reshape(h, THUMB_W, 3)
    if p.returncode:
        sys.exit(f"ffmpeg could not read {path}")


def features(frames: Iterable[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[bytes]]:
    """Per frame: sharpness, look (a normalised tiny colour picture), motion, thumbnail."""
    sharp, look, thumbs = [], [], []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        # Median over tiles, so one line of overlay text does not win.
        lap = cv2.Laplacian(g, cv2.CV_32F) ** 2
        tiles = cv2.resize(lap, (8, 6), interpolation=cv2.INTER_AREA)
        flat = g.std() < 12 or not 18 < g.mean() < 245
        sharp.append(0.0 if flat else float(np.median(tiles)) / (float(g.std()) + 10))
        t = cv2.resize(f, (16, 9), interpolation=cv2.INTER_AREA).astype(np.float32)
        look.append((t - t.mean()).ravel() / (t.std() + 8))
        thumbs.append(cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes())
    if len(look) < 2:
        sys.exit("no video frames decoded")
    lk = np.array(look)
    step = np.abs(np.diff(lk, axis=0)).mean(axis=1)
    pad = np.concatenate([[0], step, [0]])
    return np.array(sharp), lk, np.maximum(pad[:-1], pad[1:]), thumbs


def choose(sharp: np.ndarray, look: np.ndarray, motion: np.ndarray, fps: float, most: int) -> list[int]:
    """Best frame of each shot, look-alikes dropped, in time order."""
    cuts = [0] + [i + 1 for i in range(len(look) - 1) if np.abs(look[i + 1] - look[i]).mean() > 0.45]
    cuts.append(len(look))
    score = sharp * np.exp(-4 * motion)
    best = []
    span = max(1, int(4 * fps))  # a long pan yields one candidate per 4 s
    for a, b in zip(cuts, cuts[1:], strict=False):
        n = max(1, round((b - a) / span))
        for w in np.array_split(np.arange(a, b), n):
            i = int(w[np.argmax(score[w])])
            if sharp[i] > 0:
                best.append(i)
    kept: list[int] = []
    for i in sorted(best, key=lambda i: -score[i]):
        if all(np.abs(look[i] - look[k]).mean() > 0.30 for k in kept):
            kept.append(i)
    if len(kept) > most:  # keep coverage: the best of each equal slice of time
        kept.sort()
        kept = [int(max(s, key=lambda i: score[i])) for s in np.array_split(kept, most)]
    return sorted(kept)


def sheet(cells: list[tuple[np.ndarray, str]], path: Path, cols: int) -> None:
    w = 380
    h = max(int(c.shape[0] * w / c.shape[1]) for c, _ in cells) + 24
    page = np.full((h * -(-len(cells) // cols), w * cols, 3), 20, np.uint8)
    for n, (img, label) in enumerate(cells):
        y, x = n // cols * h, n % cols * w
        t = cv2.resize(img, (w - 4, int(img.shape[0] * w / img.shape[1])), interpolation=cv2.INTER_AREA)
        page[y + 22 : y + 22 + min(t.shape[0], h - 22), x : x + w - 4] = t[: h - 22]
        cv2.putText(page, label, (x + 4, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (90, 230, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(path), page, [cv2.IMWRITE_JPEG_QUALITY, 85])


def unpack(jpg: bytes) -> np.ndarray:
    return cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)


def around(said: list[tuple[float, str]], t: float) -> str:
    return " ".join(x for ts, x in said if t - 6 <= ts <= t + 3)


def scan(a: argparse.Namespace) -> None:
    d, info = fetch_small(a.source, a.out, a.page)
    sharp, look, motion, thumbs = features(frames_of(info["small"], a.fps))
    ids = choose(sharp, look, motion, a.fps, a.max)
    imgs = [unpack(thumbs[i]) for i in ids]
    said = transcript(d, info["small"])
    cand = [
        {"n": n, "t": round(i / a.fps, 2), "sharp": round(float(sharp[i]), 2), "said": around(said, i / a.fps)}
        for n, i in enumerate(ids, 1)
    ]
    for old in [*d.glob("sheet-*.jpg"), *d.glob("find-*.jpg")]:
        old.unlink()
    per = 30
    cells = [(im, f"#{c['n']}  {stamp(c['t'])}") for im, c in zip(imgs, cand, strict=True)]
    for p in range(0, len(cells), per):
        sheet(cells[p : p + per], d / f"sheet-{p // per + 1:02d}.jpg", 5)
    np.save(d / "scan.npy", np.array([tiny(im) for im in imgs]))
    (d / "scan.json").write_text(json.dumps({"info": info, "candidates": cand}, indent=1))
    print(f"{info['title']} | {info['author']} | {len(thumbs) / a.fps:.0f} s | {len(cand)} candidates")
    for s in sorted(d.glob("sheet-*.jpg")):
        print(s)
    print(f"{d}/scan.json  (time, sharpness and what is being said, per candidate)")


def load(d: Path) -> dict:
    if not (d / "scan.json").is_file():
        sys.exit(f"{d} has no scan.json: run scan first, and give its output directory")
    return json.loads((d / "scan.json").read_text())


def find(a: argparse.Namespace) -> None:
    d = a.dir.resolve()
    doc = load(d)
    said, cand = transcript(d, doc["info"]["small"]), doc["candidates"]
    if not said:
        sys.exit(f"no captions and no {d}/transcript.*: run audio, transcribe it, put the result there")
    seen, cells = list(np.load(d / "scan.npy")), []
    for phrase in a.phrases:
        times = hits(said, phrase)
        print(f"{phrase}: " + (", ".join(stamp(t) for t in times) or "not said"))
        for t in times[: a.max]:
            start = max(0.0, t - 2)
            sharp, look, motion, thumbs = features(frames_of(doc["info"]["small"], 4, start, 12))
            for i in choose(sharp, look, motion, 4, 4):
                im, at = unpack(thumbs[i]), start + i / 4
                row = {"n": len(cand) + 1, "t": round(at, 2), "sharp": round(float(sharp[i]), 2)}
                cand.append(row | {"said": around(said, at), "phrase": phrase})
                seen.append(tiny(im))
                cells.append((im, f"#{row['n']}  {stamp(at)}  {phrase}"))
    if not cells:
        return
    out = d / f"find-{len(list(d.glob('find-*.jpg'))) + 1:02d}.jpg"
    sheet(cells, out, 4)
    np.save(d / "scan.npy", np.array(seen))
    (d / "scan.json").write_text(json.dumps(doc, indent=1))
    print(out)


def audio(a: argparse.Namespace) -> None:
    d = a.dir.resolve()
    info = load(d)["info"]
    probe = ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0"]
    src = info["small"]
    if not subprocess.check_output([*probe, src]).strip():
        sys.exit(f"{src} has no sound track")
    out = d / "audio.m4a"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", str(out)])
    print(f"{out}\ntranscribe it and save the timed text as {d}/transcript.<srt|vtt|json|txt>")


def tiny(im: np.ndarray) -> np.ndarray:
    return cv2.resize(im, (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32)


def grab(video: str, t: float, seen: np.ndarray, out: Path, window: float) -> np.ndarray:
    """Write the frame seen on the sheet, or a clearly sharper one of the same view."""
    start = max(0.0, t - window)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        cmd = ["ffmpeg", "-v", "error", "-threads", "4", "-filter_threads", "1", "-ss", f"{start:.2f}", "-i", video]
        cmd += ["-t", f"{2 * window + 0.05:.2f}", "-vf", "fps=10,scale=iw*sar:ih,setsar=1"]
        run([*cmd, f"{tmp}/%03d.bmp"])
        imgs = [cv2.imread(str(p)) for p in sorted(Path(tmp).glob("*.bmp"))]
    if not imgs:
        sys.exit(f"no frame at {stamp(t)}")
    off = [float(np.abs(tiny(im) - seen).mean()) for im in imgs]
    mid = int(np.argmin(off))
    sharp = [float(cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_32F).var()) for im in imgs]
    # Same view only: a cut or a hand moving in must not win on sharpness.
    same = [i for i in range(len(imgs)) if off[i] < off[mid] + 2]
    best = max(same, key=lambda i: sharp[i])
    if sharp[best] < 1.15 * sharp[mid]:
        best = mid
    cv2.imwrite(str(out), imgs[best], [cv2.IMWRITE_JPEG_QUALITY, 93])
    return imgs[best]


def pick(a: argparse.Namespace) -> None:
    d = a.dir.resolve()
    guard(d)
    doc = load(d)
    info, cand = doc["info"], {c["n"]: c for c in doc["candidates"]}
    seen = np.load(d / "scan.npy")
    want = []
    for p in a.picks:
        m = re.fullmatch(r"(\d+)=([a-z0-9-]+)(?::([\w-]+))?", p)
        if not m or int(m[1]) not in cand:
            sys.exit(f"bad pick {p!r}: use <number>=<topic>[:note], number from the sheets")
        want.append((cand[int(m[1])], m[2], m[3] or ""))
    video = str(a.video or info["large"])
    rows, cells, jobs = [], [], []
    for c, topic, note in sorted(want, key=lambda w: (w[1], w[0]["t"])):
        (d / topic).mkdir(exist_ok=True)
        name = f"{topic}/{stamp(c['t']).replace(':', 'm')}s{'-' + note if note else ''}.jpg"
        jobs.append((c, topic, note, name))
    with ThreadPoolExecutor(3) as pool:
        imgs = list(pool.map(lambda j: grab(video, j[0]["t"], seen[j[0]["n"] - 1], d / j[3], a.window), jobs))
    for (c, topic, note, name), img in zip(jobs, imgs, strict=True):
        cells.append((img, f"{topic} {note} {stamp(c['t'])}"))
        rows.append(f"| {name} | {stamp(c['t'])} | {img.shape[1]}x{img.shape[0]} |")
    sheet(cells, d / "picked.jpg", 4)
    head = [f"# {info['title']}", "", f"- Source: {info['source']}", f"- Author: {info['author']}"]
    head += [f"- Licence: {info['license']}", "- Private modelling reference. Never commit or publish.", ""]
    (d / "SOURCES.md").write_text("\n".join([*head, "| File | Time | Size |", "|---|---|---|", *rows, ""]))
    print(f"{len(rows)} frames -> {d}\n{d}/picked.jpg")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    s = sub.add_parser("scan")
    s.add_argument("source")
    s.add_argument("--out", type=Path)
    s.add_argument("--page", help="web page a local file came from, for SOURCES.md")
    s.add_argument("--fps", type=float, default=4, help="frames looked at per second")
    s.add_argument("--max", type=int, default=120, help="most candidates")
    s.set_defaults(fn=scan)
    f = sub.add_parser("find")
    f.add_argument("dir", type=Path)
    f.add_argument("phrases", nargs="+")
    f.add_argument("--max", type=int, default=4, help="most places per phrase")
    f.set_defaults(fn=find)
    u = sub.add_parser("audio")
    u.add_argument("dir", type=Path)
    u.set_defaults(fn=audio)
    p = sub.add_parser("pick")
    p.add_argument("dir", type=Path)
    p.add_argument("picks", nargs="+")
    p.add_argument("--video", type=Path, help="take the frames from this larger copy")
    p.add_argument("--window", type=float, default=0.4, help="seconds searched around each time")
    p.set_defaults(fn=pick)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
