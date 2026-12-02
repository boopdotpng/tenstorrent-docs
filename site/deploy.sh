#!/usr/bin/env bash
# Build the site and replace the gh-pages branch with it (one commit, pushed to origin).
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(git -C "$root" rev-parse --show-toplevel)"
python3 "$root/site/build.py"
tmp="$(mktemp -d)"
trap 'git -C "$repo" worktree remove --force "$tmp" 2>/dev/null || true' EXIT
git -C "$repo" fetch origin gh-pages
git -C "$repo" worktree add --detach "$tmp" origin/gh-pages
git -C "$tmp" rm -rq --ignore-unmatch .
cp -r "$root/site/_build/." "$tmp/"
git -C "$tmp" add -A
git -C "$tmp" commit -qm "Publish timing reference from $(git -C "$repo" rev-parse --short HEAD)"
git -C "$tmp" push origin HEAD:gh-pages
