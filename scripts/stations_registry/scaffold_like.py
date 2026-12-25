"""The `stations-registry.py new <id> --like <sibling>` path.

Split out of scaffold.py (2026-09-09) when the file pushed past the file-size
hard cap. scaffold.py keeps the bare-template `new` path and the helpers both
paths share (`scaffold_template`, `placeholder_hero`, `_reserve_slot`); this
module owns everything specific to scaffolding a station as a rewritten deep
copy of a proven sibling.
"""

from __future__ import annotations

import json
import os
import re
from collections import OrderedDict
from datetime import date
from pathlib import Path
from typing import Any

from .constants import POSTERS, REPO, TILES
from .generate import atomic_write, cmd_generate
from .loading import RegistryError, load
from .scaffold import _reserve_slot, placeholder_hero, scaffold_template
from .validate_isolation import isolate, isolate_fixture

_LIKE_REWRITE_PATTERNS = [
    # `(?![a-z0-9])`, not a trailing slash: `operator.labctl.dir` is the bare station
    # dir with nothing after the id, and a slash-anchored pattern left it pointing at
    # the sibling (slackware's station-up, 2026-09-03).
    (r"/data/vms/streamhost/stations/{sib}(?![a-z0-9])", "/data/vms/streamhost/stations/{new}"),
    (r"stations/{sib}/", "stations/{new}/"),
    # A host-native sibling's fixture points at its own asset tree and at a
    # binary NAMED after its MAME subtarget (assets/apple2e/mame-native/apple2e);
    # without these the scaffolded fixture ran the SIBLING's binary, ROMs and
    # disk image (apple2gs --like apple2e, 2026-09-13).
    (r"assets/{sib}/", "assets/{new}/"),
    (r"mame-native/{sib}(?![a-z0-9])", "mame-native/{new}"),
    # A sibling's station-local aux file is often NAMED after the sibling
    # (apple2e/apple2e.keymap). The directory pattern above rewrites only the
    # dir, so the row kept pointing at ".../apple2gs/apple2e.keymap" and the
    # scaffold failed its own validate (apple2gs --like apple2e, 2026-09-13).
    (r"(?<=/){sib}\.(keymap|env|ini|cfg)\b", "{new}.\\1"),
    (r"kh-emu-run {sib} --", "kh-emu-run {new} --"),
    (r"-name streamhost-{sib}", "-name streamhost-{new}"),
    (r"\$T/{sib}/", "$T/{new}/"),
    (r"guests/{sib}\.md", "guests/{new}.md"),
    (r"guest/{sib}\b", "guest/{new}"),
    (r"{sib}-current", "{new}-current"),
    (r"{sib}_cmd\b", "{new}_cmd"),  # SH_X11_CMD_FILE of x11-runtime siblings
]


def _rewrite_like_text(text: str, sib: str, new_id: str) -> str:
    esc = re.escape(sib)
    for pattern, replacement in _LIKE_REWRITE_PATTERNS:
        text = re.sub(pattern.format(sib=esc), replacement.format(new=new_id), text)
    # Any JSON string that is EXACTLY the sibling id (id, stationDir, museum.id,
    # operator.actionMap.key, build.rows[].value.key, runtime.stationEnv.SH_STATION, ...)
    text = re.sub(rf'"{esc}"', f'"{new_id}"', text)
    return text


def _next_order(rows: list[dict], *path: str) -> int:
    """max(existing values at this dotted render/runtime path) + 1, over ALL rows."""
    best = 0
    for row in rows:
        node: Any = row
        for key in path:
            if not isinstance(node, dict) or key not in node:
                node = None
                break
            node = node[key]
        if isinstance(node, int) and not isinstance(node, bool):
            best = max(best, node)
    return best + 1


def cmd_new_like(os_id: str, sib_id: str, slot_arg: str, production: bool) -> int:
    """Scaffold a new station as a rewritten deep copy of a proven sibling's
    registry row, launcher and env fixture, instead of the bare Tier N template
    the coordinator otherwise hand-edits field by field."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", os_id):
        raise RegistryError("new id must match [a-z0-9][a-z0-9-]*")
    globals_doc, rows = load()
    if any(row["id"] == os_id for row in rows):
        raise RegistryError(f"tile {os_id!r} already exists")
    sib = next((row for row in rows if row["id"] == sib_id), None)
    if sib is None:
        raise RegistryError(f"--like sibling {sib_id!r} not found in the registry")

    slot, udp_port = _reserve_slot(globals_doc, rows, slot_arg)

    sib_clean = {k: v for k, v in sib.items() if not str(k).startswith("_")}
    text = json.dumps(sib_clean, indent=2, ensure_ascii=False)
    text = _rewrite_like_text(text, sib_id, os_id)
    row: dict = json.loads(text)

    row["era_year"] = date.today().year
    row.setdefault("stream", {})["experimentSlot"] = sib.get("stream", {}).get("experimentSlot")
    if row["stream"].get("experimentSlot") is None:
        row["stream"].pop("experimentSlot", None)
    row["stream"]["slot"] = slot
    row["stream"]["udpPort"] = udp_port
    row["stream"].pop("legacyPortException", None)
    row["lifecycle"] = "production" if production else "candidate"
    row["enabled"] = bool(production)

    render = row.setdefault("render", {})
    for path in (
        ("signalOrder",),
        ("stationsManifestOrder",),
        ("bindingOrder",),
        ("goldenOrder",),
        ("actionMapOrder",),
        ("mockManifestOrder",),
    ):
        if path[0] in render:
            render[path[0]] = _next_order(rows, "render", *path)
    render["stationsManifestPrelude"] = (
        f"\n# {os_id} (VMID {row.get('runtime', {}).get('vmidLabel', slot)}) — TODO one line; "
        f"scaffolded from {sib_id}.\n"
    )
    render["bindingPrelude"] = ""

    runtime = row.get("runtime", {})
    # load() merges the fixture's keys into runtime.stationEnv for every row it
    # returns, so `sib`'s copy already carries them. Strip those back out before
    # writing, or the fresh load of the new row's own fixture double-defines them.
    fixture_owned = set(sib.get("_fixtureEnv", {}))
    if fixture_owned and "stationEnv" in runtime:
        runtime["stationEnv"] = {k: v for k, v in runtime["stationEnv"].items() if k not in fixture_owned}
    if "bringUpOrder" in runtime:
        runtime["bringUpOrder"] = _next_order(rows, "runtime", "bringUpOrder")
    if "vmidLabel" in runtime:
        runtime["vmidLabel"] = slot
    station_env = runtime.get("stationEnv", {})
    if "SH_PORT" in station_env:
        station_env["SH_PORT"] = str(udp_port)
    if "udp_port" in row.get("operator", {}).get("labctl", {}):
        row["operator"]["labctl"]["udp_port"] = udp_port  # labctl declares it (a1000 landing, 2026-09-09)
    qemu = runtime.get("qemu", {})
    emit_args = qemu.get("emitArgs", [])
    for i, _arg in enumerate(emit_args):
        if i == 0:
            continue
        if emit_args[i - 1] == "--tile":
            emit_args[i] = os_id
        elif emit_args[i - 1] == "--vmid":
            emit_args[i] = str(slot)
        elif emit_args[i - 1] == "--udp":
            emit_args[i] = str(udp_port)
    qemu["deviceSetId"] = f"{os_id}-current"
    x11_args = runtime.get("x11", {}).get("emitArgs", [])
    for i in range(1, len(x11_args)):
        if x11_args[i - 1] == "--tile":
            x11_args[i] = os_id
        elif x11_args[i - 1] == "--udp":
            x11_args[i] = str(udp_port)

    if "reset" in row:
        row["reset"]["stationDir"] = os_id

    # A retronet block is a LEDGER entry, not a shape to copy: address, MAC, ICQ
    # persona and roster row are all unique per station, so an inherited block
    # collides with the sibling on its first validate ("address is already taken
    # by <sibling>") and claims an icq plane no roster row backs. The station
    # joins the bridge later, through scripts/retronet/rn-onboard.sh, which is
    # what writes this block from the allocation it actually holds.
    row.pop("retronet", None)
    # The type-in editor's opt-in names the sibling's BASIC dialect and case rule
    # (facts about ITS interpreter) and its examples folder is keyed by the
    # sibling's id. A new machine opts in once its own typing is proven.
    row.pop("typeIn", None)

    # build.rows[].value.key was already rewritten by the exact-string pass above.
    if row.get("build", {}).get("rows"):
        order = (
            max(
                (item["order"] for r in rows for item in r.get("build", {}).get("rows", [])),
                default=0,
            )
            + 1
        )
        first_row = row["build"]["rows"][0]
        first_row["order"] = order
        first_row.pop("defaultOrder", None)

    for field in (
        ("museum", "displayName"),
        ("museum", "blurb"),
        ("museum", "notes"),
        ("museum", "lineage"),
        ("spa", "eraLabel"),
    ):
        node = row
        for k in field[:-1]:
            node = node.get(k, {})
        leaf = field[-1]
        if leaf in node and isinstance(node[leaf], str):
            node[leaf] = f"TODO({sib_id}): " + node[leaf]

    row["notes"] = [f"scaffolded from {sib_id} on {date.today().isoformat()}; TODO: media, museum, spa"]

    registry_path = TILES / f"{os_id}.json"
    # A sibling may share a family guest doc (win98se -> docs/guests/win9x.md);
    # the new station always gets its own stub, never the shared file.
    row["guestDoc"] = f"docs/guests/{os_id}.md"
    guest_path = REPO / row["guestDoc"]
    coldboot_path = REPO / "scripts/coldboot" / f"{os_id}-bootrec-arm.sh"
    poster_path = POSTERS / f"{os_id}.md"
    hero_path = REPO / "spa/public/posters" / os_id / "desktop.webp"
    builder_path = REPO / "scripts/build-guests/tiles" / f"{os_id}.sh"
    station_dir = REPO / "streamhost/stations" / os_id
    sib_launcher_rel = sib.get("runtime", {}).get("x11", {}).get("launcher", "")
    sib_launcher = Path(sib_launcher_rel).name or "qemu-streamhost.sh"
    fixture_path = station_dir / "station.env.fixture"
    sib_dir = REPO / "streamhost/stations" / sib_id
    # A host-native sibling (mame-native, fsuae-native, vice-native) names a
    # launcher SHARED under streamhost/stations/<engine>/ rather than one of
    # its own; the new station keeps pointing at that shared file (the
    # emitter installs it via --x11-runtime-file), so there is nothing to
    # copy — the domainos wave (2026-09-09) hit "sibling 'samcoupe' is
    # missing streamhost/stations/samcoupe/x11-runtime.sh" here.
    shared_launcher = (
        bool(sib_launcher_rel) and not (sib_dir / sib_launcher).is_file() and (REPO / sib_launcher_rel).is_file()
    )
    launcher_path = None if shared_launcher else station_dir / sib_launcher

    # A sibling may carry station-local debug tooling (golden-bake.sh, qmp.py,
    # shot.sh, sk.py — win98se has all four) referenced by runtime.qemu.auxFiles.
    # The row's text was already rewritten sib->os_id (including these paths),
    # so validate expects them under the NEW station dir; without copying them
    # here the scaffold writes a row that fails its own validate on the first
    # run (win98se --like magiccap, 2026-09-13).
    # Both runtimes carry an auxFiles list and validate checks BOTH (a
    # host-native x11-runtime station like apple2e keeps its keymap under
    # runtime.x11.auxFiles, not runtime.qemu's) — reading only the qemu list
    # copied nothing and the scaffold failed its own validate (apple2gs
    # --like apple2e, 2026-09-13).
    def _aux_of(node: dict) -> list[str]:
        runtime_node = node.get("runtime", {})
        return list(runtime_node.get("qemu", {}).get("auxFiles", []) or []) + list(
            runtime_node.get("x11", {}).get("auxFiles", []) or []
        )

    sib_aux_all = _aux_of(sib)
    new_aux_all = _aux_of(row)
    # An aux file outside the sibling's own station dir that exists in the repo
    # is SHARED by the engine's stations (vice-native/us-layout.keysyms), like
    # the shared launcher above: the new row keeps naming it and nothing is
    # copied. c64basic --like c64 (2026-10-04) hit "sibling 'c64' is missing
    # streamhost/stations/c64/us-layout.keysyms" here.
    sib_own_prefix = f"streamhost/stations/{sib_id}/"
    keep = [i for i, p in enumerate(sib_aux_all) if p.startswith(sib_own_prefix) or not (REPO / p).is_file()]
    sib_aux_rel = [sib_aux_all[i] for i in keep]
    # SOURCE basenames come from the sibling; DESTINATION basenames come from the
    # REWRITTEN row, because an aux file named after the sibling is renamed by
    # _rewrite_like_text (apple2e.keymap -> apple2gs.keymap).
    new_aux_rel = [new_aux_all[i] for i in keep] if len(new_aux_all) == len(sib_aux_all) else new_aux_all
    aux_names = [Path(p).name for p in sib_aux_rel]
    same_shape = len(new_aux_rel) == len(sib_aux_rel)
    aux_dest_names = [Path(p).name for p in new_aux_rel] if same_shape else list(aux_names)
    aux_paths = [station_dir / name for name in aux_dest_names]
    like_paths = tuple(
        p
        for p in (
            registry_path,
            guest_path,
            coldboot_path,
            poster_path,
            hero_path,
            builder_path,
            launcher_path,
            fixture_path,
            *aux_paths,
        )
        if p is not None
    )
    for path in like_paths:
        if path.exists():
            raise RegistryError(f"refusing to overwrite existing {path.relative_to(REPO)}")
    for src in (
        ([] if shared_launcher else [sib_dir / sib_launcher])
        + [sib_dir / "station.env.fixture"]
        + [sib_dir / name for name in aux_names]
    ):
        if not src.is_file():
            raise RegistryError(f"sibling {sib_id!r} is missing {src.relative_to(REPO)}")

    values = {
        "OS_ID": os_id,
        "TILE_DIR": os_id,
        "TIER": "1",
        "SLOT": str(slot),
        "UDP_PORT": str(udp_port),
        "ARCHETYPE": row.get("spa", {}).get("archetypeId", ""),
    }
    launcher_text = "" if shared_launcher else _rewrite_like_text((sib_dir / sib_launcher).read_text(), sib_id, os_id)
    launcher_text = isolate(row, launcher_text)  # also from a sibling that is not on the runner yet
    fixture_text = _rewrite_like_text((sib_dir / "station.env.fixture").read_text(), sib_id, os_id)
    fixture_text = isolate_fixture(row, fixture_text)
    scaffold_files: OrderedDict[Path, bytes] = OrderedDict(
        [
            (registry_path, (json.dumps(row, indent=2, ensure_ascii=False) + "\n").encode()),
            (builder_path, scaffold_template("new-os-builder-tier1.sh.in", values)),
            (guest_path, scaffold_template("new-os-guest.md.in", values)),
            (coldboot_path, scaffold_template("new-os-coldboot-arm.sh.in", values)),
            (poster_path, scaffold_template("new-os-poster.md.in", values)),
            (hero_path, placeholder_hero(os_id)),
            (fixture_path, fixture_text.encode()),
        ]
    )
    if launcher_path is not None:
        scaffold_files[launcher_path] = launcher_text.encode()
    for aux_path, name in zip(aux_paths, aux_names):
        if aux_path in scaffold_files:  # an aux list may name the fixture written above
            continue
        aux_text = _rewrite_like_text((sib_dir / name).read_text(), sib_id, os_id)
        scaffold_files[aux_path] = aux_text.encode()
    try:
        for path, data in scaffold_files.items():
            atomic_write(path, data)
        os.chmod(builder_path, 0o755)
        if launcher_path is not None:
            os.chmod(launcher_path, 0o755)
        for aux_path, name in zip(aux_paths, aux_names):
            if name.endswith(".sh"):
                os.chmod(aux_path, 0o755)
        cmd_generate()
    except Exception:
        for path in scaffold_files:
            path.unlink(missing_ok=True)
        print(f"  rolled back the {os_id} scaffold")
        raise
    print(f"scaffolded {os_id} --like {sib_id}: slot={slot} udp={udp_port} production={production}")
    for path in scaffold_files:
        print(f"  {path.relative_to(REPO)}")
    print("candidate carries TODO-tagged sibling prose; run `stations-registry.py validate` after edits")
    return 0
