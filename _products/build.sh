#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
python3 _products/project-pages-gen.py
node _products/blog-gen.mjs

target_dir="${CARGO_TARGET_DIR:-$HOME/.cache/cargo-target-207studio-site}"
(
    cd _products/gen
    if command -v hstn >/dev/null 2>&1; then
        CARGO_TARGET_DIR="$target_dir" hstn cargo build --release
    else
        CARGO_TARGET_DIR="$target_dir" RUSTC_WRAPPER= CARGO_PROFILE_DEV_DEBUG=0 cargo build --release
    fi
)
"$target_dir/release/products-gen" _products/site-data.json .
python3 _products/chrome-gen.py
