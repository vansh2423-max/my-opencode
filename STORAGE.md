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

## Every free way to get more room on GitHub (researched Dec 2026, ranked)

| # | Way | Free capacity | Permanent? | Verdict for us |
|---|---|---|---|---|
| 1 | **Release assets** (`studio/publish_final.sh`) | <2 GiB per file, 1,000 assets/release, **no total-size or bandwidth limit** (official docs) | Yes | **Setup done.** Use for FINAL masters only — Releases are for distributing built artifacts, so finished videos fit their purpose. Re-download with `gh release download <tag>` |
| 2 | **Git LFS** (already configured) | 10 GiB storage + 10 GiB/month bandwidth **per account** (owner pays), 2 GB/file max | Yes | Good for finals under quota; every version re-counts full size. Splitting across repos does **not** multiply it (per-account), and multiple personal accounts violate GitHub ToS — don't |
| 3 | **Actions cache** | **10 GB per repository**, evicts least-recently-used; entries unused 7 days are deleted (can be configured longer: up to 90 days public / 365 private) | No (temporary) | Only useful as short-term transfer buffer; built for dependencies, not archives. Not automated here |
| 4 | **Actions artifacts** | Free plan: only **500 MB** storage (shared with Packages); retention ≤90 days public repos | No | Too small for our masters. Skip |
| 5 | **Student Developer Pack** (if you're a verified student 13+, school email/proof) | GitHub Pro free while a student: Codespaces 120→**180 core-hours** and 15→**20 GB-month**, 3,000 Actions minutes, 2 GB Packages. LFS stays 10 GiB | While a student | Real free upgrade for Codespace headroom. Apply: github.com/settings/education → "Get Student Benefits". No eligibility = doesn't apply |
| 6 | **Codespace hygiene** | Your 15 GB-month quota counts every codespace's disk **even stopped** (~30-day retention) | — | Delete codespaces you don't use; this machine is 32 GB disk, so one idle codespace already eats the month. This is what "storage full" really was |
| 7 | **Split across repos** | Regular Git guidance is per-repo (<5 GB); cache is per-repo (10 GB × repos) | Risky | Only multiplies *temporary* cache; LFS and goodwill do not multiply. Not recommended as a strategy |

**Bottom line:** GitHub's own caps can't be raised, but you don't need them raised —
finals live in Release assets (uncapped total, free) or LFS (10 GiB), working files
live ephemerally in the Codespace and are deleted each run, and sources stay on
their share links. Total GitHub cost of this system: $0.
