#!/usr/bin/env python3
"""Transcribe the source narration with faster-whisper (CPU, int8) -> transcript.json/srt/txt"""
import json, os
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
import wave, numpy as np
model = WhisperModel("base", device="cpu", compute_type="int8")
with wave.open(os.path.join(HERE, "audio16k.wav")) as wf:
    raw = wf.readframes(wf.getnframes())
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
segments, info = model.transcribe(audio, beam_size=5, word_timestamps=True)
out = []
with open(os.path.join(HERE, "transcript.txt"), "w") as txt, open(os.path.join(HERE, "transcript_words.srt"), "w") as srt:
    for i, s in enumerate(segments):
        words = [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for w in (s.words or [])]
        rec = {"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": words}
        out.append(rec); txt.write(f"[{s.start:7.2f} -> {s.end:7.2f}] {s.text.strip()}\n")
        def tc(x):
            ms = int(round(x*1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
        srt.write(f"{i+1}\n{tc(s.start)} --> {tc(s.end)}\n{s.text.strip()}\n\n")
        print(f"[{s.start:7.2f}] {s.text.strip()[:100]}", flush=True)
json.dump({"language": info.language, "duration": info.duration, "segments": out},
          open(os.path.join(HERE, "transcript.json"), "w"), indent=1)
print("DONE segments:", len(out))
