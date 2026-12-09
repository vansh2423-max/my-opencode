#!/usr/bin/env bash
# Download a public GoFile share (folder or file code) storage-safely:
# resolves via GoFile's own web API (guest token + website token), downloads
# each file, verifies MD5 against GoFile's record. No yt-dlp (it blocks GoFile).
# Usage: studio/download_gofile.sh <code-or-url> <output-dir>
set -eu
SRC="${1:?usage: download_gofile.sh <code-or-url> <output-dir>}"
OUTDIR="${2:?usage: download_gofile.sh <code-or-url> <output-dir>}"
CODE=$(printf '%s' "$SRC" | sed -E 's#.*/d/##; s#/$##')
mkdir -p "$OUTDIR" /tmp/opencode
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
curl -s https://gofile.io/js/wt.obf.js -o /tmp/opencode/wt.js
TOKEN=$(curl -s -X POST https://api.gofile.io/accounts | python3 -c "import sys,json;print(json.load(sys.stdin)['data']['token'])")
cat > /tmp/opencode/genwt.mjs <<'EOF'
import fs from 'fs'; import vm from 'vm';
const navigator = { userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', language: 'en-US', languages: ['en-US','en'] };
const ctx = { console, Date, Math, JSON, navigator }; ctx.globalThis = ctx; ctx.navigator = navigator;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync('/tmp/opencode/wt.js','utf8'), ctx, {timeout:5000});
console.log(await ctx.generateWT(fs.readFileSync('/tmp/opencode/gf_token.txt','utf8').trim()));
EOF
printf '%s' "$TOKEN" > /tmp/opencode/gf_token.txt
WT=$(node /tmp/opencode/genwt.mjs)
curl -s -A "$UA" -e "https://gofile.io/d/$CODE" -H "Authorization: Bearer $TOKEN" -H "X-Website-Token: $WT" -H "X-BL: en-US" \
  "https://api.gofile.io/contents/$CODE?page=1&pageSize=100&sortField=name&sortDirection=1" -o /tmp/opencode/gf_content.json
python3 - "$OUTDIR" "$TOKEN" "$WT" "$UA" "$CODE" <<'PYEOF'
import json, subprocess, sys, os
outdir, token, wt, ua, code = sys.argv[1:6]
data = json.load(open('/tmp/opencode/gf_content.json'))
assert data.get('status') == 'ok', data
root = data['data']
def walk(node):
    if node.get('type') == 'file':
        yield node
    for ch in (node.get('children') or {}).values():
        yield from walk(ch)
for f in walk(root):
    dest = os.path.join(outdir, f['name'])
    print(f"downloading {f['name']} ({f['size']} bytes) from {f.get('serverSelected')}")
    subprocess.run(['curl', '-L', '--fail', '-A', ua, '-e', f'https://gofile.io/d/{code}',
                    '-b', f'accountToken={token}', '-H', f'Authorization: Bearer {token}',
                    '-H', f'X-Website-Token: {wt}', '-o', dest, f['link']], check=True)
    md5 = subprocess.run(['md5sum', dest], capture_output=True, text=True).stdout.split()[0]
    ok = md5 == f['md5']
    print(f"  md5 {md5} expected {f['md5']} -> {'OK' if ok else 'MISMATCH'}")
    assert ok
print("ALL DOWNLOADS VERIFIED")
PYEOF
rm -f /tmp/opencode/gf_token.txt
