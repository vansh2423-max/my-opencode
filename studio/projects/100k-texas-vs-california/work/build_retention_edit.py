#!/usr/bin/env python3
"""
Retention re-edit of 100K_Texas_vs_California_16x9_FINAL.mp4 (7:15 -> ~6:44).

Creative system (see EDIT_PLAN in ../EDIT_DECISIONS.md):
 - 1.08x pitch-preserved speed-up (continuous TTS narration, no dead silences to cut)
 - Slow zoom punch-ins on hook / verdict / twist windows (pattern interrupts)
 - Huge timed stat overlays on the numbers the retention spine hinges on
 - Karaoke-highlight captions (ASS) large enough for muted/small-screen watching,
   covering the source's tiny burned captions
 - Audio: mono -> stereo dual-mono, gentle comp, limiter, loudnorm to -14 LUFS
Usage: python3 build_retention_edit.py [--test30]   (test30 = first 30s-of-source validate render)
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "input", "100K_Texas_vs_California_16x9_FINAL.mp4")
WORK = HERE
OUT = os.path.join(PROJ, "output")
SPEED = 1.08
TEST = "--test30" in sys.argv
os.makedirs(OUT, exist_ok=True)

def run(cmd):
    print("+", " ".join(cmd[:8]), "...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-4000:]); sys.exit("FAILED " + cmd[0])
    return r

def dur_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())

DUR = dur_of(SRC)
END = 30.0 if TEST else DUR
def ts(t): return t / SPEED  # original-timeline seconds -> sped-timeline seconds

def font(*pats):
    for pat in pats:
        hits = [h for h in sorted(glob.glob(pat)) if not h.endswith(".woff")]
        if hits: return hits[0]
    raise SystemExit(f"font not found: {pats}")
F_DISP = font("/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
              "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf")
F_TEXT = font("/usr/share/fonts/opentype/inter/Inter-Bold.otf")
F_REG = font("/usr/share/fonts/opentype/inter/Inter-Regular.otf")

# ---------------- timed stat overlays (original-timeline anchors) ----------------
# (anchor_start, seconds_visible, position, accent, big_text, sub_text, big_size)
OVERLAYS = [
    (11.4, 4.2, "bl", (255, 176, 0), "-$6,508 / YEAR", "ONE PAYCHECK LAYER MOST PEOPLE NEVER LOOK AT", 84),
    (70.2, 4.5, "tr", (45, 212, 191), "BOTH: $79,180", "IDENTICAL - UNTIL THE STATE LAYER", 74),
    (85.0, 4.5, "tl", (255, 176, 0), "WHERE DOES $6,500 VANISH?", "LAYER 3: THE ONLY LAYER THAT MOVES", 62),
    (122.3, 4.2, "tr", (255, 82, 82), "CALIFORNIA -$5,208", "TEXAS -$0 ON WAGES", 74),
    (152.7, 4.0, "tl", (255, 176, 0), "SDI: -$1,300 MORE", "THE HIDDEN CALIFORNIA LAYER", 74),
    (163.3, 4.5, "bl", (45, 212, 191), "$5,208 + $1,300 = $6,508", "THERE'S THE WHOLE GAP", 76),
    (216.4, 4.5, "tr", (45, 212, 191), "CA MUST PAY ~$111,000", "TO MATCH TEXAS TAKE-HOME PAY", 70),
    (232.8, 4.2, "tl", (255, 82, 82), "PLOT TWIST", "PROPERTY TAX CLAWS BACK $3-4K IN TEXAS", 84),
    (284.4, 4.5, "bl", (45, 212, 191), "PAYCHECK WINNER: TEXAS", "+$6,508/YR - TOTAL COST DEPENDS ON HOUSING", 66),
    (400.5, 4.5, "bl", (255, 176, 0), "NEXT: $30K / $50K / $150K", "SUBSCRIBE - TELL ME YOUR STATE + SALARY", 62),
    (424.9, 9.0, "ct", (45, 212, 191), "TEXAS $79,180 | CA $72,672", "THE DIFFERENCE WAS NEVER THE JOB", 70),
]

from PIL import Image, ImageDraw, ImageFont
def make_overlay(idx, pos, accent, big, sub, big_size):
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fb = ImageFont.truetype(F_DISP, big_size)
    fs = ImageFont.truetype(F_TEXT, 34)
    bw = int(d.textlength(big, font=fb)) + 130
    sw = int(d.textlength(sub, font=fs)) + 130
    bw = max(bw, sw, 560); bh = 168
    if pos == "tl": x0, y0 = 56, 48
    elif pos == "tr": x0, y0 = W - 56 - bw, 48
    elif pos == "bl": x0, y0 = 56, H - 345
    else: x0, y0 = (W - bw) // 2, 48  # ct
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=26, fill=(8, 12, 22, 222))
    d.rounded_rectangle([x0, y0, x0 + 18, y0 + bh], radius=9, fill=accent + (255,))
    d.text((x0 + 48, y0 + 26), big, font=fb, fill=(255, 255, 255, 255))
    d.text((x0 + 50, y0 + 26 + big_size + 22), sub, font=fs, fill=accent + (255,))
    p = os.path.join(WORK, f"overlay_{idx:02d}.png"); img.save(p); return p

overlay_inputs, overlay_nodes, ov_i = [], [], 1
for (a, vis, pos, acc, big, sub, bs) in OVERLAYS:
    if a > END: continue
    p = make_overlay(ov_i, pos, acc, big, sub, bs)
    overlay_inputs += ["-loop", "1", "-framerate", "30", "-i", p]
    s, e = ts(a), ts(min(a + vis, DUR))
    overlay_nodes.append((ov_i, s, e)); ov_i += 1

# ---------------- karaoke ASS captions from word timestamps ----------------
FIX = {"Buickly": "Biweekly", "buickly": "biweekly", "Fika": "FICA", "chever": "whichever",
       "bullparks": "ballparks", "clause": "claws"}
data = json.load(open(os.path.join(WORK, "transcript.json")))
words = []
for s in data["segments"]:
    for w in s["words"]:
        t = FIX.get(w["w"], w["w"])
        if t.startswith(",") and words:      # merge split numbers: $72 + ,672.
            words[-1]["w"] += t; words[-1]["end"] = w["end"]
        else:
            words.append({"w": t, "start": w["start"], "end": w["end"]})
chunks, cur = [], []
for w in words:
    if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.35 or w["start"] - cur[0]["start"] > 1.35):
        chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)

def ass_ts(t):
    ms = int(round(ts(t) * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h}:{m:02d}:{s:02d}.{ms:02d}"

with open(os.path.join(WORK, "retention.ass"), "w") as f:
    f.write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caps,Inter,54,&H00FFFFFF,&H0000FFFF,&H00000000,&H9A000000,-1,0,0,0,100,100,0,0,3,2,0,2,90,90,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for c in chunks:
        if c[0]["start"] > END + 1: continue
        kara = "".join("{\\kf%d}%s " % (max(5, int(round((w["end"] - w["start"]) * 100))), w["w"]) for w in c).strip()
        f.write(f"Dialogue: 0,{ass_ts(c[0]['start'])},{ass_ts(min(c[-1]['end'] + 0.22, DUR))},Caps,,0,0,0,,{kara}\n")

# ---------------- zoom punch-in segments (original timeline) ----------------
# Rendered piece-by-piece and concat-demuxed (robust pattern; split+trim+concat
# filter graphs deadlock on this FFmpeg build).
ZOOM = [(0, 17.4, 1.16), (66, 86, 1.13), (120, 142, 1.10), (161, 179, 1.13),
        (214, 230, 1.13), (232, 248, 1.12), (284, 300, 1.10), (373, 391, 1.12), (417, END, 1.10)]
bounds = sorted({0.0, END} | {b for a, b, _ in ZOOM for b in (a, b) if 0 < b < END})
pieces = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
def zoom_of(mid):
    for a, b, z in ZOOM:
        if a <= mid < b: return z
    return None

segdir = os.path.join(WORK, "test_segs" if TEST else "segs")
os.makedirs(segdir, exist_ok=True)
seg_list = os.path.join(segdir, "list.txt")
with open(seg_list, "w") as lf:
    for i, (a, b) in enumerate(pieces):
        seg = os.path.join(segdir, f"seg{i:02d}.mp4")
        vf = f"setpts=PTS/{SPEED:.4f},fps=30"
        z = zoom_of((a + b) / 2)
        if z:  # hard punch-in; upper-third crop keeps headroom on close-ups
            zw, zh = int(1920 * z) // 2 * 2, int(1080 * z) // 2 * 2
            vf += f",scale={zw}:{zh}:flags=lanczos,crop=1920:1080:{(zw-1920)//2}:{int((zh-1080)*0.35)}"
        vf += ",setsar=1,format=yuv420p"
        run(["ffmpeg", "-y", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", SRC,
             "-vf", vf, "-af", f"atempo={SPEED:.4f},pan=stereo|c0=c0|c1=c0",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-video_track_timescale", "30000", seg])
        lf.write(f"file '{seg}'\n")
        print(f"piece {i}: {a:.1f}-{b:.1f}s zoom={z}", flush=True)

# ---------------- finishing pass: overlays + karaoke captions + audio master ----------------
filters = []
prev = "0:v"
for (idx, s, e) in overlay_nodes:
    filters.append(f"[{idx}:v]format=rgba,fade=t=in:st={s:.2f}:d=0.25:alpha=1,fade=t=out:st={max(s, e-0.3):.2f}:d=0.3:alpha=1[ov{idx}]")
    filters.append(f"[{prev}][ov{idx}]overlay=0:0:enable='between(t,{s:.2f},{e:.2f})'[v{idx}]")
    prev = f"v{idx}"
ass_path = os.path.join(WORK, "retention.ass").replace("\\", "/").replace(":", "\\:")
filters.append(f"[{prev}]subtitles='{ass_path}'[vout]")
graph = ";".join(filters)

out_name = "test30.mp4" if TEST else "100K_RETENTION_EDIT_16x9.mp4"
out_path = os.path.join(WORK, out_name) if TEST else os.path.join(OUT, out_name)
cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", seg_list, *overlay_inputs,
       "-filter_complex", graph, "-map", "[vout]", "-map", "0:a",
       "-af", "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.84,loudnorm=I=-14:TP=-1.5:LRA=11",
       "-c:v", "libx264", "-preset", "fast" if TEST else "medium", "-crf", "16" if TEST else "17",
       "-b:v", "12M", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out_path]
open(os.path.join(WORK, "filtergraph.txt"), "w").write(graph)
run(cmd)
print("RENDERED", out_path, f"{os.path.getsize(out_path)/1e6:.0f} MB, duration {dur_of(out_path):.1f}s")
if not TEST:  # storage guard: segments are the #1 disk filler - delete after success
    import shutil; shutil.rmtree(segdir, ignore_errors=True); print("segments auto-deleted:", segdir)
