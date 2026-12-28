#!/usr/bin/env sh
# Fresh Termux to working agent: tools, build, install, settings.
set -eu
case "${PREFIX:-}" in *com.termux*) ;; *) echo "Run this inside Termux" >&2; exit 1 ;; esac
src=$(cd "$(dirname "$0")" && pwd)

echo "[1/4] Installing tools"
pkg update -y
pkg install -y rust python clang

echo "[2/4] Building (the first time can take several minutes)"
# Android blocks running programs from shared storage, so build in the home folder
work="$HOME/.iqkex-rs-build"
mkdir -p "$work"
cp -r "$src/Cargo.toml" "$src/pack.py" "$src/src" "$work/"
cd "$work"
CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-2}" cargo build --release

echo "[3/4] Installing"
python3 pack.py target/release/iqkex iqkex-termux.pyz
python3 iqkex-termux.pyz install

echo "[4/4] Provider settings"
if [ ! -f "$HOME/.iqkex-rs/config.json" ]; then
  printf "Base URL (like https://host/v1): "; read -r url
  printf "Model name: "; read -r model
  printf "API key (hidden): "; stty -echo 2>/dev/null || true; read -r key; stty echo 2>/dev/null || true; echo
  URL="$url" MODEL="$model" KEY="$key" python3 -c '
import json, os
path = os.path.expanduser("~/.iqkex-rs/config.json")
with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
    json.dump({"IQKEX_BASE_URL": os.environ["URL"], "IQKEX_MODEL": os.environ["MODEL"], "IQKEX_API_KEY": os.environ["KEY"]}, f)
'
fi
echo "Done. Type: iqkex-rs"
