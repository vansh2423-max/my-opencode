# Gap Audit v2 — 100K Texas vs California (435.7s, 1920x1080, mono src)

Method: ffprobe + transcript word timings + contact sheets every 8s (55 frames)
+ hi-res checks at 0:33/1:50/2:43/3:25/4:44/6:57 + loudness windows (10s/30s)
+ scene-change scan (~90 cuts, every ~4-5s — cut rate is FINE; content is the gap).
Classification: Archetype A finished-edit (clean burned karaoke captions KEPT),
raising selective beats to motion level 1-2 where a number is spoken but never shown.
Existing source cards (reuse this exact dark lower-left style for consistency):
opening TX/CA totals, CA-only equation (2:50), ~$111,000 (3:38), sales-tax (4:34),
paycheck-column verdict (4:44), end card (7:06). ~6 cards in 7:15 while a number
is spoken roughly every 10s.

## P0 — spoken numbers/concepts never shown (canvas already on screen)

| Time | Spoken | On screen now | Fix |
|---|---|---|---|
| 0:17 | trace both paychecks line by line | two blank folders/papers | TX\|CA split trace header on the two pages |
| 0:20 | rules: 2026, single filer, standard deduction, no pre-tax | blank notebook page | 4 rule chips written on the page |
| 0:33 | $13,170 federal, both pay it | calculator close-up, screen blank | maths card + Blender `federal` equal bars (plan in blender_overlays.py) |
| 0:39 | why identical: brackets/deduction are national | Maya pointing at world map | US-map overlay: same brackets TX+CA; federal bars sit here |
| 0:48 | FICA 6.2% = $6,200 | finger on illegible paystub | FICA maths card 6.2% |
| 0:52 | Medicare 1.45% = $1,450; together $7,650 Austin→LA | calculator in hand, screen blank / open palm 0:45 | Blender `fica` stacked bars + 6.2+1.45=7.65% |
| 1:02 | federal+FICA = $20,820 | plain desk shot | running-stack chip (layer stack builds) |
| 1:10 | subtract both → both stand at $79,180 | calculator alone (screen blank), then 3 BLANK notebooks | equation card ON the notebooks: 100,000−13,170−7,650=79,180 |
| 1:16 | per month $6,598; biweekly ~$3,045 | shrug/face close-up | month/biweekly conversion chip |
| 1:40 | CA income tax ~$5,208 (first mention; card only at 2:50) | notebook writing | CA −$5,208 vs TX $0 bars AT first mention |
| 1:50 | progressive: marginal 9.3%, effective only ~5.2% | wooden BLOCKS she arranges, unlabeled (1:54) | label the blocks: stair/bracket visual, 9.3 marginal vs 5.2 effective |
| 2:06 | CA takes $5,208, TX zero, no withholding line | washed-out bright face shot (2:10) | split overlay $5,208 / $0 |
| 2:26 | SDI = State Disability Insurance | BLANK WHITEBOARD while she "writes" | write-on whiteboard: SDI definition builds |
| 2:27 | 1.3% of all wages, no cap; $1,300/yr; $50/biweekly | calendar (PAYDAY circled) | maths on calendar: 1.3%×100k=1,300; ÷26=$50 |
| 2:43 | $5,208+$1,300=$6,508 equation spoken | two blank paper stacks; static card arrives late 2:50 | ANIMATED build (+ then = lands on spoken sum), Blender `equation` |
| 2:58 | TX $79,180 vs CA $72,672 held to camera | two BLANK cards in her hands | print totals on the cards (flip/build) |
| 3:04 | monthly $6,598 vs $6,056; diff $542/mo | faces, no numbers | monthly comparison bars |
| 3:11 | ~$250/paycheck; $32,540 over 5 years | stack of envelopes (3:14) | 5-year counter over the envelope stack ($542×60) |
| 3:25 | next dollar ~40¢: 22¢ federal, 9.3¢ state, 7.65¢ FICA, 1.3¢ SDI | finger close-up, empty right side | 100¢ bar: 40¢ taxed / 60¢ kept |
| 3:38 | CA needs ~$111,000 (card exists) | card ok, but "working backwards" maths missing | waterfall: $6,508 ÷ ~60% kept ≈ +$10.9k gross → $111k count-up |
| 3:54 | property tax ~1.6% TX vs ~0.6-0.8% CA | profile by window, house porch | rate cards on the house exterior |
| 4:07 | on $400k home: $6,400 vs $2,400-3,200; $3-4k back | house MODEL + cash on desk (4:10) | receipt cards on the model house |
| 4:19 | only if you own; renters flip; landlords price into rent | apartment building exterior (4:28) | owner/renter split labels on building |
| 4:50 | total-cost column (card at 4:44 only half) | TWO BLANK corkboard papers behind her | fill both papers: paycheck TX +$6,508 / total-cost depends on housing |
| 5:02 | housing/ins/commute can dwarf $542/mo | electric meter (5:06) | scale bar: $542/mo next to housing-sized bar |
| 5:17 | run your own trace in 20 min (3 steps) | illegible paystub; faint scribble notebook | 3-step checklist build (stub schematic, see P1) |
| 5:48 | raise math = negotiating floor, ~$11,000 more gross | stop-gesture face | reprise $111k badge |
| 5:54 | caveats: single filer, no pre-tax; credits/401k/city tax move lines | closed notebook, hands on desk | caveat chip list on the notebook |
| 6:42 | next: same salary at 30/50/150k, watch gap shape | hand on book; BLANK black cards (6:50) | mini gap-curve preview + "YOUR STATE + SALARY" on black cards |

## P1 — retention / trust defects

- **Second-half sag 5:17-6:34:** own-trace tutorial + caveats + recap play over
  static face/hands/closed-notebook shots (sheets 5:54, 6:02, 6:10). No re-hook
  device for ~90s. Needs checklist/caveat/progress visuals (above), not cuts.
- **Fake-readable documents:** phone app at 0:10 shows gibberish amounts
  (~$972.50 etc.) inconsistent with $79,180/yr ≈ $6,598/mo; paystubs at 0:50,
  2:18, 5:22 are pseudo-text. Finance video trust risk. Fix: blur + replace with
  clean schematic stub lines (FEDERAL / FICA / STATE / SDI) where shown, or
  cover phone screen area with the monthly chip.
- **Loop bookkeeping:** 1:25 "where does the $6,500 gap open?" is a good loop
  but nothing tracks it. A small Layer 1→2→3 progress/stack indicator reuses
  the layer metaphor and closes at 2:50.
- **2:10 washed-out shot** looks like a different grade/style vs rest — check
  in motion; grade-match if unintentional.
- **End card (7:06)** collides with burned caption ("seventy-nine thousand…"
  over card text) and covers face — shift/re-time in any re-render.
- **Captions:** clean, legible at 1080p, karaoke highlight works — KEEP
  untouched (hard rule, user's own feedback). Not a gap.

## Audio (measured, explains "loud + fast")

- Pace: ~1,433 words / 435.7s = **197 wpm including pauses**; speech fills 89%
  of runtime, mean pause 0.46s, longest 0.76s. Fast for numbers-dense finance.
- Loudness: integrated −14.75 LUFS (on target) BUT **LRA 1.9** — every 10s
  window sits within 0.9 LU (−14.3…−15.2) and true peak is −1.24…−1.43 dBTP in
  EVERY 30s window. Hard-limited flat master = constant loudness, no dynamics,
  perceived as loud/fatiguing; effects/music peaks hit the same ceiling as voice.
- No silence >0.8s at −35 dB — continuous bed, no breathing room.
- Fix direction (practice-clip variable, A/B with user): 1.0x keep (no speedup),
  gentle limiting ceiling −1.5 dBTP, NO makeup-gain loudnorm slam, macro dynamics
  between sections (gentle rides at verdict/twist), music/effects ducked under
  spoken numbers. Optional 0.98x pitch-preserved trial ONLY as its own variable.
- Mono→stereo already handled in polished master; keep stereo in new render.

## Addendum (found in QC Pass 2 — source cards the 8s sampling missed)
The source has 3 more short cards than the 6 listed above, found only when overlay
frame-checks showed their edges peeking out from under our cards:
- ~66.4–73s `AFTER FEDERAL + FICA / $79,180 in BOTH states - so far`
- ~178.5–183.5s `THE GAP / $542/month ~$250 per paycheck - $32,540 / 5 yrs`
- ~246.5–249.8s `PROPERTY TAX - $400K HOME (BALLPARK) / TEXAS ~$6,400/yr CALIFORNIA ~$2,400-$3,200/yr`
Fixes applied: STACK card ends 66.0 (before card 1); our $542/$250/$32,540 sequence deleted
(card 2 already shows them; only the $6,598/$6,056 monthly amounts were missing → TR card);
our duplicate $400K card deleted (card 3 is correct). Lesson: 8s contact-sheet sampling can
miss 3–5s cards — card inventories need ≤2s sampling or edge-peek checks in Pass 2.
Full record: `output/FINAL_QC_REPORT.md`.

## Density warning / routing

Adding every row as a floating card = the rejected v1 clutter. Budget:
hero Blender 3D only at 3 beats (0:33 federal, 0:45 FICA, 2:43 equation —
already scripted in blender_overlays.py); blocks at 1:54 and whiteboard at
2:26 are IN-WORLD canvases (label/write-on), rest are source-style lower-left
cards or fills on papers/cards already in frame. Approval Gate: 30s practice
patch 0:30-1:02 (federal+FICA) + patch 1:40-2:50 (CA tax/blocks/SDI/equation)
shown with frames before any full render.
