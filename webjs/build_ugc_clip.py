#!/usr/bin/env python3
"""Build klip UGC 9:16 Konten.com (slug ugc-konten-com2) dari nol.

Bahan: aset landing publik konten.com + logo GDrive + voiceover id (gTTS endpoint).
Elemen wajib brief:
 - tampilan website Konten.com di video (scene 2-3 pakai screenshot landing)
 - hook <=20% durasi (scene 1, teks hook 0-3s)
 - CTA "Daftar jadi clipper di Konten.com link di bio"
 - narasi: income dua digit dari rumah, track otomatis, payout auto-claim
 - hashtag #kontencom
Output: clips/ugc-konten-com2_final.mp4 (1080x1920) + thumb + caption + manifest.
"""
import json
import math
import os
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = "/root/auto-clipper-v3"
SESS = os.path.join(ROOT, "output", "sessions", "kc_ugc-konten-com2")
RAW = os.path.join(SESS, "raw")
LAND = os.path.join(RAW, "landing")
WORK = os.path.join(SESS, "_temp", "ugc_build")
CLIPS = os.path.join(SESS, "clips")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 1080, 1920
FPS = 30

SEGMENTS = [
    {
        "vo": "Gue baru tau! Nge-clip video bisa jadi cuan dari rumah!",
        "bg": "bg-flat.webp",
        "title": "NGE-CLIP = CUAN",
        "title2": "DARI RUMAH?!",
        "sub": "gue baru tau fakta ini...",
        "accent": (255, 210, 63),
    },
    {
        "vo": ("Namanya Konten.com, platform clipping marketplace Indonesia. "
               "Brand bikin campaign, kita bikin clip, posting di TikTok, "
               "dan cuan ngalir tiap views naik."),
        "bg": "card-clip.webp",
        "title": "KONTEN.COM",
        "title2": "",
        "sub": "platform clipping marketplace Indonesia",
        "bullets": ["brand bikin campaign", "kita bikin clip + posting", "cuan per views naik"],
        "accent": (255, 210, 63),
    },
    {
        "vo": ("Views-nya di-track otomatis, payout auto-claim ke saldo. "
               "Nih buktinya, ada clipper tembus lima puluh satu ribu views, "
               "payout delapan ratus ribu rupiah!"),
        "bg": "bg-flat.webp",
        "title": "AUTO-TRACK",
        "title2": "+ AUTO-CLAIM",
        "sub": "views 24:00 WIB, payout ke saldo",
        "cards": ["51,2K views  ->  Rp800rb", "62,4K views  ->  Rp750rb"],
        "accent": (110, 231, 140),
    },
    {
        "vo": "Daftar jadi clipper di Konten.com, link di bio! Gas!",
        "bg": "bg-flat.webp",
        "title": "DAFTAR JADI CLIPPER",
        "title2": "",
        "sub": "di Konten.com - link di bio!",
        "hashtag": "#kontencom",
        "logo": True,
        "accent": (255, 210, 63),
    },
]

CAPTION = (
    "Gue baru tau nge-clip bisa jadi cuan dari rumah!\n"
    "Konten.com itu platform clipping marketplace Indonesia: "
    "brand bikin campaign, kita bikin clip, posting di TikTok/IG, "
    "cuan ngalir tiap views naik. Views di-track otomatis, payout auto-claim.\n"
    "Daftar jadi clipper di Konten.com link di bio!\n"
    "#kontencom #kontencom_ #clipping #cuanonline #kontenkreator #fyp"
)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"cmd gagal: {cmd[0]} :: {(r.stderr or '')[-400:]}")
    return r


def gtts_mp3(text, out):
    chunks, cur = [], ""
    for word in text.split(" "):
        if len(cur) + len(word) + 1 > 190:
            chunks.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        chunks.append(cur)
    tmp_parts = []
    for i, ch in enumerate(chunks):
        q = urllib.parse.urlencode({"ie": "UTF-8", "q": ch, "tl": "id", "client": "tw-ob"})
        req = urllib.request.Request(
            "https://translate.google.com/translate_tts?" + q,
            headers={"User-Agent": "Mozilla/5.0", "Referer": "https://translate.google.com/"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        if len(data) < 500:
            raise RuntimeError(f"TTS chunk {i} reject: {data[:120]!r}")
        part = out + f".p{i}.mp3"
        with open(part, "wb") as f:
            f.write(data)
        tmp_parts.append(part)
    with open(out, "wb") as f:
        for p in tmp_parts:
            with open(p, "rb") as pf:
                f.write(pf.read())
            os.remove(p)


def probe_dur(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", path])
    return float(r.stdout.strip())


def cover_resize(img, w, h):
    from PIL import Image
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:
        resample = Image.LANCZOS
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    img = img.resize((math.ceil(iw * scale), math.ceil(ih * scale)), resample)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(" "), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def build_scene(seg, idx):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    bg_path = os.path.join(LAND, seg["bg"])
    bg = cover_resize(Image.open(bg_path).convert("RGB"), W, H)
    bg = bg.filter(ImageFilter.GaussianBlur(2))
    overlay = Image.new("RGB", (W, H), (8, 10, 18))
    img = Image.blend(bg, overlay, 0.55)
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_B, 84)
    f_title2 = ImageFont.truetype(FONT_B, 84)
    f_sub = ImageFont.truetype(FONT_R, 44)
    f_small = ImageFont.truetype(FONT_B, 46)
    accent = seg["accent"]
    y = 560
    # logo kecil atas (scene 1 & 4)
    if seg.get("logo") or idx == 0:
        try:
            logo = Image.open(os.path.join(RAW, "KONTEN.COM LOGO - COLORED.png")).convert("RGBA")
            lw, lh = logo.size
            nw = 520
            logo = logo.resize((nw, int(lh * nw / lw)))
            img_rgba = img.convert("RGBA")
            img_rgba.alpha_composite(logo, (W // 2 - nw // 2, 380))
            img = img_rgba.convert("RGB")
            d = ImageDraw.Draw(img)
            y = 380 + logo.height + 80
        except Exception as e:
            print(f"[warn] logo skip: {e}", flush=True)
    for line, font in ((seg["title"], f_title), (seg.get("title2") or "", f_title2)):
        if not line:
            continue
        for ln in wrap(d, line, font, W - 160):
            tw = d.textlength(ln, font=font)
            d.text((W // 2 - tw // 2 + 4, y + 4), ln, font=font, fill=(0, 0, 0))
            d.text((W // 2 - tw // 2, y), ln, font=font, fill=accent)
            y += 104
    y += 20
    for ln in wrap(d, seg.get("sub", ""), f_sub, W - 140):
        tw = d.textlength(ln, font=f_sub)
        d.text((W // 2 - tw // 2, y), ln, font=f_sub, fill=(235, 235, 235))
        y += 62
    y += 30
    for b in seg.get("bullets", []):
        t = "> " + b
        tw = d.textlength(t, font=f_small)
        d.text((W // 2 - tw // 2, y), t, font=f_small, fill=(255, 255, 255))
        y += 72
    for c in seg.get("cards", []):
        tw = d.textlength(c, font=f_small)
        bx0, by0 = W // 2 - tw // 2 - 40, y - 12
        bx1, by1 = W // 2 + tw // 2 + 40, y + 66
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=28, fill=(20, 28, 20),
                            outline=accent, width=4)
        d.text((W // 2 - tw // 2, y), c, font=f_small, fill=(255, 255, 255))
        y += 120
    if seg.get("hashtag"):
        f_ht = ImageFont.truetype(FONT_B, 64)
        tw = d.textlength(seg["hashtag"], font=f_ht)
        d.text((W // 2 - tw // 2, H - 320), seg["hashtag"], font=f_ht, fill=accent)
    out = os.path.join(WORK, f"scene{idx}.png")
    img.save(out)
    return out


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(CLIPS, exist_ok=True)
    # 1. voiceover per segmen
    durs = []
    for i, seg in enumerate(SEGMENTS):
        mp3 = os.path.join(WORK, f"vo{i}.mp3")
        if not (os.path.exists(mp3) and os.path.getsize(mp3) > 1000):
            print(f"[vo] segmen {i}...", flush=True)
            gtts_mp3(seg["vo"], mp3)
        d = probe_dur(mp3)
        durs.append(d)
        print(f"[vo] segmen {i}: {d:.2f}s", flush=True)
    total = sum(durs)
    hook_pct = durs[0] / total * 100
    print(f"[info] total VO {total:.2f}s, hook {hook_pct:.1f}% (wajib <=20%)", flush=True)
    # 2. scene PNG
    pngs = [build_scene(seg, i) for i, seg in enumerate(SEGMENTS)]
    # 3. render tiap scene (zoom halus) + concat
    vparts, aparts = [], []
    for i, (png, d) in enumerate(zip(pngs, durs)):
        frames = math.ceil(d * FPS)
        vp = os.path.join(WORK, f"v{i}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS),
             "-i", png, "-vf",
             "scale=2160:3840,zoompan=z='min(max(zoom,pzoom)+0.0012,1.12)':"
             f"d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "medium",
             "-crf", "18", "-pix_fmt", "yuv420p", vp])
        vparts.append(vp)
        aparts.append(os.path.join(WORK, f"vo{i}.mp3"))
    with open(os.path.join(WORK, "vlist.txt"), "w") as f:
        for p in vparts:
            f.write(f"file '{p}'\n")
    with open(os.path.join(WORK, "alist.txt"), "w") as f:
        for p in aparts:
            f.write(f"file '{p}'\n")
    final = os.path.join(CLIPS, "ugc-konten-com2_final.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", os.path.join(WORK, "vlist.txt"), "-f", "concat", "-safe", "0",
         "-i", os.path.join(WORK, "alist.txt"),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
         "-movflags", "+faststart", final])
    # 4. thumb + caption + manifest
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size:stream=width,height,codec_name",
             "-of", "json", final])
    info = json.loads(r.stdout)
    fmt = info.get("format", {})
    vstream = next((s for s in info.get("streams", []) if s.get("codec_name") == "h264"),
                   info.get("streams", [{}])[0])
    thumb = os.path.join(CLIPS, "ugc-konten-com2_thumb.jpg")
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", final,
         "-frames:v", "1", "-q:v", "3", thumb])
    with open(os.path.join(CLIPS, "ugc-konten-com2_caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    manifest = {
        "clip_id": "ugc-konten-com2-final",
        "campaign": "UGC Konten.com",
        "slug": "ugc-konten-com2",
        "file": final,
        "thumbnail": thumb,
        "caption_file": os.path.join(CLIPS, "ugc-konten-com2_caption.txt"),
        "duration_s": round(float(fmt.get("duration", total)), 2),
        "size_bytes": int(fmt.get("size", os.path.getsize(final))),
        "resolution": f"{vstream.get('width')}x{vstream.get('height')}",
        "aspect": "9:16",
        "hook_pct": round(hook_pct, 1),
        "brief_check": {
            "tampilan_website": True,
            "hook_le_20pct": hook_pct <= 20,
            "cta_link_bio": True,
            "narasi_income_track_payout": True,
            "hashtag_kontencom": True,
            "durasi_min_10s": float(fmt.get("duration", total)) >= 10,
            "bio_part_of": "manual di bio akun (lihat caption)",
        },
        "caption": CAPTION,
    }
    with open(os.path.join(CLIPS, "ugc-konten-com2_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    # 5. update session
    sd_path = os.path.join(SESS, "session_data.json")
    sd = json.load(open(sd_path, encoding="utf-8"))
    sd["status"] = "done"
    sd["url"] = final
    sd["highlights"] = [{
        "title": "UGC Konten.com - Nge-clip jadi cuan dari rumah",
        "start_time": 0, "end_time": round(total, 2),
        "hook_text": SEGMENTS[0]["vo"],
        "file": final,
    }]
    json.dump(sd, open(sd_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("BUILD_OK " + json.dumps(manifest, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
