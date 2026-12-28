#!/usr/bin/env bash
# Builds ck3-tiger from a pinned commit into ~/.local/share/ck3-tiger.
#
# Built from source because the newest release (v1.19.0) only covers CK3 1.19.
# When a release covers our game version, download that instead.
# Safe to re-run: it does nothing if the pinned commit is already installed.
set -euo pipefail

TIGER_REPO="https://github.com/amtep/tiger"
TIGER_COMMIT="a0fc9acf3ca5161d1c3c334f248d217d7f3033c2" # 2026-12-17, covers CK3 1.21.2
ROOT="${TIGER_ROOT:-$HOME/.local/share/ck3-tiger}"
STAMP="$ROOT/installed-commit"

if [[ -x "$ROOT/bin/ck3-tiger" && "$(cat "$STAMP" 2>/dev/null)" == "$TIGER_COMMIT" ]]; then
    echo "ck3-tiger is already installed: $ROOT/bin/ck3-tiger"
    exit 0
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

if ! command -v cargo >/dev/null; then
    echo "Installing a private Rust toolchain for the build..."
    export RUSTUP_HOME="$work/rustup" CARGO_HOME="$work/cargo"
    target="$(uname -m)-unknown-linux-gnu"
    base="https://static.rust-lang.org/rustup/dist/$target"
    mkdir "$work/download"
    curl -fsSL "$base/rustup-init" -o "$work/download/rustup-init"
    expected="$(curl -fsSL "$base/rustup-init.sha256" | cut -d' ' -f1)"
    echo "$expected  $work/download/rustup-init" | sha256sum --check --quiet
    chmod +x "$work/download/rustup-init"
    "$work/download/rustup-init" -y --quiet --no-modify-path --profile minimal
    export PATH="$CARGO_HOME/bin:$PATH"
fi

mkdir -p "$ROOT"
rm -f "$STAMP"
CARGO_TARGET_DIR="$work/target" cargo install --quiet --locked --force \
    --git "$TIGER_REPO" --rev "$TIGER_COMMIT" --root "$ROOT" ck3-tiger
echo "$TIGER_COMMIT" >"$STAMP"
echo "Installed $("$ROOT/bin/ck3-tiger" --version) at $ROOT/bin/ck3-tiger"
