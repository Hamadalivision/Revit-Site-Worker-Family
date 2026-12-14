"""Composite transparent Blender renders onto white; build contact sheets and turntable MP4s."""
import sys, os, glob, subprocess
from PIL import Image, ImageDraw, ImageFont

def white(src, dst, quality=None):
    im = Image.open(src).convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    im = bg.convert("RGB")
    if dst.lower().endswith(".jpg"): im.save(dst, quality=quality or 92)
    else: im.save(dst)
    return im

def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def sheet(paths, labels, dst, cols, cell_w):
    ims = []
    for p in paths:
        im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
        ims.append(bg.convert("RGB"))
    h = int(ims[0].height * cell_w / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGB", (cols * cell_w, rows * (h + 46)), "white"); d = ImageDraw.Draw(out); F = font(26)
    for i, (im, lb) in enumerate(zip(ims, labels)):
        x, y = (i % cols) * cell_w, (i // cols) * (h + 46)
        out.paste(im.resize((cell_w, h), Image.LANCZOS), (x, y + 46))
        w = d.textlength(lb, font=F); d.text((x + (cell_w - w) / 2, y + 10), lb, fill=(20, 30, 50), font=F)
    out.save(dst, quality=90)

def turntable(frames_dir, dst):
    tmp = frames_dir + "_w"; os.makedirs(tmp, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(frames_dir, "f*.png"))):
        white(f, os.path.join(tmp, os.path.basename(f)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "18", "-i", os.path.join(tmp, "f%03d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", dst], check=True)

def overview(front, back, dst, xs=(0.17, 0.52, 0.80)):
    """Lineup front and back with role labels, like the reference sheet."""
    F = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 46)
    rows = []
    for p in (front, back):
        im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
        rows.append(bg.convert("RGB"))
    W, H = rows[0].size
    out = Image.new("RGB", (W, H * 2 + 120), "white"); d = ImageDraw.Draw(out)
    out.paste(rows[0], (0, 120)); out.paste(rows[1], (0, 120 + H))
    labels = ["General Worker", "Guide (유도자)", "Signal Person (신호수)"]
    for x, lb in zip(xs, labels):
        w = d.textlength(lb, font=F); cx = int(W * x)
        d.rounded_rectangle((cx - w / 2 - 28, 22, cx + w / 2 + 28, 100), radius=14, fill=(24, 38, 64))
        d.text((cx - w / 2, 32), lb, fill="white", font=F)
    F3 = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 32)
    for x, lb in zip(xs, labels):  # back row is mirrored left-right
        w = d.textlength(lb, font=F3); cx = int(W * (1 - x)); y0 = 120 + H + 70
        d.rounded_rectangle((cx - w / 2 - 18, y0, cx + w / 2 + 18, y0 + 52), radius=12, fill=(24, 38, 64))
        d.text((cx - w / 2, y0 + 8), lb, fill="white", font=F3)
    F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    d.text((30, 120 + H + 20), "back view", fill=(90, 90, 90), font=F2); d.text((30, 140), "front view", fill=(90, 90, 90), font=F2)
    out.save(dst, quality=90)
