#!/usr/bin/env bash
# Publish a finished master as a GitHub Release asset.
# GitHub Release limits (official, verified Dec 2026): each asset <2 GiB,
# up to 1,000 assets per release, NO total-size or bandwidth limit.
# This is the free heavy-lifting storage for FINAL videos only -
# working files/intermediates stay local and auto-deleted (see STORAGE.md).
# Usage: studio/publish_final.sh <file.mp4> <tag> [release title]
set -eu
FILE="${1:?usage: publish_final.sh <file> <tag> [title]}"
TAG="${2:?usage: publish_final.sh <file> <tag> [title]}"
TITLE="${3:-$TAG}"
SIZE=$(stat -c %s "$FILE")
if [ "$SIZE" -ge 2147483648 ]; then echo "ERROR: $FILE is >=2 GiB release-asset limit - split or compress" >&2; exit 1; fi
gh auth status >/dev/null 2>&1 || { echo "ERROR: run: gh auth login" >&2; exit 1; }
if gh release view "$TAG" >/dev/null 2>&1; then
  echo "release $TAG exists - uploading asset"
else
  gh release create "$TAG" --title "$TITLE" --notes "Finished master published by Professional Editing Studio. Download: gh release download $TAG -p '$(basename "$FILE")'"
fi
gh release upload "$TAG" "$FILE" --clobber
echo "published: $(gh release download "$TAG" --output - 2>/dev/null >/dev/null; gh api "repos/{owner}/{repo}/releases/tags/$TAG" --jq '.assets[] | select(.name=="'"$(basename "$FILE")"'") | .browser_download_url' 2>/dev/null || echo "see: gh release view $TAG")"
echo "re-download anytime with: gh release download $TAG -p '$(basename "$FILE")' -D <dir>"
