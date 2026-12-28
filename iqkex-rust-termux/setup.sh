#!/usr/bin/env sh
# One run on an x64 Linux PC or WSL builds all three packages into dist/.
# Needs: rustup, python3 with pip, a C compiler, curl and unzip.
set -eu
cd "$(dirname "$0")"
[ "$(uname -s)-$(uname -m)" = "Linux-x86_64" ] || { echo "Run this on x64 Linux or WSL" >&2; exit 1; }
for tool in rustup cargo python3; do
  command -v "$tool" >/dev/null 2>&1 || { echo "Missing: $tool" >&2; exit 1; }
done
# Android NDK: use the one you set, otherwise download it once into .ndk/
NDK_VER=r30
NDK_SHA1=5107f898313790e449e87eee2183d9a20602dee9
if [ ! -d "${ANDROID_NDK_HOME:-}" ]; then
  ANDROID_NDK_HOME="$PWD/.ndk/android-ndk-$NDK_VER"
  if [ ! -d "$ANDROID_NDK_HOME" ]; then
    for tool in curl unzip sha1sum; do
      command -v "$tool" >/dev/null 2>&1 || { echo "Missing: $tool (Ubuntu: sudo apt install curl unzip)" >&2; exit 1; }
    done
    echo "The Android NDK is about 700 MB. Its license: https://developer.android.com/ndk/downloads"
    printf "Do you accept the license and download it? [y/N] "
    read -r answer
    [ "$answer" = y ] || { echo "Stopped" >&2; exit 1; }
    mkdir -p .ndk
    curl -fL -C - --retry 3 --connect-timeout 30 -o .ndk/ndk.zip "https://dl.google.com/android/repository/android-ndk-$NDK_VER-linux.zip"
    echo "$NDK_SHA1  .ndk/ndk.zip" | sha1sum -c - || { rm -f .ndk/ndk.zip; echo "Bad download, run again" >&2; exit 1; }
    rm -rf .ndk/tmp
    unzip -q .ndk/ndk.zip -d .ndk/tmp
    mv ".ndk/tmp/android-ndk-$NDK_VER" "$ANDROID_NDK_HOME"
    rm -rf .ndk/tmp .ndk/ndk.zip
  fi
fi
export ANDROID_NDK_HOME

rustup target add x86_64-unknown-linux-gnu x86_64-pc-windows-gnu aarch64-linux-android
# zig is the cross compiler for Linux and Windows; it lives in a local environment
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q ziglang cargo-zigbuild
command -v cargo-ndk >/dev/null 2>&1 || cargo install cargo-ndk
PATH="$PWD/.venv/bin:$PATH"

mkdir -p dist
cargo zigbuild --release --target x86_64-unknown-linux-gnu.2.17
python3 pack.py target/x86_64-unknown-linux-gnu/release/iqkex dist/iqkex-linux.pyz
cargo zigbuild --release --target x86_64-pc-windows-gnu
python3 pack.py target/x86_64-pc-windows-gnu/release/iqkex.exe dist/iqkex-windows.pyz
cargo ndk -t arm64-v8a build --release
python3 pack.py target/aarch64-linux-android/release/iqkex dist/iqkex-termux.pyz
ls -l dist
