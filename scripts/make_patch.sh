#!/usr/bin/env bash
# Export local changes in repo/ (the upstream clone excluded from the parent
# repository) as a patch file tracked by the parent repository.
#
# Usage:  bash scripts/make_patch.sh
# Output: patches/0001-<timestamp>-from-<commit>.patch
set -euo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$BASE/repo"
OUT="$BASE/patches"

if [ ! -d "$REPO/.git" ]; then
  echo "error: $REPO is not a git repository" >&2
  exit 1
fi

mkdir -p "$OUT"
cd "$REPO"

# Intent-to-add makes untracked files (not ignored ones) appear in the diff.
git add -N -- . >/dev/null 2>&1 || true

if git diff --quiet HEAD -- .; then
  git reset -q
  echo "repo clean: no local changes, no patch written"
  exit 0
fi

base_commit=$(git rev-parse --short HEAD)
count=$(find "$OUT" -maxdepth 1 -name '[0-9][0-9][0-9][0-9]-*.patch' | wc -l)
name=$(printf '%04d-%s-from-%s.patch' "$((count + 1))" "$(date +%Y%m%d-%H%M%S)" "$base_commit")

git diff HEAD --binary -- . > "$OUT/$name"
git reset -q   # restore the index; the working tree is untouched

echo "saved patch: patches/$name"
echo "apply with:  git -C repo apply patches/$name"
