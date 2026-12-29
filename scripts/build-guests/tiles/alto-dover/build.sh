#!/usr/bin/env bash
# Sourced by ../alto.sh: builds ContrAlto and the print server on the host, and prepares the packs.
# shellcheck disable=SC2154 # the paths, the pins and log/die are alto.sh's

# No compiler server: it would outlive this script and keep every lock the caller holds.
publish() {
  env DOTNET_ROOT="$SDK" HOME="$WORK" DOTNET_CLI_TELEMETRY_OPTOUT=1 \
    DOTNET_NOLOGO=1 PATH="$SDK:$PATH" DOTNET_CLI_USE_MSBUILD_SERVER=0 \
    dotnet publish "$SRC/$1/$1.csproj" -c Release -r linux-x64 -m:2 \
    -nodeReuse:false -p:UseSharedCompilation=false \
    --self-contained true -o "$2" >"$WORK/publish.log" 2>&1 ||
    {
      tail -30 "$WORK/publish.log" >&2
      die "dotnet publish of $1 failed"
    }
}

build_contralto() {
  mkdir -p "$WORK"
  if [ ! -x "$SDK/dotnet" ]; then
    log "installing the pinned .NET 8 SDK into $SDK (build-time only)"
    curl -fSL -o "$WORK/dotnet-install.sh" https://dot.net/v1/dotnet-install.sh
    bash "$WORK/dotnet-install.sh" --channel 8.0 --install-dir "$SDK" >/dev/null
  fi
  [ -x "$SDK/dotnet" ] || die "the .NET 8 SDK did not install into $SDK"

  if [ ! -d "$SRC/.git" ]; then
    log "cloning ContrAlto 2"
    rm -rf "$SRC"
    git clone -q "$C2_REPO" "$SRC"
  fi
  git -C "$SRC" fetch -q --all 2>/dev/null || true
  git -C "$SRC" checkout -q -f "$C2_COMMIT"
  git -C "$SRC" clean -qfd
  [ "$(git -C "$SRC" rev-parse HEAD)" = "$C2_COMMIT" ] ||
    die "the ContrAlto pin did not check out"

  local name
  for name in contralto2-wmless-kiosk contralto2-dover; do
    (cd "$SRC" && patch -p1 --forward <"$PATCHES/$name.patch") ||
      die "$name.patch does not apply to $C2_COMMIT"
  done
  mkdir -p "$SRC/DoverServer"
  cp "$DOVER"/server/* "$SRC/DoverServer/"

  log "publishing ContrAlto and the print server self-contained for linux-x64"
  rm -rf "$APP" "$SERVER/server"
  publish Contralto "$APP"
  publish DoverServer "$SERVER/server"
  [ -x "$APP/Contralto" ] || die "no Contralto binary in the publish output"
  [ -d "$APP/ROM/AltoII" ] || die "the publish output carries no Alto II microcode"
  echo "$NONPROG_SHA256  $APP/Disks/nonprog.dsk" | sha256sum -c - >/dev/null ||
    die "nonprog.dsk in the pinned tree is not the pack this exhibit was built on"
  log "ContrAlto ${C2_COMMIT:0:8} published ($(du -sh --apparent-size "$APP" | cut -f1)); nonprog.dsk hash verified"
  prepare_packs
}

# The print server's packs, and the exhibit's own pack with the printer's address in it. Bravo takes the
# address from User.Cm only when it is started once as `bravo/i`; the print server's program does that here.
prepare_packs() {
  local n sum
  for n in 0 1; do
    sum=SPRUCE_DP${n}_SHA256
    echo "${!sum}  $SERVER/spruce-server-dp$n.dsk" | sha256sum -c - >/dev/null 2>&1 ||
      curl -fsSL -o "$SERVER/spruce-server-dp$n.dsk" "$SPRUCE_URL/spruce-server-dp$n.dsk"
    echo "${!sum}  $SERVER/spruce-server-dp$n.dsk" | sha256sum -c - >/dev/null ||
      die "spruce-server-dp$n.dsk is not the pack this printer was built on"
  done
  cp -f "$APP/Disks/nonprog.dsk" "$WORK/nonprog.dsk"
  python3 "$DOVER/setpress.py" "$WORK/nonprog.dsk" 43#
  printf 'SystemType = TwoKRom\nHostAddress = 42\nDrive0Image = %s\n' "$WORK/nonprog.dsk" >"$WORK/init.cfg"
  (cd "$SERVER/server" && ./DoverServer script "$WORK/none" "$DOVER/bravo-init.script" "$WORK/init.cfg") ||
    die "Bravo did not take the printer's address"
  log "Bravo prints to 43#, the print server"
}
