# Professional Editing Studio — Research Report & Tool Inventory

_Researched on the internet (Dec 2026) and verified against what actually runs in this workspace._
**My role from now on (`professional-video-editing` skill, `.opencode/skills/`):** senior editor +
finishing engineer. I take raw footage / screen recording / voice / script / stock assets and deliver a
**ready-to-upload package** — platform masters, captions, thumbnail, metadata pack, license manifest, QC numbers.
Paired with the existing `scriptwriting-retention` skill for story/retention structure.

---

## 1. The honest capability boundary (read this first)

This environment is a **Linux cloud box: 4 CPU cores, 15 GB RAM, no GPU, no display**, Ubuntu 24.04,
Python 3.14, Node 24, ~18 GB free disk. That decides what "tools available for YOU (the assistant) to use" means:

| Tier | Meaning | Examples |
|---|---|---|
| **A — Installed & verified here** | I can drive these today, end-to-end, and prove output with ffprobe | FFmpeg, MoviePy, Pillow, edge-tts… (§2) |
| **B — Downloadable, install per project** | Free/open tools I install on demand when a job needs them | faster-whisper, OpenCV, Remotion, Piper TTS, Demucs… (§3) |
| **C — GUI apps for YOUR machine** | Best-in-class manual editors. I cannot click a GUI here (no display/GPU); I deliver files/EDL/XML + settings, or you finish on your machine | DaVinci Resolve, Shotcut, Kdenlive, CapCut… (§4) |
| **D — Cloud/API (needs your account/key)** | Generation/upload services; I prepare everything, you supply credentials/upload | YouTube/TikTok upload, cloud TTS/gen-video APIs (§6) |

> ⚠️ DaVinci Resolve 21's own Linux readme minimums are **Rocky Linux 8.6, 32 GB RAM, discrete GPU ≥4 GB VRAM**
> (NVIDIA Studio ≥580.119.02 or official AMD). This box fails that — so Resolve is Tier C, not installed here.
> Anyone claiming otherwise is guessing. Same logic applies to Premiere/FCP (paid, and FCP is Mac-only).

---

## 2. Tier A — Core engine: installed & verified in this workspace ✅

| Tool | Version here | What it does for a masterpiece | Download (to reinstall anywhere) |
|---|---|---|---|
| **FFmpeg / ffprobe** | 6.1.1 (Ubuntu, GPL build: libx264, libass, frei0r, vidstab, loudnorm) | Cut/concat/reframe/stabilize/denoise, burn+embed subtitles, speed-ramp, loudness-normalize, encode every platform preset, extract audio/thumbnails | ffmpeg.org · `sudo apt install ffmpeg` |
| **ImageMagick** (`convert`) | system | Thumbnail/poster stills, image batches, masks | imagemagick.org |
| **SoX** | system | Audio batch cleanup/format conversion | sox.sourceforge.net |
| **MoviePy** | 2.1.2 (pip) | Scripted timelines: clips + text + images + audio compose, GIFs, programmatic cuts | pypi.org/project/moviepy |
| **Pillow (PIL)** | 11.3.0 (pip) | Generate title cards, gradients, thumbnails, lower-thirds pixel-perfect | pypi.org/project/Pillow |
| **pydub + srt** | pip | Audio slicing for voice/music beds; write SRT caption files | pypi.org/project/pydub · /srt |
| **edge-tts** | 7.4.2 (pre-installed) | Microsoft neural voiceover (free, needs internet) — verified: EN-US-ChristopherNeural rendered clean 48 kHz speech | pypi.org/project/edge-tts |
| **yt-dlp** | 2026.12.06 (pip) | Fetch **your own / licensed** media & transcripts only — see license rule in §7 | github.com/yt-dlp/yt-dlp |
| **Fonts assets** | Inter, Montserrat (+Alternates), Liberation, DejaVu | Professional type system (2-family rule): Montserrat Bold display + Inter body/captions — all OFL/free-commercial | Google Fonts (fonts.google.com) · apt: `fonts-inter fonts-montserrat fonts-liberation` |
| **Node 24 / npm** | v24.22.2 | Remotion/motion-graphics pipeline (§3), thumbnail web tools | nodejs.org |

Reinstall script for Tier A: `studio/install_core.sh` · Python deps: `studio/requirements.txt`.
**Proof render included:** `studio/render_demo.py` → `studio/output/` (16:9 + 9:16 masters, thumbnail, SRT) — see §8.

---

## 3. Tier B — Downloadable on demand (I will pip/apt/npm-install per project)

### Transcription & captions (the single biggest retention upgrade)
- **faster-whisper** (CTranslate2, CPU-viable) · **whisper.cpp** (binary, fastest on CPU, no torch) ·
  **WhisperX** (word-level timestamps + diarization; ⚠️ needs Python ≥3.10 **<3.14** — on this Python-3.14 box
  I'd use a 3.12 venv or whisper.cpp) · OpenAI Whisper (reference). Output → SRT/VTT/ASS burned + sidecar.
- **auto-editor** — silence/dead-air auto-cuts before assembly.

### Programmatic assembly & motion graphics
- **OpenCV** (opencv-python) — tracking, stabilization assist, face-aware reframing 16:9→9:16, scene-cut detect.
- **Remotion** (React/TypeScript, Node here) — code-driven animated titles/data-viz/ads at scale; free for individuals/small companies, paid license above that (check before commercial scale).
- **Manim** (3Blue1Brown) — math/science animation. **Motion Canvas** — TS animated graphics.
- **numpy/scipy/librosa** — audio analysis, beat grids (MoviePy already pulled numpy in).

### Voice (synthetic narration)
- **Piper TTS** — fast, fully offline CPU voices (download .onnx voice per language).
- **Kokoro-82M** — natural small model; **Coqui XTTS-v2** — expressive + voice-clone (**consent required**).
- Cloud upgrade path: ElevenLabs/Azure/Google TTS (your API key, Tier D).

### Audio finishing
- **Demucs** (vocal/music stem separation) · **DeepFilterNet / RNNoise** (noise removal) ·
  FFmpeg built-ins I already have: `loudnorm`, `acompressor`, `loudnorm` two-pass, `afftdn`, `deesser`-style EQ chains.

### Image/video enhancement (CPU-slow here — short clips only; GPU machine preferred)
- **Upscayl / Real-ESRGAN** (upscale/restore) · **CodeFormer/GFPGAN** (face restore) · FFmpeg `hqdn3d/minterpolate/vidstab` for light work.

### Capture (your machine / or FFmpeg x11grab headless recipes)
- **OBS Studio** (free) — screen/game/tutorials; **LosslessCut** — instant lossless trims before fine edit.

---

## 4. Tier C — GUI editors on YOUR machine (download & install there; I prep files/settings for you)

| Tool | Cost | Platforms | Why it matters | Limits to know |
|---|---|---|---|---|
| **DaVinci Resolve 21** (Blackmagic) | Free; Studio ~$295 one-off | Win/Mac/Linux(Rocky 8.6) | Industry color page + Fairlight audio; free = 8-bit ≤60 fps up to 4K UHD; Studio adds AI Neural Engine, temporal NR, Magic Mask, text-based editing | Linux needs 32 GB RAM + ≥4 GB VRAM GPU; free caps some HDR/AI/multi-GPU features |
| **Shotcut** | Free/FOSS | Win/Mac/Linux | Most active open NLE (~14k GitHub stars, 2026 releases); FFmpeg-native, huge format support, hardware decode (NVENC/QSV) | Interface less polished than Premiere |
| **Kdenlive** | Free/FOSS | Win/Mac/Linux/BSD | Closest free Premiere-like timeline; **proxy editing** makes 4K smooth; VST audio | Steeper learning curve; Win needs Win10+, Mac macOS 13+ |
| **OpenShot** | Free/FOSS | Win/Mac/Linux | Easiest beginner timeline, 400+ transitions/3D titles | Outgrown quickly on complex work |
| **Blender** (VSE + Compositor) | Free/FOSS | Win/Mac/Linux | Editing + compositing + motion tracking + 3D in one pipeline | Not a primary NLE for most; VSE secondary |
| **CapCut Desktop** | Freemium | Win/Mac/mobile | Fastest captionable shorts workflow; auto-captions/templates | Check **current** free-tier export res/watermark — limits change by region/feature; don't promise 4K-free blindly |
| **Premiere Pro / Final Cut Pro** | Sub / $299 | Win+Mac / Mac-only | Industry standard where teams already live | Paid; FCP Mac-only; neither runs on Linux |
| **Audacity / Ardour / Reaper** | Free / FOSS / ~$60 | all | Podcast/voice cleanup pioneers (Audacity), full DAW (Ardour/Reaper) | — |
| **GIMP / Krita / Inkscape / Photopea** | Free (Photopea web) | all/browser | Thumbnails, key art, vector logos | — |
| **OBS Studio** | Free/FOSS | all | Recording/streaming capture | GPU/display needed |

_2026 landscape note:_ Olive/OpenCut attract attention but lack a stable maintained release I'd stake a client render on — my research sources advise against relying on them yet.

---

## 5. Asset libraries — downloadable media (license checked per asset, always logged)

| Source | What | License reality |
|---|---|---|
| **Pexels** (videos/photos API too) | B-roll, photos | Pexels License: free personal+commercial, no attribution required, no indemnification |
| **Pixabay** | Video/photo/music/SFX | Pixabay License summary: free commercial use, no attribution req.; some content restrictions (no resale as-is, no trademark use…) |
| **Mixkit** | Stock video/music/SFX/templates | **Two licenses:** Free License = commercial OK; **Restricted License = personal only** — check the badge per clip |
| **Coverr** | Hand-picked cinematic clips | Free, no attribution req. |
| **YouTube Audio Library** (in YouTube Studio) | Music + SFX | Free; some tracks require attribution in description; safest against Content ID |
| **FreeSound** | SFX/ambience | **Per-sound CC0/CC-BY/CC-BY-NC — read every file** |
| **Google Fonts / Fontsource** | OFL typefaces | Free commercial incl. embedding in video; keep to Inter/Montserrat-grade families |
| **Motion Array / Artgrid / Envato Elements** | Premium stock/templates | Paid subscription; strongest catalogs when budget exists |

**My generated assets (zero license risk):** gradient/motion backgrounds, title cards, charts, lower-thirds,
music beds, and (where enabled in this platform) AI-generated image/video clips — all produced in-project by
Pillow/FFmpeg and listed in the manifest either way.

---

## 6. Tier D — Cloud/API (you provide account/key; I do all prep)

Upload targets (I cannot log into your accounts): **YouTube** (long + Shorts ≤3 min),
**Instagram Reels**, **TikTok**, **Facebook Reels**, **LinkedIn**, **X**.
Optional APIs: ElevenLabs/Azure TTS, cloud gen-video/image services, YouTube Data API (with your OAuth).
Deliverable includes the full metadata pack so upload is copy-paste: title options, description with chapters/
timestamps, tags, pinned-comment/CTA line, attribution lines for licensed assets.

---

## 7. Knowledge & experience encoded in the role (the "masterpiece" standard)

1. **Retention story first** (existing `scriptwriting-retention` skill): hook in 0–5 s paying the title/thumbnail
   promise, bridge by 30 s, open loop + payoffs, re-hook/pattern-interrupt every 20–90 s, causal therefore/but chain.
2. **Picture craft:** shot selection & pacing on action, J/L cuts, reframing with safe zones (Reels/TikTok:
   text/subject out of top ~14% & bottom ~35%), stabilization, denoise, exposure/WB matching, Rec.709 SDR finish
   (tone-map HDR first — TikTok accepts SDR only in practice), restrained LUT/grain.
3. **Sound craft:** cleanup → voice chain (HPF 60–80 Hz, gentle NR, compress) → music ducked −12…−18 dB under
   dialogue → SFX on beats only → **−14 LUFS integrated, −1 dBTP true-peak ceiling, measured with loudnorm**.
4. **Captions craft:** wholesale/transcribe → ≤42 chars/line, ≤2 lines, correct names/numbers → burned + SRT/VTT.
5. **Packaging:** thumbnail (1280×720; one face/object, ≤4 words, legible at 10% size), titles, chapters.
6. **Legal hygiene:** per-asset license manifest; flag Content-ID-sensitive music; synthetic voice labeled; no ripped copyrighted media as "stock".

## 8. Export specs delivered (2026-verified) & proof

| Master | Spec |
|---|---|
| YouTube 16:9 | 1920×1080 master (uploaded at 2560×1440 when source allows — captures the quality gain at half 4K cost), H.264 faststart, 8 Mbps@30 / 12 Mbps@60 ref, AAC 48 kHz 320–384 kbps, −14 LUFS |
| Shorts/Reels/TikTok 9:16 | 1080×1920, 30 fps, H.264 8–12 Mbps, AAC 48 kHz 256 kbps, −14 LUFS — one file serves all four |
| Square 1:1 | 1080×1080, 30 fps, H.264 8–12 Mbps, AAC 256 kbps |

**Proof it works here:** run `python3 studio/render_demo.py` → measured outputs in `studio/output/`
(ffprobe + loudnorm report printed at the end). Swap in your footage/script/music and the same pipeline
renders your real masterpiece.

## 9. What to give me for a real job
Footage (or links to your licensed assets) · script or topic + audience · target platform/length ·
brand colors/fonts/logo if any · music preference/licence · voice (yours recorded, or consented TTS) ·
one CTA. Then I return the full package in §8 + QC report. GUI-only finesse (DaVinci color session,
Premiere round-trip) I can prep as XML/EDL + a settings sheet for your machine.
