#!/usr/bin/env bash
# Delete every big/intermediate file this studio creates. Run anytime storage
# feels tight, and after every render. Keeps scripts, reports and finals list.
set -u
cd "$(dirname "$0")/.." || exit 1
find studio -type f \( -name '*.part' -o -name 'test30.mp4' \) -delete
rm -rf studio/projects/*/work/segs studio/projects/*/work/test_segs \
       studio/projects/*/work/*.mp4 studio/projects/*/work/*.wav
rm -rf /tmp/opencode/editing_demo /tmp/opencode/gftest
find . -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null
echo "cleaned. disk:"; df -h . | tail -1
echo "studio size:"; du -sh studio
