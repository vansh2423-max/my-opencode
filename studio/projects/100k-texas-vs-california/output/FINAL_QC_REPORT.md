# Final QC Report — Texas vs California GAPFIX (3-pass, per Triple-Check Rule)

Final file: `TEXAS_CALIFORNIA_GAPFIX_FINAL.mp4`
- Size 428,991,067 bytes · MD5 677b88a707daa9c2e28fb14f27ffb841
- 1920x1080, 30 fps, 13,070 frames, 435.667s (exact source duration), H.264 ~7.9 Mbps
- Audio AAC stereo 48 kHz 256k — **measured on encoded file: −15.01 LUFS, TP −1.86 dBTP, LRA 1.70**
  (source was mono −14.75 LUFS / TP −1.24 / LRA 1.9; fix = gentle comp no-makeup +
  segment gain rides at pauses + limiter ceiling −1.5, linear trim to −15 LUFS. No speed
  change, no loudnorm slam — the failure mode of the earlier polish pass.)
- Approval Gate waived by explicit user order ("just fix everything … render"); the
  3 mandatory checks below were run instead and are recorded here.

## Pass 1 — Gap audit (pre-build)
`work/GAP_AUDIT_v2.md`: transcript-timed spoken-number list × contact sheets every 8s +
hi-res frames + audio measurement (197 wpm incl. pauses, 89% speech, mean pause 0.46s;
per-10s LUFS span 0.9 LU, TP ≈−1.3 in every 30s window = hard-limited flat master).
Addendum found in Pass 2: audit missed 3 short source cards (8s sampling):
AFTER FEDERAL+FICA $79,180 (~66.4–73s), THE GAP $542/mo·$250·$32,540/5yrs (~178.5–183.5s),
PROPERTY TAX $400K HOME (~246.5–249.8s). Source-card inventory now 9 cards.

## Pass 2 — Build check (every overlay window start/mid/end, 41 windows, 123 frames)
Round 1 defects found and fixed:
- D1/D6 Blender backing panels clipped faces in close-ups → panel inset to content area.
- D2 SDI whiteboard card landed on the preceding face shot → delayed to 144.8 (board shot 144.6).
- D3 Monthly card covered the source THE GAP card → source already shows $542/$250/$32,540;
  our duplicate sequence deleted, monthly amounts ($6,598/$6,056) kept as TR card opposite source BL card.
- D4 $400K card duplicated source property-tax card → deleted ours (source card is correct).
- D5 Corkboard paper fills targeted the wrong shot (covered by source verdict card; 293s is a
  different wide shot) → deleted.
- D7 Equation Blender overlapped the face shot (start) and source equation card (end) →
  window moved to 162.6–167.8 (desk shot), panel inset.
- STACK card truncated to end 66.0 before the source AFTER-FEDERAL card enters (~66.4).
Round 2 re-check of all repaired windows + seams (92.2s, 228.3s invisible) + end frame: PASS.
One accepted transient: Layer-3 card begins fading in over the last ~0.2s of the preceding
extreme close-up (92.4–92.6s) — 6 frames, no legibility impact.
Captions: single burned source system untouched in all 123 checked frames; no card covers
captions (all end ≤y950) or faces at mid-window.

## Pass 3 — Final file check
- ffprobe: specs above; frame count 13,070 = 435.667s×30 exact; duration unchanged so the
  existing UPLOAD_PACK chapters/thumbnail remain valid.
- Loudness measured on the encoded AAC file (not just the WAV master): −15.01 LUFS / −1.86 dBTP.
- Every number on screen recomputed independently: 13,170 · 6,200+1,450=7,650 ·
  100,000−13,170−7,650=79,180 · $6,598/mo · $3,045/biweekly · CA −$5,208 (eff. 5.208%) ·
  marginal 9.3% · SDI 1.3%×100,000=$1,300, $50/biweekly · $5,208+$1,300=$6,508 ·
  $6,056/mo CA · $542/mo · ~$250/paycheck · $32,540/5yrs · 22+9.3+7.65+1.3=40.25¢ ·
  gross-up $6,508/(1−0.4025)=$10,892 → ~$110,892≈$111K (cards say ≈, matching narration) ·
  TX prop 1.6%×400K=$6,400 · CA $2,400–$3,200 · clawback $3,200–$4,000 (card ≈$3,000–$4,000
  mirrors the narration's own ballpark wording).
- Destination: uploaded to MEGA `cloud:studio-backup/TEXAS_CALIFORNIA_GAPFIX_FINAL.mp4`,
  byte-size verified with rclone lsjson after upload (see build_gapfix_edit.py + GAP_AUDIT_v2.md).

## Lesson recorded (permanent)
Triple-Check Rule added to `.opencode/skills/professional-video-editing/SKILL.md` QC section:
(1) gap audit with audio measurement, (2) frame-check every window start/mid/end + numbers
recomputed, (3) final-file specs/loudness/hash/destination verification. No pass, no delivery.
Built by `work/build_gapfix_edit.py` (stages: assets/segments/concat/audio1/audio2/mux);
Blender heroes from `work/blender_overlays.py` (federal/fica/equation, Mesa libEGL installed
to finish the render interrupted on 2026-12-09 15:03).
