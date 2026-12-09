#!/usr/bin/env python3
"""
Generate a natural-sounding narration MP3 from a script using Microsoft Edge neural TTS.

Usage:
  python3 tools/voiceover/generate_voiceover.py --input script.txt --output voiceover.mp3
  python3 tools/voiceover/generate_voiceover.py --text "Hello world" --output out.mp3
  cat script.txt | python3 tools/voiceover/generate_voiceover.py --output out.mp3

Notes:
- Uses edge-tts (free neural voices). Requires internet access.
- For more natural delivery, the script chunks text, adds pauses, and applies rate/pitch.
- No ffmpeg required; chunks are concatenated as MP3 streams.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import re
import sys
import tempfile
from pathlib import Path

import edge_tts


DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"  # Channel default: natural, warm, confident
# Good alternatives: en-US-AvaNeural, en-US-BrianNeural, en-US-EmmaNeural,
# en-GB-RyanNeural, en-AU-WilliamMultilingualNeural

VOICE_PRESETS = {
    "channel_default": "en-US-AndrewMultilingualNeural",
    "narrator_male_warm": "en-US-AndrewNeural",
    "narrator_male_casual": "en-US-BrianNeural",
    "narrator_male_deep": "en-US-ChristopherNeural",
    "narrator_female_warm": "en-US-AvaNeural",
    "narrator_female_clear": "en-US-EmmaNeural",
    "narrator_female_news": "en-US-AriaNeural",
    "british_male": "en-GB-RyanNeural",
    "british_female": "en-GB-SoniaNeural",
    "australian_male": "en-AU-WilliamMultilingualNeural",
    "australian_female": "en-AU-NatashaNeural",
}


def clean_script(text: str) -> str:
    """Remove common script markers that shouldn't be spoken."""
    # Remove stage directions in [brackets] or (ALL CAPS DIRECTIONS) lines
    text = re.sub(r"\[(?:VISUAL|B-ROLL|MUSIC|SFX|CUT|ON SCREEN|TEXT|GRAPHIC|PAUSE|NOTE)[^\]]*\]", " ", text, flags=re.I)
    text = re.sub(r"^\s*\[(?!\[)[^\]]+\]\s*$", " ", text, flags=re.M)
    # Remove markdown headings markers but keep text
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    # Remove timestamp markers like [0:00-0:10] or 0:00 -
    text = re.sub(r"\b\d{1,2}:\d{2}(?:\s*-\s*\d{1,2}:\d{2})?\b", " ", text)
    # Remove bold/italic markers
    text = re.sub(r"[*_`#>]+", " ", text)
    # Remove extra whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_chunks(text: str, max_chars: int = 2200) -> list[str]:
    """Split text into speakable chunks, preferring paragraph/sentence boundaries."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""

    def flush():
        nonlocal current
        if current.strip():
            chunks.append(current.strip())
        current = ""

    for para in paragraphs:
        # If paragraph is small enough, try to accumulate
        candidate = (current + "\n\n" + para).strip() if current else para
        if len(candidate) <= max_chars:
            current = candidate
            continue

        flush()
        if len(para) <= max_chars:
            current = para
            continue

        # Split long paragraph by sentences
        sentences = re.split(r"(?<=[.!?])\s+", para)
        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue
            candidate = (current + " " + sent).strip() if current else sent
            if len(candidate) <= max_chars:
                current = candidate
            else:
                flush()
                # Hard split very long sentence
                while len(sent) > max_chars:
                    cut = sent.rfind(" ", 0, max_chars)
                    if cut < 100:
                        cut = max_chars
                    chunks.append(sent[:cut].strip())
                    sent = sent[cut:].strip()
                current = sent
    flush()
    return chunks


def add_natural_pauses(text: str, pause: str = "400ms") -> str:
    """Add SSML pauses after sentences/paragraphs for more natural pacing."""
    # Escape XML special chars
    t = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )
    # Paragraph breaks get longer pause
    t = re.sub(r"\n\s*\n", f' <break time="700ms"/> ', t)
    # Sentence endings get a short pause
    t = re.sub(r"(?<=[.!?])\s+", f' <break time="{pause}"/> ', t)
    # Colon/semicolon/dash pauses
    t = re.sub(r"(?<=[:;])\s+", ' <break time="250ms"/> ', t)
    t = re.sub(r"\s+[-—]\s+", ' <break time="220ms"/> ', t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def build_ssml(text: str, voice: str, rate: str, pitch: str, volume: str, pause: str) -> str:
    body = add_natural_pauses(text, pause=pause)
    return f"""<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
  <voice name="{voice}">
    <prosody rate="{rate}" pitch="{pitch}" volume="{volume}">
      {body}
    </prosody>
  </voice>
</speak>"""


async def synth_chunk(text: str, voice: str, rate: str, pitch: str, volume: str, pause: str, out_path: Path) -> None:
    """Synthesize using native edge-tts controls (more reliable than manual SSML for this use)."""
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch, volume=volume)
    await communicate.save(str(out_path))


def _ffmpeg() -> str | None:
    import shutil
    return shutil.which("ffmpeg")


def _run(cmd: list[str]) -> None:
    import subprocess
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout[-2000:]}")


def _join_with_ffmpeg(parts: list[Path], output: Path, pause_ms: int = 350) -> None:
    ffmpeg = _ffmpeg()
    if not ffmpeg or len(parts) == 1:
        # simple concat fallback
        with open(output, "wb") as out:
            for part in parts:
                out.write(part.read_bytes())
        if ffmpeg and len(parts) == 1:
            # still normalize single file
            tmp = output.with_suffix('.norm.mp3')
            cmd = [ffmpeg,'-y','-i',str(output),'-af','highpass=f=70,lowpass=f=13000,loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','libmp3lame','-b:a','192k',str(tmp)]
            _run(cmd); tmp.replace(output)
        return

    filters = []
    concat_inputs = []
    for i, _ in enumerate(parts):
        pause = f",apad=pad_dur={pause_ms/1000:.3f}" if i < len(parts) - 1 else ""
        filters.append(
            f"[{i}:a]silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
            f"areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,areverse{pause}[a{i}]"
        )
        concat_inputs.append(f"[a{i}]")
    filter_complex = ";".join(filters) + f";{''.join(concat_inputs)}concat=n={len(parts)}:v=0:a=1,highpass=f=70,lowpass=f=13000,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    cmd = [ffmpeg, "-y"]
    for part in parts:
        cmd += ["-i", str(part)]
    cmd += ["-filter_complex", filter_complex, "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k", str(output)]
    _run(cmd)


async def generate(text: str, voice: str, rate: str, pitch: str, volume: str, pause: str, output: Path) -> list[Path]:
    raw_chunks = split_into_chunks(text, max_chars=1200)
    if not raw_chunks:
        raise SystemExit("No speakable text found after cleaning.")

    output.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="voiceover_"))
    part_files: list[Path] = []

    for i, chunk in enumerate(raw_chunks, start=1):
        part = tmp_dir / f"part_{i:03d}.mp3"
        print(f"[voiceover] Synthesizing chunk {i}/{len(raw_chunks)} ({len(chunk)} chars)...")
        await synth_chunk(chunk, voice, rate, pitch, volume, pause, part)
        part_files.append(part)

    pause_ms = 350
    m = re.match(r"(\d+)", pause or "")
    if m:
        pause_ms = int(m.group(1))

    print("[voiceover] Joining/mastering audio...")
    _join_with_ffmpeg(part_files, output, pause_ms=pause_ms)

    for part in part_files:
        try:
            part.unlink()
        except OSError:
            pass
    try:
        tmp_dir.rmdir()
    except OSError:
        pass
    return part_files


def resolve_voice(voice: str) -> str:
    return VOICE_PRESETS.get(voice.lower(), voice)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate natural narration MP3 from a script.")
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--input", "-i", help="Input script text file")
    src.add_argument("--text", "-t", help="Input text directly")
    parser.add_argument("--output", "-o", required=True, help="Output MP3 path")
    parser.add_argument("--voice", "-v", default=DEFAULT_VOICE,
                        help=f"Voice name or preset. Default: {DEFAULT_VOICE}. Presets: {', '.join(VOICE_PRESETS)}")
    parser.add_argument("--rate", default="-6%", help="Speech rate, e.g. -10%%, +0%%, +5%% (default: -6%% for natural narration)")
    parser.add_argument("--pitch", default="-1Hz", help="Pitch, e.g. -5Hz, +0Hz, +2Hz (default: -1Hz)")
    parser.add_argument("--volume", default="+0%", help="Volume, e.g. +0%%, +10%%")
    parser.add_argument("--pause", default="450ms", help="Pause between chunks (default: 450ms)")
    parser.add_argument("--no-clean", action="store_true", help="Do not strip script markers/timestamps")
    parser.add_argument("--list-presets", action="store_true", help="List voice presets and exit")
    args = parser.parse_args()

    if args.list_presets:
        for k, v in VOICE_PRESETS.items():
            print(f"{k:24s} -> {v}")
        return

    if args.text:
        raw = args.text
    elif args.input:
        raw = Path(args.input).read_text(encoding="utf-8")
    else:
        if sys.stdin.isatty():
            parser.error("Provide --input, --text, or pipe script via stdin")
        raw = sys.stdin.read()

    text = raw if args.no_clean else clean_script(raw)
    voice = resolve_voice(args.voice)
    output = Path(args.output)

    print(f"[voiceover] Voice: {voice}")
    print(f"[voiceover] Rate: {args.rate}  Pitch: {args.pitch}  Volume: {args.volume}  Pause: {args.pause}")
    print(f"[voiceover] Input chars: {len(text)}")

    asyncio.run(generate(text, voice, args.rate, args.pitch, args.volume, args.pause, output))

    size = output.stat().st_size
    print(f"[voiceover] Done: {output} ({size/1024:.1f} KB)")
    print("[voiceover] Tip: preview the audio; adjust --rate/--voice/--pause for your channel style.")


if __name__ == "__main__":
    main()
