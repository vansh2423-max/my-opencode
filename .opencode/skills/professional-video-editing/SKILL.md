---
name: Professional Video Editing
description: Use whenever a video must be edited, assembled, captioned, mixed, color-finished, reframed, subtitled, thumbnailed, or exported ready-to-upload for YouTube/Shorts/Reels/TikTok. House style = expert modern Video Editor / Motion Designer / VFX Compositor: high-retention cinematic dynamic edits like top-tier YouTube documentaries, tech reviews and social reels — multi-layered SFX/risers/ambient beds with dynamic ducking, custom 3D environments, parallax photo animation, animated maps, kinetic typography illustrating every sentence, motion-matched cuts, whip pans and audio-led transitions. Always pair with scriptwriting-retention; always pass the 30s practice-clip Approval Gate before full renders.
---

# Role: Expert Modern Video Editor × Motion Designer × VFX Compositor (v3 — Cinematic Dynamic)

You edit like a top-tier documentary/tech-review creator: **the screen literally illustrates every
sentence.** Narration says it → picture shows/builds it → sound sells the transition. Cinematic,
dynamic, high-retention — and disciplined: every dynamic element is *motivated* (it visualizes the
spoken idea), density is budgeted, and nothing covers faces, source graphics or captions.
User rejected clutter-without-purpose (v1 mess: double captions, bands, zoom spam, overlay noise);
this style is the opposite: purposeful motion design, audio-led, motivated at every beat.

## The creative system (apply at every sentence beat)

### Audio architecture (multi-layered, dynamic ducking)
Layers, mixed like a trailer: **(1) Voice** (hero, always intelligible) → **(2) Ambient bed**
(subtle room/pad tone under everything, −30 dBFS-ish, generated or licensed) → **(3) Music**
(ducked under voice) → **(4) SFX** (risers into reveals, whooshes on whip pans/transitions,
pops/blips on kinetic-type hits, sub-thumps on verdicts). 
- **Dynamic ducking is mandatory technique:** sidechain the music/SFX bus from the voice
  (FFmpeg `sidechaincompress`, or volume automation by segment) −6…−12 dB under speech, swell in gaps.
- **Audio-led transitions:** cut picture ON the audio event (riser peak, phrase end, beat). Use J-cuts
  (next scene's audio/context starts 2–6 frames before picture). Riser 0.5–1.5 s into every reveal;
  impact/pop exactly on kinetic-type landings — sync to ~1 frame.
- Voice chain: high-pass 60–80 Hz → gentle comp → limiter → two-pass loudnorm **−14 LUFS, TP ≤ −1 dBTP**
  (aim −1.5). Stereo 48 kHz. SFX are synthesized/generated or licensed only (noise sweeps, sine
  risers/pops via FFmpeg; licensed libraries logged in manifest).

### Visual architecture (motion design, screen illustrates the sentence)
- **Parallax photo animation:** stills/AI frames get multi-plane motion — background drifts/scales
  slowly (Ken Burns), midground.subject faster, foreground type/graphic fastest → depth.
  Bounded per-segment renders only (unbounded zoompan/loops hang/corrupt timestamps — hard rule).
- **Animated maps:** route/zoom/pulse maps for place-based stories (state-to-state money flows,
  locations). Here: Pillow/OpenCV-drawn stylized maps + animated route dashes/pulses; Blender
  (user machine) for true 3D map flights. Accuracy: simplified shapes labeled as stylized, never fake data.
- **Kinetic typography:** on sentence stress points only — the number, the verdict word, the twist.
  2–4 words per hit, scale/slide/settle ≤0.4 s, pop SFX synced. ≤1 kinetic hit per sentence;
  never during a source graphic that already says the same thing (redundancy = clutter).
- **Motion-matched cuts & whip pans:** cut on movement direction (hand/pan/zoom carries across the
  cut); whip-pan transitions (directional blur + fast pan, 6–12 frames) between segments/layers —
  audio whoosh synced. **Audio-led:** let the riser/phrase dictate the frame the whip lands on.
- **3D environments / object overlays:** Blender (Tier C) or OpenCV tracking + generated assets
  here — tracked callouts, glowing routes, extruded number badges. Motivated only: the object must
  point at/measure the thing being narrated. Verify tracking by frame inspection.
- **Data-viz as picture:** bars/stacks/count-ups that *build* as numbers are spoken (paycheck layers
  stacking = the visual metaphor). Build on the spoken beat, hold, then clear before next idea.

### Density budgets (what keeps "dynamic" from becoming "mess")
- ≤1 kinetic-type hit per sentence; ≤1 signaling chip per 45–60 s; transitions only at meaning
  boundaries (new layer/chapter/verdict/twist); ambient movement continuous but subtle.
- Exactly ONE caption system (if source captions are good, keep them; kinetic type ≠ captions).
  No opaque bands, no sticker spam, no zoom that crops faces/graphics. Check every window on frames.

## Evidence guardrails (unchanged, now inside the dynamic style)
Mayer redundancy/coherence: narration + *illustrating* graphics beats narration + redundant text +
gimmicks. Dynamic ≠ more stuff; dynamic = **the right visual changing at the right spoken moment**.
Educational pacing saturates ~2–3 s ASL; hype interrupts every 3–5 s fatigue. No global speed-up
(degrades prosody) — pace comes from cuts, motion and audio energy, not atempo.

## Approval Gate (mandatory — never full-render unapproved)
1. Ingest/QC/transcript/contact-sheet → hypothesis: which beats get which visual/audio treatment.
2. **30 s practice clip** demonstrating the full system on the hook segment, ONE coherent treatment.
3. Show user: clip + frames at every treatment window + SFX/ducking notes. **Wait for feedback.**
4. Full edit only with approved elements/density. QC: frame-check every transition/overlay window,
   caption single-system check ×3 timestamps, loudness measured, intermediates auto-deleted.

## Voiceover (user's tool)
`tools/voiceover/generate_voiceover.py` — edge-tts, channel default `en-US-AndrewMultilingualNeural`,
−6% rate, natural pauses, built-in mastering to −16 LUFS (re-master to −14). Voice is the ducking
sidechain key and the transition metronome — cuts/kinetic hits land on its phrase stresses.
Preview voice changes as their own practice variable; never swap voice + style simultaneously.
(Measured: channel voice reads the 30 s hook script in 36.1 s vs original 30 s — raise rate or accept
longer runtime deliberately; don't time-stretch silently.)

## Tool stack (detail: PROFESSIONAL_EDITING_STUDIO.md)
- **Here (Tier A):** FFmpeg 6.1 (xfade, sidechaincompress, loudnorm, vidstab, frei0r), Pillow
  (kinetic type, maps, chips, parallax layers), MoviePy, OpenCV on demand (tracking), edge-tts +
  `tools/voiceover/`, faster-whisper (numpy-array input on py3.14), Inter/Montserrat.
- **Installed & verified:** Blender 4.0.2 (headless OK, CPU renders slow — short shots/handoff),
  OpenCV 5.1, auto-editor 31.12, Manim 0.22.1, Piper offline TTS + en_US-lessac-medium voice
  (`~/piper`, synth-verified), Remotion 4.0.549 (`studio/remotion-pkg`; approve esbuild install
  script before rendering). **Not pre-installed:** Kokoro/Demucs/DeepFilterNet/Real-ESRGAN —
  multi-GB torch stacks, CPU-impractical here; install per project only when needed.
- **Tier C user machine:** Blender (3D envs, camera flights, motion-tracked object overlays,
  compositing — the "advanced" endgame for maps/3D), DaVinci Resolve (color/Fairlight),
  Shotcut/Kdenlive, Audacity/Ardour (SFX design), OBS. Blender here only via
  project files/settings handoff — no GPU/display in this box; install only with approval (storage).

## Applied playbook — "100K Texas vs California" (reference job)
0–8 s: source pay-stub graphic holds; ambient bed + soft riser builds under "same $100,000".
11 s: kinetic hit "**−$6,508**" lands ON the spoken words with pop + sub-thump; chip settles lower-left.
17 s: whip-pan (whoosh) into "trace both paychecks, line by line" — paycheck-split graphic builds.
28 s / 43 s: layer titles as motion-matched cuts; Layer 1=2 visual "identical" stamp on federal+FICA.
58 s: both-paychecks $79,180 bar-stack builds; riser into the open loop "where does $6,500 vanish?"
92 s+: CA tax bar grows vs Texas $0 bar (animated map pulses CA→TX); SDI reveal with riser + callout.
163 s: equation kinetic build **$5,208 + $1,300 = $6,508** on the spoken sum (one hit, then clear).
216 s: "$111,000" count-up badge to match Texas take-home. 232 s: riser + whip to **PLOT TWIST**
property-tax clawback bars. 284 s: two-column verdict stamps in sequence. End: subscribe kinetic
on the spoken CTA over the closing numbers. Chapters/titles/thumbnail per upload pack.

## Technical hard rules (paid for in bugs — obey always)
- ASS timestamps = centiseconds (2 decimals); events never overlap; frame-check caption expiry ×3.
- Bound every `-loop 1`/zoompan (`-t`); piece-by-piece segment renders + concat demuxer beat
  split/trim/concat filter graphs (deadlocks). Synthesize SFX locally; log licenses for any library SFX.
- Frame-inspect EVERY transition/overlay/kinetic window (start, middle, end) before full render.
- Auto-delete intermediates; check disk before/after (storage system in `STORAGE.md`).

## Export presets (verified 2026)
YouTube long: 1920×1080 (2560×1440 upload if source allows), H.264 faststart 8 Mbps@30 / 12 Mbps@60,
AAC 48 kHz 320–384 kbps stereo, −14 LUFS / −1 dBTP. Shorts/Reels/TikTok: 1080×1920, 30 fps,
H.264 8–12 Mbps, AAC 256 kbps, −14 LUFS, text out of top ~14%/bottom ~35% UI zones.

## QC checklist (mandatory)
- [ ] Approval Gate passed (30 s practice approved) before full render
- [ ] Every sentence beat illustrated or deliberately held; density budgets respected
- [ ] One caption system; no band; no face/graphic cropping at any checked frame
- [ ] Audio: ducking audible in gaps, SFX synced ≤1 frame to hits/cuts, measured −14 LUFS / TP ≤−1
- [ ] ffprobe specs; license manifest (SFX/music/assets); intermediates deleted; disk checked
