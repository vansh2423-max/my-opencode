#!/usr/bin/env python3
"""
30-second cinematic explainer: "How Fish Breathe Underwater" (built from scratch).
Pipeline: script -> tools/voiceover/generate_voiceover.py -> faster-whisper timing
-> synthesized SFX/ambient mix with sidechain ducking -> Pillow parallax underwater
animation (animated gill diagram, flow particles, kinetic type, karaoke captions)
piped to FFmpeg. No stock footage needed; all visuals procedural.
Usage: python3 build_fish_clip.py [--testframes]
"""
import glob, json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = str(__import__("pathlib").Path(HERE).parents[3] / "tools" / "voiceover" / "generate_voiceover.py")
W, H, FPS = 1280, 720, 30
TEST = "--testframes" in sys.argv

def run(cmd, quiet=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit("FAILED " + cmd[0])
    return r

def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "csv=p=0", p], capture_output=True, text=True).stdout)

# ---------------- 1. Script + voiceover (user's tool) ----------------
SCRIPT = ("How does a fish breathe underwater, without ever coming up for air? "
          "It swallows water through its mouth, and pushes it over its gills. "
          "Inside, each gill is made of thin filaments, packed with tiny blood vessels. "
          "As water flows over them, dissolved oxygen passes into the blood, and carbon dioxide passes out. "
          "But here is the clever part. The blood flows in the opposite direction to the water. "
          "This is called countercurrent exchange. Oxygen keeps moving into the blood, "
          "all along the filament. "
          "In through the mouth, out over the gills. That is breathing... underwater.")
open(os.path.join(HERE, "fish_script.txt"), "w").write(SCRIPT)
VOICE = os.path.join(HERE, "fish_voice.mp3")
if not os.path.exists(VOICE):
    ok = False
    for rate, voice in (("+18%", None), ("+25%", None), ("+18%", "narrator_male_deep")):
        cmd = [sys.executable, TOOL, "--input", os.path.join(HERE, "fish_script.txt"),
               "--output", VOICE, "--rate", rate]
        if voice: cmd += ["--voice", voice]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(VOICE) and dur_of(VOICE) > 5:
            d = dur_of(VOICE); print(f"edge-tts rate {rate} voice {voice or 'default'}: {d:.1f}s"); ok = d <= 34
            if ok: break
        print(f"edge-tts failed (rate {rate}, {voice or 'default'}) - retrying/falling back")
    if not ok:  # Piper offline fallback (installed Tier B)
        VOICE = os.path.join(HERE, "fish_voice.wav")
        piper = os.path.expanduser("~/piper/piper/piper")
        praw = os.path.join(HERE, "fish_voice_piper.wav")
        subprocess.run([piper, "--model", os.path.expanduser("~/piper/en_US-lessac-medium.onnx"),
                        "--length-scale", "0.80", "--output_file", praw],
                       input=SCRIPT.encode(), check=True)
        run(["ffmpeg", "-y", "-v", "error", "-i", praw, "-ar", "48000", "-ac", "1", VOICE])
        print(f"piper fallback voice: {dur_of(VOICE):.1f}s (length-scale 0.80)")
DUR = dur_of(VOICE)
print(f"narration duration: {DUR:.1f}s")

# ---------------- 2. Word timings (faster-whisper tiny) ----------------
run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-vn", "-ar", "16000", "-ac", "1",
     os.path.join(HERE, "fish16k.wav")])
import wave as wavmod, numpy as np
from faster_whisper import WhisperModel
with wavmod.open(os.path.join(HERE, "fish16k.wav")) as wf:
    audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
model = WhisperModel("tiny", device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, beam_size=5, word_timestamps=True)
words = []
for s in segs:
    for w in (s.words or []):
        t = w.word.strip()
        if t.startswith(",") and words:
            words[-1]["w"] += t; words[-1]["end"] = round(w.end, 3)
        else:
            words.append({"w": t, "start": round(w.start, 3), "end": round(w.end, 3)})
def t_word(needle, after=0.0):
    for w in words:
        if w["start"] >= after and needle.lower() in w["w"].lower(): return w["start"]
    return None
B = {
    "hook": 0.0,
    "mouth": t_word("swallows") or DUR * 0.22,
    "gills": t_word("filaments") or DUR * 0.45,
    "exchange": t_word("dissolved") or DUR * 0.58,
    "counter": t_word("opposite") or DUR * 0.72,
    "end": DUR,
}
print("beats:", {k: round(v, 2) for k, v in B.items()})
json.dump({"duration": DUR, "beats": B, "words": words}, open(os.path.join(HERE, "fish_timing.json"), "w"), indent=1)

# ---------------- 3. Audio: ambient bed + synthesized SFX + ducked mix ----------------
A = os.path.join(HERE, "fish_audio"); os.makedirs(A, exist_ok=True)
run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
     "aevalsrc=0.20*sin(2*PI*196*t)+0.15*sin(2*PI*247*t)+0.13*sin(2*PI*294*t):duration=45:sample_rate=48000",
     "-f", "lavfi", "-i", "anoisesrc=d=45:c=brown:r=48000", "-filter_complex",
     "[0:a]lowpass=f=650,volume=0.16,tremolo=f=0.13:d=0.35[pad];[1:a]lowpass=f=420,volume=0.10[wat];[pad][wat]amix=inputs=2:normalize=0[bed]",
     "-map", "[bed]", "-ar", "48000", os.path.join(A, "bed.wav")])
SFX = {
    "riser": (["-f", "lavfi", "-i", "aevalsrc=0.22*sin(2*PI*(160+1100*(t/1.2)*(t/1.2))*t)*min(1\\,t*8)*exp(-1.1*t):duration=1.2:sample_rate=48000"], "1.2"),
    "pop":   (["-f", "lavfi", "-i", "aevalsrc=0.5*sin(2*PI*620*t)*exp(-16*t):duration=0.3:sample_rate=48000"], "0.3"),
    "whoosh":(["-f", "lavfi", "-i", "anoisesrc=d=0.45:c=white:r=48000", "-af", "bandpass=f=950,volume='0.55*sin(PI*t/0.45)':eval=frame"], "0.45"),
    "blip":  (["-f", "lavfi", "-i", "aevalsrc=0.16*sin(2*PI*(700+900*t)*t)*exp(-6*t):duration=0.35:sample_rate=48000"], "0.35"),
}
for name, (args, _) in SFX.items():
    run(["ffmpeg", "-y", "-v", "error", *args, "-ar", "48000", os.path.join(A, f"sfx_{name}.wav")])
placements = [("riser", B["mouth"] - 1.1), ("riser", B["exchange"] - 0.9), ("riser", B["counter"] - 1.0),
              ("pop", 0.15), ("pop", B["counter"] + 0.05), ("pop", DUR - 4.6),
              ("whoosh", B["gills"] - 0.3), ("whoosh", B["counter"] - 0.15),
              ("blip", B["mouth"] + 1.5), ("blip", B["exchange"] + 0.6), ("blip", B["exchange"] + 2.2)]
cmd = ["ffmpeg", "-y", "-v", "error"]
graph = ""
for i, (name, t) in enumerate(placements):
    cmd += ["-i", os.path.join(A, f"sfx_{name}.wav")]
    graph += f"[{i}:a]adelay={int(max(0,t)*1000)}:all=1,aformat=channel_layouts=stereo[s{i}];"
graph += "".join(f"[s{i}]" for i in range(len(placements))) + f"amix=inputs={len(placements)}:normalize=0,atrim=0:{DUR+1:.2f}[sx]"
cmd += ["-filter_complex", graph, "-map", "[sx]", "-ar", "48000", os.path.join(A, "sfx_track.wav")]

run(cmd)
run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-i", os.path.join(A, "bed.wav"), "-i", os.path.join(A, "sfx_track.wav"),
     "-filter_complex", "[0:a]asplit=2[vkey][vmix];[1:a][vkey]sidechaincompress=threshold=0.025:ratio=9:attack=25:release=280:makeup=2[bedduck];"
                        "[vmix][bedduck][2:a]amix=inputs=3:duration=first:normalize=0[mix]",
     "-map", "[mix]", "-ar", "48000", os.path.join(A, "mix.wav")])
run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(A, "mix.wav"), "-af",
     "pan=stereo|c0=c0|c1=c0,acompressor=threshold=-18dB:ratio=3:attack=10:release=200:makeup=2,alimiter=limit=0.84",
     "-ar", "48000", os.path.join(A, "comp.wav")])
lr = subprocess.run(["ffmpeg", "-i", os.path.join(A, "comp.wav"), "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True)
m = json.loads(lr.stderr[lr.stderr.rfind("{"):])
run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(A, "comp.wav"), "-af",
     f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
     f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
     "-ar", "48000", os.path.join(A, "mastered.wav")])
os.remove(os.path.join(A, "comp.wav"))
print(f"mix measured {m['input_i']} LUFS -> mastered -14 LUFS (ducked bed + SFX)")

# ---------------- 4. Procedural underwater animation (Pillow frames -> ffmpeg pipe) ----------------
from PIL import Image, ImageDraw, ImageFont
def fontfile(*pats):
    for pat in pats:
        h = [x for x in sorted(glob.glob(pat)) if not x.endswith(".woff")]
        if h: return h[0]
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_DISP = fontfile("/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf", "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf")
F_TEXT = fontfile("/usr/share/fonts/opentype/inter/Inter-Bold.otf")
FCACHE = {}
def F(size):
    if size not in FCACHE: FCACHE[size] = ImageFont.truetype(F_DISP if size >= 40 else F_TEXT, size)
    return FCACHE[size]

fx = np.linspace(0, 1, W)[None, :]; fy = np.linspace(0, 1, H)[:, None]
top = np.array([64, 165, 205], float); bot = np.array([7, 30, 72], float)
BG = ((top[None, None, :] * (1 - fy[:, :, None]) + bot[None, None, :] * fy[:, :, None]) * np.ones((1, W, 1))).astype(np.uint8)
VIG = (0.55 + 0.45 * (1 - ((fx - 0.5) ** 2 + (fy - 0.45) ** 2) * 1.6)).clip(0.45, 1.0)
rng = random.Random(42)
BUBBLES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 11), rng.uniform(14, 42)) for _ in range(36)]
PLANK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 20)) for _ in range(70)]
KELP = [(rng.uniform(14, 70), rng.uniform(0, 6)) for _ in range(5)] + [(W - rng.uniform(14, 70), rng.uniform(0, 6)) for _ in range(5)]
FLOW_OFF = [rng.uniform(0, 1) for _ in range(60)]
OX_OFF = [rng.uniform(0, 1) for _ in range(16)]

def envelope(t, a, b, fade=0.6):
    if t < a or t > b: return 0.0
    return max(0.0, min(1.0, (t - a) / fade, (b - t) / fade))

def ease_out(x): return 1 - (1 - x) ** 3

def draw(t):
    img = Image.fromarray(BG.copy())
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # god rays
    for i, rx in enumerate((180, 420, 700, 980)):
        sway = 26 * math.sin(t * 0.25 + i * 1.7)
        d.polygon([(rx + sway, 0), (rx + 90 + sway, 0), (rx + 260 + sway, H), (rx + 90 + sway, H)], fill=(170, 225, 255, 20))
    # distant rocks
    d.polygon([(0, H), (0, H - 60), (240, H - 110), (480, H - 55), (760, H - 95), (W, H - 60), (W, H)], fill=(10, 26, 48, 255))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)
    # plankton (parallax drift)
    for (x0, y0, sp) in PLANK:
        x = (x0 - t * sp) % W; y = y0 + 8 * math.sin(t * 0.7 + x0)
        d.ellipse([x, y, x + 3, y + 3], fill=(190, 225, 240))
    # kelp
    for (x0, ph) in KELP:
        pts = [(x0 + 18 * math.sin(y * 0.018 + t * 1.3 + ph), y) for y in range(H, 130, -36)]
        d.line(pts, fill=(24, 92, 58), width=6)
        for (lx, ly) in pts[1::3]:
            d.ellipse([lx - 11, ly - 5, lx + 11, ly + 5], fill=(32, 120, 70))
    # ambient bubbles
    for (x0, y0, r, sp) in BUBBLES:
        y = ((y0 - t * sp) % (H + 90)) - 45; x = x0 + 10 * math.sin(t * 2 + y0)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 235, 250), width=2)
        d.ellipse([x - r * 0.4, y - r * 0.45, x - r * 0.05, y - r * 0.1], fill=(220, 245, 255))

    # ---- fish ----
    cx = W * 0.40 + 54 * math.sin(t * 0.25); cy = H * 0.44 + 15 * math.sin(t * 0.8 + 1)
    breath = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.6)
    tail_wave = 17 * math.sin(t * 5.2)
    d.polygon([(cx - 205, cy), (cx - 335, cy - 105 + tail_wave), (cx - 335, cy + 105 + tail_wave)], fill=(217, 119, 6))
    d.polygon([(cx - 120, cy - 108), (cx + 30, cy - 168), (cx + 110, cy - 96)], fill=(245, 158, 11))
    d.ellipse([cx - 230, cy - 115, cx + 230, cy + 115], fill=(245, 158, 11))
    d.ellipse([cx - 190, cy + 10, cx + 210, cy + 118], fill=(252, 211, 106))
    for dx in (-46,):  # one clownfish band (second band removed: gill art lives there)
        pts_l, pts_r = [], []
        for k in range(13):
            yy = cy - 112 + k * (224 / 12)
            half = 112 * math.sqrt(max(0.0, 1 - ((dx) / 250) ** 2)) * math.sqrt(max(0.0, 1 - ((yy - cy) / 120) ** 2))
            pts_l.append((cx + dx - half * 0.28, yy)); pts_r.append((cx + dx + half * 0.28, yy))
        d.polygon(pts_l + pts_r[::-1], fill=(255, 255, 255))
    d.ellipse([cx + 150, cy - 56, cx + 196, cy - 10], fill=(255, 255, 255))
    d.ellipse([cx + 166, cy - 42, cx + 188, cy - 20], fill=(20, 20, 30))
    # mouth (opens with breath cycle) - big wedge at the front edge
    mx, my = cx + 224, cy + 18
    d.pieslice([mx - 34, my - 24 - breath * 22, mx + 30, my + 24 + breath * 22],
               start=-58 - breath * 34, end=58 + breath * 34, fill=(120, 40, 20))
    # gill cover + slits
    flare = breath * 10
    d.arc([cx + 8 + flare, cy - 108, cx + 150 + flare, cy + 108], start=278, end=82, fill=(180, 90, 10), width=9)
    env_ex = envelope(t, B["exchange"] - 0.5, B["counter"] - 0.4)
    for gi, gx in enumerate((cx + 28, cx + 48, cx + 68)):
        col = (110, 235, 255) if env_ex > 0 else (200, 110, 20)
        wd = 8 if env_ex > 0.3 else 5
        d.arc([gx, cy - 92 + gi * 8, gx + 64, cy + 92 - gi * 8], start=272, end=88, fill=col, width=wd)
    # blood vessels (countercurrent beat): red one way, blue the other, animated dashes
    env_cc = envelope(t, B["counter"] - 0.4, B["end"] - 0.6)
    if env_cc > 0:
        # blood (red) flows tail->gills (left->right); water (blue) flows gills->tail (right->left)
        for (yy, col, x_from, x_to) in ((cy + 52, (229, 57, 53), cx - 210, cx + 90), (cy + 78, (66, 165, 245), cx + 90, cx - 210)):
            sgn = 1 if x_to > x_from else -1
            for k in range(9):
                ph = (t * 0.9 + k / 9) % 1.0
                x = x_from + (x_to - x_from) * ph
                y = yy + 8 * math.sin(ph * 9 + t * 2)
                d.polygon([(x, y - 7), (x + 18 * sgn, y), (x, y + 7)], fill=col)
            d.line([(x_from, yy), (x_to, yy + 10 * math.sin(t * 2))], fill=col, width=5)
    # gill filaments glow during exchange
    if env_ex > 0:
        for k in range(11):
            yy = cy - 84 + k * 17
            d.line([(cx + 52, yy), (cx + 52 - 44 - 8 * math.sin(t * 3 + k), yy + 7)], fill=(120, 230, 255), width=3)
    d2 = ImageDraw.Draw(img)
    # flow particles: mouth -> gills -> out (mouth/gills beats)
    env_fl = envelope(t, B["mouth"] - 0.6, B["exchange"] + 2.5)
    if env_fl > 0:
        for off in FLOW_OFF:
            age = (t * 0.55 + off) % 1.0
            if age < 0.35:
                u = age / 0.35; x = (cx + 340) + (mx - (cx + 340)) * u; y = my + 30 * math.sin(u * 3)
            elif age < 0.8:
                u = (age - 0.35) / 0.45; x = mx + (cx + 60 - mx) * u; y = my + (cy + 6 - my) * u + 14 * math.sin(u * 7)
            else:
                u = (age - 0.8) / 0.2; x = cx + 60 + (-170) * u; y = cy + 6 + (86) * u
            a = env_fl * (1 - abs(age - 0.45) * 1.4)
            if a > 0.15:
                r = 4
                d2.ellipse([x - r, y - r, x + r, y + r], fill=(150, 225, 255))
    # O2 in (cyan) / CO2 out (gray) dots across gills
    if env_ex > 0:
        for i, off in enumerate(OX_OFF):
            cyc = (t * 0.62 + off) % 1.0
            gy = cy - 70 + (i % 8) * 20
            x1, y1 = cx + 118, gy; x2, y2 = cx + 52, gy + 14 * math.sin(t * 2 + i)
            xo, yo = x1 + (x2 - x1) * cyc, y1 + (y2 - y1) * cyc
            d2.ellipse([xo - 5, yo - 5, xo + 5, yo + 5], fill=(90, 220, 255))
            xc, yc = x2 + (x1 + 70 - x2) * cyc, y2 + (y1 - 30 - y2) * cyc
            d2.ellipse([xc - 5, yc - 5, xc + 5, yc + 5], fill=(170, 170, 180))

    # ---- labels with leader lines (target follows the fish) ----
    def label(t0, t1, text, tx, ty, target):
        e = envelope(t, t0, t1, 0.45)
        if e <= 0: return
        a = int(235 * e)
        fnt = F(30); tw = d2.textlength(text, font=fnt)
        bx, by = tx - tw / 2, ty
        d2.line([(tx, by + 18), target], fill=(255, 255, 255, a), width=3)  # line first, box covers its start
        d2.rounded_rectangle([bx - 18, by - 10, bx + tw + 18, by + 46], radius=14, fill=(6, 20, 36, a))
        d2.ellipse([target[0] - 6, target[1] - 6, target[0] + 6, target[1] + 6], fill=(255, 205, 80, a))
        d2.text((bx, by), text, font=fnt, fill=(255, 255, 255, a))
    # (RGBA fills on RGB image draw plain - blend look via dark colors is fine)
    label(B["mouth"], B["gills"] + 1.5, "MOUTH", cx + 300, cy - 190, (mx, my))
    label(B["gills"], B["exchange"] - 0.2, "GILLS: THIN FILAMENTS", cx - 40, cy - 215, (cx + 60, cy - 60))
    label(B["exchange"], B["counter"] - 0.3, "OXYGEN IN - CO2 OUT", cx - 30, cy + 172, (cx + 80, cy - 10))
    label(B["counter"], B["end"] - 2.5, "COUNTERCURRENT FLOW", cx - 30, cy + 172, (cx + 10, cy + 55))

    # ---- kinetic typography (stress beats only) ----
    def kinetic(t0, t1, lines, accent):
        e_in = ease_out(min(1.0, max(0.0, (t - t0) / 0.4)))
        e_out = min(1.0, max(0.0, (t1 - t) / 0.4))
        e = min(e_in, e_out)
        if e <= 0: return
        y = 96
        for txt, size, col in lines:
            sz = max(18, int(size * (0.55 + 0.45 * e)))
            fnt = F(sz); tw = d2.textlength(txt, font=fnt)
            yy = y + int((1 - e) * 26)
            d2.text(((W - tw) / 2 + 3, yy + 3), txt, font=fnt, fill=(0, 0, 0))
            d2.text(((W - tw) / 2, yy), txt, font=fnt, fill=col)
            y += sz + 14
    kinetic(0.0, B["mouth"] - 0.2, [("HOW DOES A FISH", 66, (255, 255, 255)), ("BREATHE UNDERWATER?", 66, (255, 205, 80))], None)
    kinetic(B["exchange"], B["counter"] - 0.4, [("OXYGEN INTO BLOOD", 58, (120, 230, 255))], None)
    kinetic(B["counter"], B["end"] - 2.2, [("COUNTERCURRENT EXCHANGE", 58, (255, 205, 80))], None)
    kinetic(B["end"] - 2.2, B["end"], [("BREATHE UNDERWATER", 62, (255, 255, 255))], None)

    # ---- beat chip top-left ----
    beats_seq = [(B["hook"], "THE QUESTION"), (B["mouth"], "1 - MOUTH"), (B["gills"], "2 - GILLS"),
                 (B["exchange"], "3 - GAS EXCHANGE"), (B["counter"], "4 - COUNTERCURRENT")]
    cur = beats_seq[0][1]
    for bt, name in beats_seq:
        if t >= bt: cur = name
    fnt = F(26); tw = d2.textlength(cur, font=fnt)
    d2.rounded_rectangle([28, 26, 28 + 36 + tw, 78], radius=16, fill=(6, 20, 36))
    d2.text((47, 38), cur, font=fnt, fill=(255, 255, 255))

    # ---- karaoke captions (single system, whisper-timed) ----
    chunks, curc = [], []
    for w in words:
        if curc and (len(curc) >= 4 or w["start"] - curc[0]["start"] > 1.4):
            chunks.append(curc); curc = []
        curc.append(w)
    if curc: chunks.append(curc)
    for ci, c in enumerate(chunks):
        endc = c[-1]["end"] + 0.15
        if ci + 1 < len(chunks): endc = min(endc, chunks[ci + 1][0]["start"])
        if c[0]["start"] - 0.03 <= t < endc:
            fnt = F(36)
            widths = [d2.textlength(w["w"] + " ", font=fnt) for w in c]
            total_w = sum(widths)
            x = (W - total_w) / 2; y = H - 92
            d2.rounded_rectangle([x - 20, y - 8, x + total_w + 20, y + 50], radius=14, fill=(4, 10, 20))
            for w, wd in zip(c, widths):
                col = (255, 255, 255) if w["end"] <= t else ((255, 215, 60) if w["start"] <= t else (140, 160, 175))
                d2.text((x, y), w["w"] + " ", font=fnt, fill=col)
                x += wd
            break
    arr = np.asarray(img).astype(np.float32) * VIG[:, :, None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))

if TEST:
    for tt in (1.5, B["mouth"] + 1.5, B["exchange"] + 1.5, B["counter"] + 1.5, DUR - 1.2):
        draw(tt).save(f"/tmp/opencode/fish_{tt:.1f}.png")
    print("test frames written"); sys.exit(0)

OUT = os.path.join(HERE, "FISH_BREATHES_UNDERWATER.mp4")
P = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                      "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", os.path.join(A, "mastered.wav"),
                      "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                      "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                      "-ar", "48000", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = int(DUR * FPS)
for i in range(n):
    P.stdin.write(draw(i / FPS).tobytes())
    if i % 150 == 0: print(f"frame {i}/{n}", flush=True)
P.stdin.close(); P.wait()
print("RENDERED", OUT, f"{os.path.getsize(OUT)/1e6:.0f} MB, {DUR:.1f}s")
