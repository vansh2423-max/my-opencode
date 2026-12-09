# Storage — how big editing files work here WITHOUT paying (verified Dec 2026)

## The truth about the three different "storages"

| Where | Free limit (verified) | What it means for us |
|---|---|---|
| **Git repo** (github.com/vansh2423-max/my-opencode) | File >100 MB **hard-blocked**; push >2 GB blocked; repo ideally <1 GB, strongly <5 GB (10 GB on-disk guidance) | Never commit raw video to normal Git. `.git` here is 212 KB. |
| **Git LFS** | Free/Pro: **10 GiB storage + 10 GiB/month bandwidth**, max 2 GB/file; every pushed version counts at full size | Only final masters may use it (configured in `.gitattributes`). A 400 MB final = 0.4 GB per version — commit finals sparingly. No payment method = LFS stops at quota, nothing breaks otherwise. |
| **This Codespace VM disk** | 32 GB disk on this machine; personal Free quota **120 core-hours + 15 GB-month storage** (this 4-core box burns quota in ~30 wall-hours/month; stopped codespaces still count storage, deleted after ~30 days of inactivity) | This is where renders actually live — ephemeral. The session's "storage full" was intermediate render segments piling up here, not GitHub. |

There is **no free way to raise GitHub's own caps** — they are hard platform limits.
GitHub Release assets allow <2 GB/file with no total cap, but Releases are meant for
software distribution; using them as general video storage risks the repo being flagged.
Don't rely on it.

## The free system now configured in this repo (no money, no new accounts)

1. **`.gitignore`** — downloads, segments, test renders and WAVs can never enter Git
   by accident. Repo stays kilobytes.
2. **`.gitattributes` + Git LFS** (installed) — *final* exports in `studio/output/`
   can be committed as LFS pointers within the free 10 GiB quota.
3. **Auto-cleanup** — `build_retention_edit.py` deletes its segments after a
   successful render; `studio/clean_big.sh` deletes all intermediates on demand.
4. **Workflow rule for every edit job:** download → process → final kept →
   intermediates deleted in the same run. Peak working set per job ≈ input (0.4 GB)
   + final (≤0.7 GB) ≈ **~1 GB**, far under the quota. Source videos stay at their
   share links (GoFile etc.) and are re-downloaded per job — that is the free
   "storage": the link, not this disk.
5. **Codespace hygiene (your side):** stop/delete old codespaces you don't use —
   each one holds its disk against the 15 GB-month quota even while stopped.

Optional, only if you ever want permanent cloud backup (requires YOUR free account
signup — I can't create accounts): Cloudflare R2 (10 GB free tier), Backblaze B2
(10 GB free), Google Drive (15 GB free). Not needed for the workflow above.

Sources: GitHub Docs — managing large files / repository limits; GitHub Codespaces
billing (included usage for personal accounts); multiple Dec-2026 corroborations of
the 10 GiB LFS allowance and 100 MB/2 GB hard blocks.
