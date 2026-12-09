#!/usr/bin/env python3
"""
Professional Editing Studio — proof pipeline.
Generates original gradient assets (Pillow), neural voiceover (edge-tts),
assembles timed segments with zoompan + fades + burned captions (FFmpeg),
mixes a generated music bed under voice, loudness-masters to -14 LUFS,
and exports ready-to-upload 16:9 + 9:16 masters, a thumbnail, and an SRT.

Swap SEGMENTS for your real script/footage beats. Licensed stock clips can
replace the generated backgrounds (same filter chain, -loop image -> -i clip).
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output");   ASSETS = os.path.join(ROOT, "assets")
TMP = "/tmp/opencode/editing_demo"
os.makedirs(OUT, exist_ok=True); os.makedirs(ASSETS, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FPS = 30

SEGMENTS = [
    dict(voice="Stop scrolling. This entire video was edited entirely by code. No timeline. No mouse.",
         caption="Edited entirely by code.\nNo timeline. No mouse.",
         title="EDITED BY CODE", sub="No timeline. No mouse.", palette=(18, 24, 64, 14, 145, 160)),
    dict(voice="Assembled. Captioned. Mixed. Loudness mastered. Exported for every platform.",
         caption="Assembled. Captioned. Mixed.\nExported for every platform.",
         title="THE FULL PIPELINE", sub="Assembled  •  Captioned  •  Mixed", palette=(64, 16, 64, 200, 90, 60)),
    dict(voice="Give me your footage and your script. I will return a masterpiece, ready to upload.",
         caption="Your footage + script in.\nReady-to-upload masterpiece out.",
         title="READY TO UPLOAD", sub="16:9  •  9:16  •  Captions  •  Thumbnail", palette=(8, 60, 48, 20, 160, 140)),
]

def run(cmd, **kw):
    print("+", " ".join(cmd[:6]), "..."); r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(f"FAILED: {cmd[0]}")
    return r

def dur_of(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    return float(r.stdout.strip())

def font(*patterns):
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        hits = [h for h in hits if not h.endswith(".woff")]
        if hits: return hits[0]
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

F_TITLE = font("/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf",
               "/usr/share/fonts/opentype/inter/Inter-Bold.otf")
F_TEXT  = font("/usr/share/fonts/opentype/inter/Inter-Regular.otf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
print("Fonts:", F_TITLE, "|", F_TEXT)

# ---- 1. Voiceover per segment (edge-tts; falls back to a tone slate) ----
voice_wavs, seg_durs, tts_ok = [], [], True
for i, s in enumerate(SEGMENTS):
    mp3, wav = f"{TMP}/voice{i}.mp3", f"{TMP}/voice{i}.wav"
    try:
        run([sys.executable, "-m", "edge_tts", "--voice", "en-US-ChristopherNeural",
             "--text", s["voice"], "--write-media", mp3])
    except SystemExit:
        tts_ok = False
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
             "-ar", "48000", "-ac", "1", mp3])
    run(["ffmpeg", "-y", "-i", mp3, "-ar", "48000", "-ac", "1", wav])
    d = dur_of(wav) + 0.35                      # tail pause belongs to this segment
    voice_wavs.append(wav); seg_durs.append(d); s["start"] = sum(seg_durs[:-1])
    print(f"segment {i}: voice {d-0.35:.2f}s (+0.35s pause)")

# silence pads + concat narration track
run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.35", f"{TMP}/silence.wav"])
chain = []
for w in voice_wavs: chain += ["-i", w, "-i", f"{TMP}/silence.wav"]
run(["ffmpeg", "-y", *chain, "-filter_complex",
     "".join(f"[{i*2}][{i*2+1}]" for i in range(len(voice_wavs))) + f"concat=n={len(voice_wavs)*2}:v=0:a=1[v]",
     "-map", "[v]", f"{TMP}/narration.wav"])
total = round(sum(seg_durs), 3)

# ---- 2. Generated music bed (soft chord pad, placeholder you replace with licensed music) ----
run(["ffmpeg", "-y", "-f", "lavfi", "-i",
     "aevalsrc=0.20*sin(2*PI*220*t)+0.16*sin(2*PI*277.18*t)+0.16*sin(2*PI*329.63*t):duration="
     + str(total + 1) + ":sample_rate=48000", "-af", "lowpass=f=900,volume=0.35",
     f"{TMP}/music.wav"])

# ---- 3. Backgrounds (Pillow gradients + soft circles) ----
from PIL import Image, ImageDraw
def background(palette, w, h, path):
    import numpy as np  # smooth per-pixel diagonal gradient (no banding)
    r1, g1, b1, r2, g2, b2 = palette
    fx = np.linspace(0, 1, w)[None, :]; fy = np.linspace(0, 1, h)[:, None]
    c = 1 - (fx + fy) / 2
    arr = np.stack([r1*c + r2*(1-c), g1*c + g2*(1-c), b1*c + b2*(1-c)], axis=2)
    img = Image.fromarray(arr.astype("uint8"), "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, rr in [(w*0.85, h*0.18, w*0.16), (w*0.12, h*0.85, w*0.11)]:
        d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], fill=(255, 255, 255, 26))
    img.save(path)

# ---- 3b. Mastering chain: compress (tame crest) -> limit (-1 dBTP) -> measure -> two-pass loudnorm to -14 LUFS ----
# Why: raw voice crest (~18 dB) makes -14 LUFS impossible under a -1 dBTP ceiling with gain alone.
run(["ffmpeg", "-y", "-i", f"{TMP}/narration.wav", "-i", f"{TMP}/music.wav", "-filter_complex",
     "[1:a]volume=0.16[mus];[0:a][mus]amix=inputs=2:duration=first[mix]", "-map", "[mix]",
     "-ar", "48000", f"{TMP}/mix.wav"])
run(["ffmpeg", "-y", "-i", f"{TMP}/mix.wav", "-af",
     "acompressor=threshold=-18dB:ratio=3:attack=10:release=200:makeup=2,alimiter=limit=0.84",
     "-ar", "48000", "-ac", "2", f"{TMP}/comp.wav"])
_lr = subprocess.run(["ffmpeg", "-i", f"{TMP}/comp.wav", "-vn", "-af", "loudnorm=print_format=json",
                      "-f", "null", "-"], capture_output=True, text=True)
_m = json.loads(_lr.stderr[_lr.stderr.rfind("{"):])
run(["ffmpeg", "-y", "-i", f"{TMP}/comp.wav", "-af",
     f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={_m['input_i']}:measured_TP={_m['input_tp']}:"
     f"measured_LRA={_m['input_lra']}:measured_thresh={_m['input_thresh']}:offset={_m['target_offset']}:linear=true",
     "-ar", "48000", "-ac", "2", f"{TMP}/mastered.wav"])
print(f"compressed mix measured {_m['input_i']} LUFS / TP {_m['input_tp']} dBTP -> mastered at -14 LUFS (two-pass)")

# ---- 4. Render each aspect: zoompan stills + fades + burned captions ----
def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "")
def render(w, h, suffix, bitrate):
    tag = "16x9" if w > h else "9x16"
    scale = w / 1920.0
    if w > h:
        title_fs, sub_fs, cap_fs = max(28, int(96*scale)), max(24, int(44*scale)), max(30, int(52*scale))
    else:
        title_fs, sub_fs, cap_fs = int(110*scale), int(44*scale), int(52*scale)
    title_y = int(h*0.36); sub_y = title_y + title_fs + int(30*scale) + 10
    cap_y = h - int(h*0.22) if w > h else h - int(h*0.30)
    segs = []
    for i, s in enumerate(SEGMENTS):
        bg = f"{TMP}/bg_{tag}_{i}.png"; background(s["palette"], w, h, bg)
        frames = int(seg_durs[i] * FPS)
        zoom = f"zoompan=z='1+0.07*on/{frames}':d={frames}:s={w}x{h}:fps={FPS}"
        texts = [
            f"drawtext=fontfile={esc(F_TITLE)}:text='{esc(s['title'])}':fontsize={title_fs}:fontcolor=white:x=(w-text_w)/2:y={title_y}:borderw=2:bordercolor=black@0.35",
            f"drawtext=fontfile={esc(F_TEXT)}:text='{esc(s['sub'])}':fontsize={sub_fs}:fontcolor=white@0.92:x=(w-text_w)/2:y={sub_y}:borderw=2:bordercolor=black@0.35",
        ]
        for j, line in enumerate(s["caption"].split("\n")):
            texts.append(f"drawtext=fontfile={esc(F_TEXT)}:text='{esc(line)}':fontsize={cap_fs}:fontcolor=white:x=(w-text_w)/2:y={cap_y + j*(cap_fs+14)}:box=1:boxcolor=black@0.55:boxborderw=14")
        vf = ",".join([zoom] + texts + [f"fade=t=in:st=0:d=0.3,fade=t=out:st={max(0,seg_durs[i]-0.3):.2f}:d=0.3"])
        seg = f"{TMP}/seg_{tag}_{i}.mp4"
        run(["ffmpeg", "-y", "-loop", "1", "-i", bg, "-filter_complex", f"[0:v]{vf}[v]",
             "-map", "[v]", "-t", str(seg_durs[i]), "-r", str(FPS), "-c:v", "libx264",
             "-preset", "medium", "-pix_fmt", "yuv420p", seg])
        segs.append(seg)
    lst = f"{TMP}/list_{tag}.txt"
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    master = os.path.join(OUT, f"demo_master_{suffix}.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{TMP}/mastered.wav",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-b:v", bitrate,
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
         "-movflags", "+faststart", "-video_track_timescale", "30000", master])
    return master

masters = [render(1920, 1080, "16x9_1920x1080", "10M"),
           render(1080, 1920, "9x16_1080x1920", "10M")]

# ---- 5. Thumbnail (1280x720) + SRT sidecar ----
from PIL import ImageFont
tw, th = 1280, 720
thumb = f"{TMP}/thumb_bg.png"; background((18, 24, 64, 14, 145, 160), tw, th, thumb)
im = Image.open(thumb); d = ImageDraw.Draw(im)
big = ImageFont.truetype(F_TITLE, 118); small = ImageFont.truetype(F_TEXT, 36)
d.text((60, 150), "EDITED\nBY CODE.", font=big, fill="white", stroke_width=2, stroke_fill=(0, 0, 0))
d.rounded_rectangle([60, 470, 640, 540], radius=18, fill=(255, 90, 40))
d.text((85, 485), "FFmpeg  •  MoviePy  •  TTS", font=small, fill="white")
d.text((60, 600), "Ready-to-upload master — proof render", font=small, fill=(255, 255, 255, 220))
im.save(os.path.join(OUT, "demo_thumbnail_1280x720.png"))

def tc(sec):
    ms = int(round(sec * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open(os.path.join(OUT, "demo_captions.srt"), "w") as f:
    for i, s in enumerate(SEGMENTS):
        f.write(f"{i+1}\n{tc(s['start'])} --> {tc(s['start']+seg_durs[i])}\n{s['caption']}\n\n")

# ---- 6. QC report (measured, not claimed) ----
print("\n===== QC REPORT (measured) =====")
for m in masters:
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1", m]) if False else None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,codec_name:format=duration",
                        "-of", "json", m], capture_output=True, text=True)
    info = json.loads(r.stdout)
    v = next(x for x in info["streams"] if x["codec_type"] == "video")
    print(f"{os.path.basename(m)}: {v['width']}x{v['height']} {v['codec_name']} "
          f"duration={float(info['format']['duration']):.2f}s TTS={'edge-tts' if tts_ok else 'TONE FALLBACK'}")
    lr = subprocess.run(["ffmpeg", "-i", m, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True)
    ln = json.loads(lr.stderr[lr.stderr.rfind("{"):])
    print(f"  loudness: integrated={ln['input_i']} LUFS  true_peak={ln['input_tp']} dBTP  (target -14 LUFS / -1 dBTP)")
print("Outputs:", sorted(os.listdir(OUT)))
