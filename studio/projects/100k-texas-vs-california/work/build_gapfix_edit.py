#!/usr/bin/env python3
"""
Gapfix re-edit of 100K_Texas_vs_California_16x9_FINAL.mp4 (1.0x, captions KEPT untouched).

Fixes every item in GAP_AUDIT_v2.md (P0/P1) + measured audio flags:
 - Spoken numbers that were never shown get a source-style card (or in-world canvas fill)
   timed to the spoken beat: federal/FICA stacks, $20820->$79180 equation, monthly/biweekly,
   CA $5,208 vs TX $0, marginal-vs-effective, SDI whiteboard + maths, equation build,
   monthly gap/5-year, 40c breakdown, gross-up question, property-tax clawback,
   owner/renter, two-column papers, cost-of-living scale, 3-step trace, negotiating
   floor, caveats, recap, CTA prompt. No overlay overlaps an existing source card
   (windows verified by 1s dark-card scan) and none covers the burned captions
   (all cards end above y=950; captions sit ~y980+).
 - Blender 3D hero bars (blender_overlays.py, transparent) at the 3 beats the user
   asked for: federal $13,170 (0:33), FICA stack (0:48), CA+SDI equation (2:43).
   Backing panels keep white labels legible over bright desk shots.
 - Audio: NO speed change (sync/prosody preserved), NO makeup-gain loudnorm slam.
   Gentle comp (no makeup) -> macro segment gain rides at sentence pauses ->
   limiter ceiling -1.5 dBTP, linear gain trimmed to ~-15 LUFS. Stereo dual-mono.
Stages: assets | segments | concat | audio1 | audio2 | mux | all
Usage: python3 build_gapfix_edit.py all
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "input", "100K_Texas_vs_California_16x9_FINAL.mp4")
OUT = os.path.join(PROJ, "output")
TMP = "/tmp/opencode/gapfix"
ASSETS = os.path.join(TMP, "assets"); SEGS = os.path.join(TMP, "segs")
FINAL = os.path.join(OUT, "TEXAS_CALIFORNIA_GAPFIX_FINAL.mp4")
DUR = 435.667
FPS = 30

def run(cmd, quiet=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit("FAILED " + " ".join(cmd[:6]))
    return r

def font(*pats):
    hits = [h for h in sorted(glob.glob(pats[0])) if not h.endswith(".woff")] if len(pats) == 1 else []
    if not hits:
        for p in pats:
            hits = [h for h in sorted(glob.glob(p)) if not h.endswith(".woff")]
            if hits: break
    if not hits: sys.exit("font not found: %s" % (pats,))
    return hits[0]

F_DISP = font("/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
              "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf")
F_BOLD = font("/usr/share/fonts/opentype/inter/Inter-Bold.otf")
F_REG = font("/usr/share/fonts/opentype/inter/Inter-Regular.otf")

from PIL import Image, ImageDraw, ImageFont
AMBER = (255, 176, 0); TEAL = (45, 212, 191); RED = (255, 96, 96)
BLUE = (110, 180, 255); GREY = (190, 200, 210); WHITE = (255, 255, 255)

def fit(draw, text, path, size, maxw):
    while size > 24:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= maxw: return f
        size -= 2
    return ImageFont.truetype(path, size)

# card spec: (start, end, pos, accent, title, big, sub, style)  style in {"dark","board"}
# pos: "bl","br","tl","tr","ct" or (x,y) tuple. Segment assigned by start time.
CARDS = [
    # ---- Seg A (0-92.2) ----
    (17.5, 21.3, "bl", TEAL, "TRACE BOTH PAYCHECKS", "Texas \u2194 California", "Line by line \u2014 same $100,000 salary", "dark"),
    (21.5, 25.9, "bl", AMBER, "QUICK RULES \u00b7 2026", "Single filer \u00b7 standard deduction", "No pre-tax contributions", "dark"),
    (38.2, 42.4, "bl", TEAL, "WHY IDENTICAL?", "Federal brackets are national", "Standard deduction too \u2014 same in both states", "dark"),
    (56.2, 60.6, "bl", AMBER, "FICA TOTAL", "6.2% + 1.45% = 7.65%", "$6,200 + $1,450 = $7,650 \u2014 unchanged", "dark"),
    (63.0, 66.0, "bl", TEAL, "STACK THE LAYERS", "$100,000 \u2212 $13,170 \u2212 $7,650", "= $79,180 in BOTH states", "dark"),  # ends before source AFTER-FEDERAL card (~66.4)
    (76.4, 82.2, "bl", AMBER, "PER PAYCHECK", "$6,598 / month", "$3,045 every biweekly paycheck", "dark"),
    # ---- Seg B (92.2-228.3) ----
    (92.4, 96.8, "bl", RED, "LAYER 3", "The only layer that moves", "CA has 2 tax layers \u00b7 TX has 0 on wages", "dark"),
    (100.0, 104.6, "bl", RED, "CALIFORNIA INCOME TAX", "\u2248 \u2212$5,208 / year", "Texas on wages: $0", "dark"),
    (110.4, 115.8, "bl", AMBER, "PROGRESSIVE \u2260rig FLAT", "Marginal 9.3% \u00b7 Effective ~5.2%", "Only top dollars face 9.3%", "dark"),
    (122.4, 127.2, "bl", RED, "WITHHOLDING", "CA \u2212$5,208 \u00b7 TX $0", "No state withholding line in Texas", "dark"),
    (144.8, 148.6, (980, 165), (40, 40, 40), "", "SDI", "State Disability Insurance", "board"),  # whiteboard shot starts 144.6; face shot before -> delay (QC2 D2)
    (153.0, 158.6, "bl", AMBER, "SDI MATHS", "1.3% \u00d7 $100,000 = $1,300/yr", "$50 gone every biweekly paycheck", "dark"),
    # QC2 D3: source already shows THE GAP $542/mo, ~$250/paycheck, $32,540/5yrs card at
    # 179-183 (BL). Only the two monthly amounts are missing -> TR card opposite the source card.
    (178.7, 183.6, "tr", TEAL, "MONTHLY TAKE-HOME", "TX $6,598 \u00b7 CA $6,056", "Before housing costs", "dark"),
    (199.0, 204.4, "bl", WHITE, "THE RAISE QUESTION", "How much must CA pay?", "Not just $6,508 more gross", "dark"),
    (205.3, 209.7, "bl", AMBER, "NEXT DOLLAR IN CA", "\u2248 40\u00a2 taxed", "\u2248 60\u00a2 kept", "dark"),
    (210.0, 215.7, "bl", AMBER, "40\u00a2 BREAKDOWN", "22\u00a2 + 9.3\u00a2 + 7.65\u00a2 + 1.3\u00a2", "Federal \u00b7 State \u00b7 FICA \u00b7 SDI", "dark"),
    # ---- Seg C (228.3-end) ----
    (232.9, 237.4, "bl", RED, "PLOT TWIST", "Property tax claws back", "\u2248 $3,000\u2013$4,000 a year in Texas", "dark"),
    (237.6, 242.6, "bl", AMBER, "PROPERTY-TAX RATES", "TX ~1.6% \u00b7 CA ~0.6\u20130.8%", "Effective rates \u2014 ballpark", "dark"),
    # QC2 D4: source already shows PROPERTY TAX $400K HOME card at ~246.5-249.8 -> no duplicate.
    (254.4, 258.8, "bl", TEAL, "THE CLAWBACK", "\u2248 $3,000\u2013$4,000 back", "\u2014 only if you own property", "dark"),
    (260.6, 265.8, "bl", WHITE, "THE OTHER SIDE", "Renters flip it again", "Landlords price their tax into rent", "dark"),
    (303.0, 308.8, "bl", AMBER, "COST OF LIVING", "Can dwarf the $542/mo gap", "Housing \u00b7 insurance \u00b7 utilities \u00b7 commute", "dark"),
    (318.0, 323.8, "bl", TEAL, "YOUR TRACE \u00b7 STEP 1", "Find the 3 lines", "Federal \u00b7 FICA \u00b7 any state/SDI line", "dark"),
    (325.9, 330.2, "bl", TEAL, "STEP 2", "Write three numbers", "Gross \u2192 federal+FICA \u2192 state layer", "dark"),
    (330.4, 334.6, "bl", TEAL, "STEP 3", "The distance = your gap", "Between layer 2 and layer 3", "dark"),
    (342.2, 347.6, "bl", AMBER, "NEGOTIATING FLOOR", "\u2248 +$11,000 more gross", "~$111K in CA matches TX take-home", "dark"),
    (352.0, 357.8, "bl", WHITE, "2026 BALLPARKS", "Single filer \u00b7 no pre-tax", "Standard deduction assumed", "dark"),
    (358.0, 363.2, "bl", WHITE, "YOUR NUMBERS MOVE", "Credits \u00b7 401(k) \u00b7 city tax", "Filing status changes the lines", "dark"),
    (363.4, 368.0, "bl", WHITE, "VERIFY", "Your stub beats every calculator", "State tax agency + IRS schedules", "dark"),
    (373.4, 379.4, "bl", TEAL, "ONE LAYER", "$6,508/yr on the stub", "Same job \u00b7 same salary \u00b7 two states", "dark"),
    (384.0, 389.3, "bl", WHITE, "THE VERDICT", "TX wins paycheck \u00b7 CA wins elsewhere", "Both statements are true at once", "dark"),
    (400.8, 406.8, "bl", AMBER, "NEXT EPISODE", "$30K \u00b7 $50K \u00b7 $150K", "Watch the gap change shape", "dark"),
    (409.5, 416.5, "ct", TEAL, "YOUR TURN", "Your state + salary", "Closest match gets traced next", "dark"),
]
# fix accidental token in one title (kept explicit for QC diffing)
CARDS = [(s, e, p, a, t.replace("PROGRESSIVE \u2260rig FLAT", "PROGRESSIVE, NOT FLAT"), b, u, st) for (s, e, p, a, t, b, u, st) in CARDS]

# QC2 D5: pinned-paper fills DELETED — the corkboard shot (283-291) is already covered by
# the source paycheck-column card, and at 293+ the shot is a wide room (no papers to fill).
PAPERS = []

# Blender scenes: (start, end, frames_dir, box(x,y,w,h), backing=True)
BLENDER = [
    (32.9, 37.9, "/tmp/opencode/blender_test", (60, 430, 1020, 574)),   # federal
    (48.2, 54.2, "/tmp/opencode/blender_fica", (60, 400, 1020, 574)),   # fica
    (162.6, 167.8, "/tmp/opencode/blender_eq", (500, 430, 920, 518)),   # equation: desk shot starts 162.4; ends before source equation card ~168 (QC2 D7)
]
SEGMENTS = [(0.0, 92.2), (92.2, 228.3), (228.3, DUR)]

def seg_of(t):
    for i, (a, b) in enumerate(SEGMENTS):
        if a <= t < b: return i
    return len(SEGMENTS) - 1

def card_png(idx, accent, title, big, sub, style, maxw=940):
    board = style == "board"
    tmp = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    fT = ImageFont.truetype(F_BOLD, 30) if title else None
    fB = fit(d, big, F_DISP, 60, maxw)
    fS = fit(d, sub, F_BOLD, 36, maxw)
    tw = d.textlength(big, font=fB)
    sw = d.textlength(sub, font=fS)
    w = int(max(tw, sw, d.textlength(title, font=fT) if title else 0) + 110)
    lh = 44 if title else 10
    h = int(30 + lh + fB.size + 16 + fS.size + 30)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    fill = (244, 244, 240, 242) if board else (10, 14, 18, 218)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=fill)
    d.rounded_rectangle([0, 0, 14, h - 1], radius=7, fill=(*accent, 255))
    x = 42; y = 24
    if title:
        d.text((x, y), title, font=fT, fill=accent if not board else (90, 90, 90, 255)); y += lh
    d.text((x, y), big, font=fB, fill=(20, 20, 20, 255) if board else (255, 255, 255, 255)); y += fB.size + 10
    d.text((x, y), sub, font=fS, fill=(60, 60, 60, 255) if board else (208, 214, 220, 255))
    p = os.path.join(ASSETS, f"card_{idx:02d}.png"); img.save(p)
    return p, w, h

def panel_png(name, x, y, w, h):
    # QC2 D1/D6: inset backing to the bars/text content area only (16%/14% margins) —
    # a full-box panel clipped faces in close-up shots.
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    px, py, pw, ph = x + 0.16 * w, y + 0.14 * h, 0.68 * w, 0.72 * h
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=26, fill=(8, 10, 14, 150))
    p = os.path.join(ASSETS, f"panel_{name}.png"); img.save(p); return p

def pos_xy(pos, w, h):
    if isinstance(pos, tuple): return pos
    return {"bl": (60, 950 - h), "br": (1920 - w - 60, 950 - h),
            "tl": (60, 70), "tr": (1920 - w - 60, 70),
            "ct": ((1920 - w) // 2, 950 - h)}[pos]

def stage_assets():
    os.makedirs(ASSETS, exist_ok=True)
    meta = {"cards": [], "blender": []}
    for i, (s, e, pos, acc, title, big, sub, style) in enumerate(CARDS):
        p, w, h = card_png(i, acc, title, big, sub, style)
        meta["cards"].append({"i": i, "start": s, "end": e, "pos": pos_xy(pos, w, h), "png": p})
    j = 0
    for k, (s, e, _pos, _t, _b, _acc) in enumerate(PAPERS):
        p2, w2, h2 = card_png(100 + k, _acc, _t, _b, "", "board", maxw=380)
        meta["cards"].append({"i": 100 + k, "start": s, "end": e, "pos": _pos, "png": p2})
    for k, (s, e, dname, box) in enumerate(BLENDER):
        p = panel_png(f"b{k}", *box)
        meta["cards"].append({"i": 200 + k, "start": s, "end": e, "pos": (0, 0), "png": p})
        meta["blender"].append({"k": k, "start": s, "end": e, "dir": dname, "box": box})
    json.dump(meta, open(os.path.join(TMP, "assets.json"), "w"), indent=1)
    # encode blender sequences (clone-hold last frames to each window length)
    for k, (s, e, dname, box) in enumerate(BLENDER):
        need = round((e - s) * FPS)
        have = len(glob.glob(os.path.join(dname, "frame_*.png")))
        hold = max(0.0, (need - have) / FPS)
        mov = os.path.join(ASSETS, f"blender_{k}.mov")
        run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
             "-i", os.path.join(dname, "frame_%04d.png"),
             "-vf", f"tpad=stop_mode=clone:stop_duration={hold:.3f},format=yuva444p10le",
             "-c:v", "prores_ks", "-profile:v", "4444", "-vendor", "apl0", mov])
        print("blender mov", k, f"have={have}f need={need}f hold={hold:.2f}s", flush=True)
    print("assets done:", len(meta["cards"]), "overlays,", len(meta["blender"]), "blender")

def stage_segments():
    meta = json.load(open(os.path.join(TMP, "assets.json")))
    os.makedirs(SEGS, exist_ok=True)
    for si, (sa, sb) in enumerate(SEGMENTS):
        slen = sb - sa; nframes = int(round(slen * FPS))
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{sa:.3f}", "-t", f"{slen:.3f}", "-i", SRC]
        items = []
        for c in meta["cards"]:
            if seg_of(c["start"]) == si:
                items.append({"kind": "png", **c})
        for b in meta["blender"]:
            if seg_of(b["start"]) == si:
                items.append({"kind": "blender", **b})
        items.sort(key=lambda z: z["start"])
        # inputs: pngs first (loop bounded), then blender movs with itsoffset
        nxt = 1; filters = []; prev = "0:v"; node = 0
        for it in items:
            a = it["start"] - sa; b = it["end"] - sa
            if it["kind"] == "png":
                cmd += ["-loop", "1", "-t", f"{slen:.3f}", "-framerate", str(FPS), "-i", it["png"]]
                idx = nxt; nxt += 1
                filters.append(f"[{idx}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.25:alpha=1,"
                               f"fade=t=out:st={max(a, b - 0.3):.2f}:d=0.3:alpha=1[ov{nxt}]")
                x, y = it["pos"]
                filters.append(f"[{prev}][ov{nxt}]overlay={x}:{y}:enable='between(t,{a:.2f},{b:.2f})'[v{nxt}]")
                prev = f"v{nxt}"
            else:
                bx, by, bw, bh = it["box"]
                # backing panel png was added as a png item with same window (i>=200): it precedes via sort stability? handle explicitly below
                cmd += ["-itsoffset", f"{a:.3f}", "-i", os.path.join(ASSETS, f'blender_{it["k"]}.mov')]
                idx = nxt; nxt += 1
                filters.append(f"[{idx}:v]scale={bw}:{bh},format=rgba,"
                               f"fade=t=in:st={a:.2f}:d=0.25:alpha=1,fade=t=out:st={max(a, b - 0.3):.2f}:d=0.3:alpha=1[ov{nxt}]")
                filters.append(f"[{prev}][ov{nxt}]overlay={bx}:{by}:enable='between(t,{a:.2f},{b:.2f})'[v{nxt}]")
                prev = f"v{nxt}"
        filters.append(f"[{prev}]setsar=1[vout]")
        segp = os.path.join(SEGS, f"seg{si}.mp4")
        cmd += ["-filter_complex", ";".join(filters), "-map", "[vout]", "-frames:v", str(nframes),
                "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-maxrate", "16M", "-bufsize", "32M",
                "-pix_fmt", "yuv420p", "-r", str(FPS), segp]
        print(f"render seg{si} {sa}-{sb}s frames={nframes} overlays={len(items)} ...", flush=True)
        run(cmd)
        print("  ->", segp, f"{os.path.getsize(segp)/1e6:.0f} MB", flush=True)

def stage_concat():
    lst = os.path.join(TMP, "concat.txt")
    with open(lst, "w") as f:
        for si in range(3): f.write(f"file '{os.path.join(SEGS, f'seg{si}.mp4')}'\n")
    out = os.path.join(TMP, "video_concat.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    d = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).stdout.strip()
    print("concat video:", out, "duration", d)

AUDIO_CHAIN = ("pan=stereo|c0=c0|c1=c0,highpass=f=70,"
               "acompressor=threshold=-18dB:ratio=1.6:attack=30:release=300:makeup=1,"
               "volume='if(lt(t,92.2),1.0,if(lt(t,228.3),0.92,if(lt(t,282.0),1.05,if(lt(t,348.0),0.95,1.0))))':eval=frame,"
               "alimiter=limit=0.84:level=false")

def loudness(p):
    r = run(["ffmpeg", "-i", p, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    return json.loads(r.stderr[r.stderr.rfind("{"):])

def stage_audio1():
    p1 = os.path.join(TMP, "audio_pass1.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-vn", "-af", AUDIO_CHAIN, "-ar", "48000", p1])
    m = loudness(p1); print("pass1:", m)
    gain = float(m["input_i"]) * -1 - 15.0  # move integrated to -15.0 (gain dB = target-current)
    gain = -15.0 - float(m["input_i"])
    tp = float(m["input_tp"]) + gain
    if tp > -1.5: gain = -1.5 - float(m["input_tp"])
    json.dump({"m": m, "gain_db": round(gain, 2)}, open(os.path.join(TMP, "audio_gain.json"), "w"))
    print("chosen linear gain dB:", round(gain, 2), "predicted TP:", round(float(m["input_tp"]) + gain, 2))

def stage_audio2():
    g = json.load(open(os.path.join(TMP, "audio_gain.json")))["gain_db"]
    p1 = os.path.join(TMP, "audio_pass1.wav"); p2 = os.path.join(TMP, "audio_master.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", p1, "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", p2])
    m = loudness(p2); print("FINAL AUDIO:", m)
    json.dump(m, open(os.path.join(TMP, "audio_final_loudness.json"), "w"))

def stage_mux():
    vid = os.path.join(TMP, "video_concat.mp4"); aud = os.path.join(TMP, "audio_master.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
         "-movflags", "+faststart", "-t", f"{DUR:.3f}", FINAL])
    print("FINAL:", FINAL, f"{os.path.getsize(FINAL)/1e6:.0f} MB")

if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("assets", "all"): stage_assets()
    if stage in ("segments", "all"): stage_segments()
    if stage in ("concat", "all"): stage_concat()
    if stage in ("audio1", "all"): stage_audio1()
    if stage in ("audio2", "all"): stage_audio2()
    if stage in ("mux", "all"): stage_mux()
    print("done:", stage)
