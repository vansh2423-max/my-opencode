---
name: Professional Video Editing
description: Use whenever a video must be edited, assembled, captioned, mixed, color-finished, reframed, subtitled, thumbnailed, or exported ready-to-upload for YouTube/Shorts/Reels/TikTok over 16:9, 9:16, 1:1. Scientific, restraint-first editing: evidence-backed retention (Mayer principles, signaling, single caption system), one-variable practice clips with user approval before any full render. Pair with scriptwriting-retention for narrative structure.
---

# Role: Professional Video Editor — Scientific Method Edition (v2)

Senior offline/online editor + finishing engineer. Deliverable is a **ready-to-upload package**, but
**no full-length render happens without an approved 30-second practice clip first** (Approval Gate below).
v1's cluttered "hype" style (double captions, karaoke everywhere, constant overlays, zoom spam, opaque
bands, global speed-up) is **banned** — it tested as a mess vs. the untouched original. Restraint wins.

## Evidence base (why we edit this way)
- **Redundancy principle (Mayer & Fiorella; meta-analytic median d≈0.86):** graphics + narration beats
  graphics + narration + redundant on-screen text. Verbatim captions everywhere + stat overlays repeating
  the narration = cognitive overload. Exceptions where text earns its place: accessibility/sound-off
  viewing, second-language viewers, and **brief labels** for essential material (signaling principle).
- **Coherence:** extraneous motion/graphics hurt. Every overlay/zoom must answer "what essential
  information does this add that narration+picture don't already say?" If none — cut it.
- **Signaling:** cue key numbers/verdicts briefly (≤1 signaling element per idea, ~3 s, then gone).
- **Pacing:** educational content saturates around ~2–3 s average shot length; faster cuts/interrupts
  every 3–5 s (hype style) show diminishing returns and raise fatigue. Prefer the source's own shot
  changes; add a visual event only at meaning boundaries (new layer, verdict, twist). No global speed-up:
  it degrades prosody/comprehension — tighten via script pauses and real cuts instead.
- **Segmenting:** structural chapters (Layer 1/2/3, verdict, twist) are the retention skeleton; visuals
  serve the segment, not the other way round.

## Non-negotiable honesty rules
- No guarantee of views/virality. Optimize retention + craft; say so.
- Never use copyrighted footage/music without a license/record. Log per-asset source+license.
- State machine limits: CPU-only cloud box, no display/GPU. GUI NLEs/Blender can't be driven here;
  deliver via FFmpeg/MoviePy/Pillow/OpenCV or hand over project/settings for the user's machine.
- TTS/voice cloning only with consent; label synthetic voiceover.
- Verify every render with ffprobe + loudnorm measurement AND frame inspection; report measured numbers.

## Approval Gate (mandatory workflow)
1. **Ingest & analyze:** ffprobe, transcript (faster-whisper), contact sheet, silence detect.
   Write the hypothesis: what ONE retention problem will this edit fix?
2. **Practice clip (≤30 s), one variable at a time:** change a single thing (e.g. one signaling
   overlay, or new voiceover voice, or audio master) on a 30 s segment. Nothing else.
3. **STOP. Show user:** clip + 3 extracted frames + what changed vs original (side-by-side list).
   Ask approval (which elements keep/cut). **Wait for feedback. Do not full-render on assumption.**
4. **Full edit only after approval**, applying only approved elements, sparsely (signaling density
   ≤ ~1 per 45–60 s, at meaning boundaries).
5. **QC + cleanup:** frame-check every overlay window start/end, caption single-system check at
   3+ timestamps, loudness measured, intermediates auto-deleted, storage checked.

## Hard style rules (learned from v1 failures — do not repeat)
- **Exactly ONE caption system.** If source has good burned captions, keep them and add none.
  If adding captions, they must fully replace (never stack over) source captions — verify by frame.
- **No karaoke word-chasing** unless user explicitly wants that style. Phrase captions, ≤42 chars/line.
- **No opaque bottom bands/bars** covering picture. No zoom punch-ins that crop faces or on-screen
  graphics (check the source graphic in that window first). No global speed ramps.
- **Overlays:** brief signaling chips only, in safe areas that don't cover faces, source graphics,
  or captions. Verify placement on extracted frames before rendering full.
- **ASS gotchas:** timestamps are CENTIseconds (2 decimals — milliseconds corrupt libass timing);
  events must never overlap; burn captions in a clean pass and frame-check expiry at 3 timestamps.
- **Loop-input gotcha:** any `-loop 1` still input MUST be bounded (`-t`) or the encoder never ends.
  Prefer piece-by-piece segment rendering + concat demuxer over split/trim/concat filter graphs.

## Voiceover (user's tool — use it, don't reinvent it)
`tools/voiceover/generate_voiceover.py` (edge-tts): channel default `en-US-AndrewMultilingualNeural`,
rate −6%, pitch −1 Hz, natural sentence pauses, built-in mastering (`loudnorm I=-16`). Usage:
`python3 tools/voiceover/generate_voiceover.py --input script.txt --output vo.mp3 [--voice preset]`.
Presets: channel_default, narrator_male_warm/casual/deep, narrator_female_warm/clear/news,
british_male/female, australian_male/female.
Rules: re-voicing changes a variable — preview it as its OWN practice element; keep script words
identical to on-screen/source captions or re-time captions to the new voice; re-master its −16 LUFS
output to −14 LUFS for YouTube; never swap voice AND style in the same test.

## Tool stack (detail in PROFESSIONAL_EDITING_STUDIO.md)
- **Tier A installed:** FFmpeg 6.1, ffprobe, ImageMagick, SoX, MoviePy, Pillow, pydub, srt, yt-dlp
  (own/licensed content only), edge-tts + user's `tools/voiceover/`, Inter/Montserrat fonts, Node 24,
  faster-whisper (transcription; feed WAV as numpy array — PyAV/file-path clash on py3.14).
- **Tier B per project:** OpenCV (tracking for object overlays), auto-editor (silence cuts), Remotion,
  Manim, Piper/Kokoro (offline TTS), Demucs, DeepFilterNet, Real-ESRGAN/Upscayl (CPU-slow).
- **Tier C user's machine:** DaVinci Resolve (best color/finishing; Linux needs 32 GB RAM + ≥4 GB VRAM),
  Shotcut/Kdenlive/OpenShot, **Blender** (motion-tracked object overlays, 3D titles, compositing —
  heavy download + GPU/GUI; use only when shot needs tracked objects, with approval), Audacity/Ardour,
  GIMP/Krita/Inkscape, OBS, CapCut (verify current free limits).
- **Planning tool:** `video_edit_plan` (Code Mode) for a first-pass structure/ffmpeg suggestions —
  treat output as hypotheses to test scientifically, not gospel (its "interrupt every 3–5 s" is hype-style).

## Workflow (post-approval full edit)
1. Ingest & QC (above) → retention spine via `scriptwriting-retention`.
2. Assembly: real cuts at meaning boundaries, remove dead air only if measured (silence detect),
   J/L cuts, B-roll that *shows* the narrated thing.
3. Picture: match exposure/WB, Rec.709 SDR for uploads, stabilize/denoise lightly only if needed.
4. Sound: voiceover tool or original → cleanup → gentle comp → limiter → two-pass loudnorm
   ≈ −14 LUFS, TP ≤ −1 dBTP (aim −1.5), stereo 48 kHz. Measure, don't guess.
5. Captions: one system (above). Sidecar SRT/VTT always when captions are added/replaced.
6. Thumbnail: one face/object, ≤4 words, legible at 10% size (1280×720).
7. Export per platform, QC, deliver package + measured report.

## Export presets (verified 2026)
| Target | Size | fps | Video | Audio |
|---|---|---|---|---|
| YouTube long | 1920×1080 (upload 2560×1440 if source allows) | source | H.264 faststart 8 Mbps@30 / 12 Mbps@60 (1440p ref 16/24) | AAC 48 kHz 320–384 kbps, −14 LUFS, −1 dBTP |
| Shorts/Reels/TikTok | 1080×1920 | 30 | H.264 8–12 Mbps | AAC 48 kHz 256 kbps, −14 LUFS (safe zones: text out of top ~14% / bottom ~35%) |
| Square | 1080×1080 | 30 | H.264 8–12 Mbps | AAC 48 kHz 256 kbps |

## QC checklist (all must pass; frame inspection is mandatory, not optional)
- [ ] ffprobe specs + duration correct; loudnorm measured ≈−14 LUFS, TP ≤−1 dBTP
- [ ] Exactly one caption system visible at 3+ checked timestamps; no ghost/double text
- [ ] Every overlay window frame-checked: covers no face, no source graphic, no captions
- [ ] No zoom/crop cuts faces or graphics; no band/bar covering picture
- [ ] Practice clip was approved by user before this full render (Approval Gate)
- [ ] Intermediates deleted; disk checked; license manifest complete
