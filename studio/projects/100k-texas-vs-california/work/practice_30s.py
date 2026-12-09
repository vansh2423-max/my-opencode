#!/usr/bin/env python3
"""Practice clip v2 (ONE variable vs original): orig 0-30s untouched (1.0x, source
captions/graphic kept, no zoom/band/new captions) + ONE signaling chip overlay
at the $6,508 line + stereo loudness master. Voiceover-tool preview generated
separately so the voice can be judged as its own variable."""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "input", "100K_Texas_vs_California_16x9_FINAL.mp4")
OUT = os.path.join(HERE, "PRACTICE_30s_v2.mp4")

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit("FAILED " + cmd[0])
    return r

# 1) signaling chip (Pillow, transparent)
from PIL import Image, ImageDraw, ImageFont
def font(*p):
    for pat in p:
        h = [x for x in sorted(glob.glob(pat)) if not x.endswith(".woff")]
        if h: return h[0]
F = font("/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
         "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf")
img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
fb = ImageFont.truetype(F, 62)
x0, y0, w, h = 56, 672, 620, 128
d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=24, fill=(8, 12, 22, 222))
d.rounded_rectangle([x0, y0, x0 + 16, y0 + h], radius=8, fill=(255, 176, 0, 255))
d.text((x0 + 44, y0 + 30), "-$6,508 / YEAR", font=fb, fill=(255, 255, 255, 255))
chip = os.path.join(HERE, "chip_6508.png"); img.save(chip)

# 2) video pass: trim 0-30, one overlay window only
run(["ffmpeg", "-y", "-ss", "0", "-t", "30", "-i", SRC,
     "-loop", "1", "-t", "30", "-framerate", "30", "-i", chip,
     "-filter_complex", "[1:v]format=rgba,fade=t=in:st=11.3:d=0.25:alpha=1,fade=t=out:st=15.3:d=0.3:alpha=1[ov];"
                        "[0:v][ov]overlay=0:0:enable='between(t,11.3,15.6)',setsar=1[v]",
     "-map", "[v]", "-t", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
     "-pix_fmt", "yuv420p", os.path.join(HERE, "practice30_video.mp4")])

# 3) audio pass: stereo + two-pass loudnorm to -14 LUFS, TP -1.5
tmpwav = os.path.join(HERE, "practice30_audio.wav")
run(["ffmpeg", "-y", "-ss", "0", "-t", "30", "-i", SRC, "-vn",
     "-af", "pan=stereo|c0=c0|c1=c0,highpass=f=70", "-ar", "48000", tmpwav])
lr = subprocess.run(["ffmpeg", "-i", tmpwav, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True)
m = json.loads(lr.stderr[lr.stderr.rfind("{"):])
mastered = os.path.join(HERE, "practice30_mastered.wav")
run(["ffmpeg", "-y", "-i", tmpwav, "-af",
     f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
     f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
     "-ar", "48000", mastered])
print(f"audio: measured {m['input_i']} LUFS -> mastered -14 LUFS two-pass")

# 4) mux final practice clip
run(["ffmpeg", "-y", "-i", os.path.join(HERE, "practice30_video.mp4"), "-i", mastered,
     "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
     "-movflags", "+faststart", OUT])
print("PRACTICE CLIP:", OUT, f"{os.path.getsize(OUT)/1e6:.0f} MB")

# 5) voiceover-tool preview (separate variable: hear the channel voice)
script = os.path.join(HERE, "hook30_script.txt")
open(script, "w").write(
    "Same salary, same job, same $100,000. But in California, Maya keeps $72,672. "
    "In Texas, $79,180. That is a $6,508 difference, from one paycheck layer most people never look at. "
    "Today we trace both paychecks, line by line. Quick rules: 2026 rules, single filer, "
    "standard deduction, no pre-tax contributions. Your stub will differ. The structure will not.")
vo = os.path.join(HERE, "voiceover_preview30.mp3")
run([sys.executable, str(__import__("pathlib").Path(HERE).parents[3] / "tools" / "voiceover" / "generate_voiceover.py"),
     "--input", script, "--output", vo])
d_vo = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "csv=p=0", vo], capture_output=True, text=True).stdout)
print(f"voiceover preview: {vo} ({d_vo:.1f}s, channel_default voice)")

# 6) QC numbers, measured
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
     "stream=codec_type,width,height,channels:format=duration", "-of", "json", OUT],
     capture_output=True, text=True).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
print(f"QC video {v['width']}x{v['height']} duration {float(info['format']['duration']):.2f}s")
lr = subprocess.run(["ffmpeg", "-i", OUT, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True)
ln = json.loads(lr.stderr[lr.stderr.rfind("{"):])
print(f"QC loudness integrated={ln['input_i']} LUFS true_peak={ln['input_tp']} dBTP (target -14 / <=-1)")
for p in ["practice30_video.mp4", "practice30_audio.wav", "practice30_mastered.wav"]:
    os.remove(os.path.join(HERE, p))
print("intermediates deleted")
