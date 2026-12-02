#!/usr/bin/env python3
"""Eneba screen-capture Short renderer (ViceHeatDaily).
spec: {"name":..., "shots":[{"img":"cap/x.jpg","cap":"TEXT","secs":5}], "music":"path"}
Each shot: phone screenshot scaled to 1080 wide, slow vertical pan, caption box,
@VICEHEATDAILY + #Ad tags. Ends with ene.ba/clip + CODE: CLIP end card.
"""
import json, subprocess, sys, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ANTON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Anton.ttf")
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_X = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(INTER_X):
    INTER_X = INTER_B

def font(p, s):
    return ImageFont.truetype(p, s)

def tags(d):
    f = font(ANTON, 34)
    d.text((40, H - 90), "@VICEHEATDAILY", font=f, fill="white", stroke_width=3, stroke_fill="black")
    tw = d.textlength("#Ad", font=f)
    d.rounded_rectangle((W - 40 - tw - 24, H - 96, W - 40, H - 42), 10, fill=(0, 0, 0))
    d.text((W - 40 - tw - 12, H - 90), "#Ad", font=f, fill="white")

def caption_overlay(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(ANTON, 76)
    lines = textwrap.wrap(text, 22)
    lh = 92
    boxh = lh * len(lines) + 40
    y0 = int(H * 0.60)
    widths = [d.textlength(l, font=f) for l in lines]
    bw = max(widths) + 70
    d.rounded_rectangle(((W - bw) / 2, y0, (W + bw) / 2, y0 + boxh), 22, fill=(18, 10, 40, 235))
    for i, l in enumerate(lines):
        d.text(((W - widths[i]) / 2, y0 + 18 + i * lh), l, font=f, fill=(255, 214, 64) if i == 0 and len(lines) > 1 and False else "white")
    tags(d)
    im.save(path)

def shot(img, cap, secs, out, idx):
    src = Image.open(img).convert("RGB")
    sh = int(src.height * W / src.width)
    big = src.resize((W, sh), Image.LANCZOS)
    bp = out + f"_bg{idx}.png"
    big.save(bp)
    ov = out + f"_ov{idx}.png"
    caption_overlay(cap, ov)
    travel = max(0, sh - H)
    # ease pan from top to bottom, slight
    crop = f"crop={W}:{H}:0:'min({travel},{travel}*t/{secs})'"
    mp4 = out + f"_s{idx}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", str(secs), "-i", bp,
                    "-loop", "1", "-framerate", str(FPS), "-t", str(secs), "-i", ov,
                    "-filter_complex", f"[0]{crop},setsar=1[b];[b][1]overlay=0:0,format=yuv420p",
                    "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", mp4], check=True)
    return mp4

def endcard(last_img, out, secs=3.5):
    src = Image.open(last_img).convert("RGB")
    sh = int(src.height * W / src.width)
    bg = src.resize((W, sh), Image.LANCZOS).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(22))
    dark = Image.new("RGB", (W, H), (20, 10, 50))
    bg = Image.blend(bg, dark, 0.55)
    d = ImageDraw.Draw(bg)
    fa = font(ANTON, 96)
    t = "GO TO"
    d.text(((W - d.textlength(t, font=fa)) / 2, 560), t, font=fa, fill="white")
    fb = font(INTER_X, 128)
    t = "ene.ba/clip"
    d.text(((W - d.textlength(t, font=fb)) / 2, 690), t, font=fb, fill=(255, 214, 64))
    d.rounded_rectangle((210, 880, 870, 1060), 26, fill="white")
    fc = font(ANTON, 110)
    t = "CODE: CLIP"
    d.text(((W - d.textlength(t, font=fc)) / 2, 895), t, font=fc, fill=(25, 15, 70))
    fd = font(INTER_B, 44)
    for i, t in enumerate(["5% off - only works via the link", "Prices change, so check your region"]):
        d.text(((W - d.textlength(t, font=fd)) / 2, 1110 + i * 62), t, font=fd, fill="white")
    tags(d)
    p = out + "_end.png"
    bg.save(p)
    mp4 = out + "_end.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", str(secs), "-i", p,
                    "-vf", "format=yuv420p", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", mp4], check=True)
    return mp4, secs

def main(spec_path, outdir):
    spec = json.load(open(spec_path))
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, "_w_" + spec["name"])
    parts, total = [], 0
    for i, s in enumerate(spec["shots"]):
        parts.append(shot(s["img"], s["cap"], s["secs"], work, i)); total += s["secs"]
    e, es = endcard(spec["shots"][-1]["img"], work); parts.append(e); total += es
    lst = work + "_list.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    final = os.path.join(outdir, spec["name"] + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-ss", str(spec.get("music_start", 0)), "-i", spec["music"],
                    "-filter_complex", f"[1:a]volume=0.55,afade=t=out:st={total-1.2}:d=1.2[a]",
                    "-map", "0:v", "-map", "[a]", "-t", str(total), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", final], check=True)
    for f in os.listdir(outdir):
        if f.startswith("_w_" + spec["name"]):
            os.remove(os.path.join(outdir, f))
    print(final, total)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
