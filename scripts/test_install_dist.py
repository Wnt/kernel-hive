"""lib/install-dist.sh: a deploy leaves a page that is open the files of its own build."""

import os
import subprocess
import time
from pathlib import Path

SCRIPT = Path(__file__).parent / "lib" / "install-dist.sh"
DAY = 86400


def build(at: Path, version: str) -> Path:
    (at / "assets" / "generated").mkdir(parents=True)
    (at / "index.html").write_text(version)
    (at / "sw.js").write_text(version)
    (at / "assets" / f"index-{version}.js").write_text(version)
    (at / "assets" / "guide-same0000.json").write_text("same")
    (at / "assets" / "generated" / f"icon-{version}.png").write_text(version)
    return at


def deploy(tmp: Path, version: str) -> Path:
    web = tmp / "webroot"
    (web / "boot").mkdir(parents=True, exist_ok=True)
    stage = build(tmp / f"stage-{version}", version)
    subprocess.run(["bash", str(SCRIPT), str(stage), str(web), str(tmp / "live.txt")], check=True)
    return web


def age(file: Path, days: float):
    then = time.time() - days * DAY
    os.utime(file, (then, then))


def test_the_last_builds_files_stay_and_the_page_is_the_new_one(tmp_path):
    deploy(tmp_path, "aaaaaaaa")
    web = deploy(tmp_path, "bbbbbbbb")
    assert (web / "index.html").read_text() == "bbbbbbbb"
    assert (web / "sw.js").read_text() == "bbbbbbbb"
    assert {f.name for f in (web / "assets").glob("*.*")} == {
        "index-aaaaaaaa.js",
        "index-bbbbbbbb.js",
        "guide-same0000.json",
    }
    assert [f.name for f in (web / "assets" / "generated").iterdir()] == ["icon-bbbbbbbb.png"]
    assert {f.name for f in web.iterdir()} == {"assets", "boot", "index.html", "sw.js"}


def test_a_build_long_in_use_stays_after_the_next_deploy_and_goes_a_week_later(tmp_path):
    web = deploy(tmp_path, "aaaaaaaa")
    first = web / "assets" / "index-aaaaaaaa.js"
    age(first, 30)
    deploy(tmp_path, "bbbbbbbb")
    assert first.exists()
    age(first, 6)
    deploy(tmp_path, "cccccccc")
    assert first.exists()
    age(first, 8)
    deploy(tmp_path, "dddddddd")
    assert not first.exists()
    assert (web / "assets" / "index-cccccccc.js").exists()


def test_the_first_deploy_of_this_kind_keeps_what_it_finds(tmp_path):
    web = tmp_path / "webroot"
    build(web, "aaaaaaaa")
    age(web / "assets" / "index-aaaaaaaa.js", 30)
    deploy(tmp_path, "bbbbbbbb")
    assert (web / "assets" / "index-aaaaaaaa.js").exists()
