#!/usr/bin/env python3
"""Edit 'Cabut atau rawatan akar?' reel in the style of the Dr. Smile floss example.

Usage:  python3 edit.py RAW.MOV OUT.mp4
Needs:  ffmpeg (with zscale/tonemap), Pillow, and build/assets/*.png from render_assets.js
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sfx

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "build", "assets")
FONTS = os.path.join(HERE, "fonts")
W, H, FPS = 1080, 1920, 30
K = 4 / 3  # intermediate is 1440x2560, gives headroom for punch-in zooms

# ---------------------------------------------------------------- the cut
# (raw_start, raw_end, zoom, centre_y)  — pauses removed, alternating punch-ins
SEGMENTS = [
    (0.85, 2.32, 1.32, 760),   # cabut atau rawatan akar?
    (2.58, 3.78, 1.20, 800),   # saya Dr. Zai
    (3.98, 6.28, 1.32, 760),   # pengalaman sebagai dentis selama 6 tahun
    (6.45, 8.85, 1.20, 800),   # semestinya rawatan akar, sebab
    (9.30, 14.97, 1.32, 760),  # gigi palsu tak boleh ganti ... asli sebenar
    (15.45, 15.86, 1.20, 800), # jadi
    (16.18, 20.12, 1.20, 800), # bila kita cabut? cabut ni bila ... diselamatkan
    (20.35, 22.74, 1.32, 760), # bila lubang tu terlalu dalam
    (23.18, 26.15, 1.20, 800), # nak dapatkan rawatan, datang ke Dr. Smile
]
END_CARD = 3.2

# word timings (raw clock) from Whisper, spelling corrected by hand
WORDS = [
    ("cabut", .90, 1.30), ("atau", 1.30, 1.68), ("rawatan", 1.68, 1.96), ("akar?", 1.96, 2.32),
    ("saya", 2.62, 2.96), ("Dr.", 2.96, 3.20), ("Zai", 3.30, 3.78),
    ("pengalaman", 3.98, 4.54), ("sebagai", 4.54, 4.76), ("dentis", 4.76, 5.12),
    ("selama", 5.12, 5.50), ("6", 5.50, 5.70), ("tahun", 5.70, 6.28),
    ("semestinya", 6.50, 7.24), ("rawatan", 7.24, 7.64), ("akar,", 7.64, 8.28), ("sebab", 8.28, 8.80),
    ("gigi", 9.38, 9.68), ("palsu", 9.68, 10.26), ("tak", 10.26, 10.60), ("boleh", 10.60, 10.90),
    ("ganti", 10.90, 11.54), ("dan", 11.54, 11.90), ("feeling", 11.90, 12.18), ("dia", 12.18, 12.42),
    ("tak", 12.42, 12.66), ("sama", 12.66, 12.92), ("dengan", 12.92, 13.56), ("gigi", 13.56, 13.96),
    ("yang", 13.96, 14.24), ("asli", 14.24, 14.54), ("sebenar.", 14.54, 14.97),
    ("Jadi,", 15.50, 15.86), ("bila", 16.28, 16.52), ("kita", 16.52, 16.74), ("cabut?", 16.74, 17.08),
    ("Cabut", 17.12, 17.48), ("ni", 17.48, 17.78), ("bila", 17.78, 18.12), ("gigi", 18.12, 18.52),
    ("tu", 18.52, 18.70), ("langsung", 18.70, 18.96), ("tak", 18.96, 19.12), ("dapat", 19.12, 19.26),
    ("diselamatkan,", 19.26, 20.12),
    ("bila", 20.40, 21.0), ("lubang", 21.42, 21.88), ("tu", 21.88, 22.10), ("terlalu", 22.10, 22.42),
    ("dalam.", 22.42, 22.74),
    ("Nak", 23.20, 23.50), ("dapatkan", 23.50, 23.86), ("rawatan,", 23.86, 24.40), ("datang", 24.60, 24.86),
    ("ke", 24.86, 25.24), ("Dr.", 25.24, 25.52), ("Smile", 25.52, 26.10),
]
# caption groups, as word counts in order
CHUNKS = [2, 2, 3, 2, 2, 2, 1, 2, 3, 3, 3, 3, 4, 2, 2, 2, 3, 3, 1, 3, 2, 3, 2, 2]
KEYWORDS = {2, 3, 6, 11, 12, 14, 15, 18, 30, 35, 44, 48, 49, 55, 56}  # word index -> blue

# ---------------------------------------------------------------- time map
OFFS = []
_acc = 0.0
for s, e, *_ in SEGMENTS:
    OFFS.append(_acc)
    _acc += e - s
MAIN_DUR = _acc
TOTAL = MAIN_DUR + END_CARD


def o(t):
    """raw clock -> output clock (times inside a cut gap snap to the next segment)."""
    for (s, e, *_), off in zip(SEGMENTS, OFFS):
        if t < s:
            return off
        if t <= e:
            return off + t - s
    return MAIN_DUR


# ---------------------------------------------------------------- ffmpeg base
def build_base(raw, base):
    sdr = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1440:2560,"
           "eq=contrast=1.08:saturation=1.08:brightness=-0.035:gamma=0.97,"
           "colorbalance=rs=0.03:gs=0.0:bs=-0.03:rm=0.02:bm=-0.02")
    parts, labels = [f"[0:v]{sdr},split={len(SEGMENTS)}" + "".join(f"[s{i}]" for i in range(len(SEGMENTS)))], []
    for i, (s, e, z, cy) in enumerate(SEGMENTS):
        cw, ch = W * K / z, H * K / z
        x, y = (540 - 540 / z) * K, max(0, (cy - 960 / z) * K)
        d = e - s
        parts.append(f"[s{i}]trim={s}:{e},setpts=PTS-STARTPTS,crop={cw:.0f}:{ch:.0f}:{x:.0f}:{y:.0f},"
                     f"scale={W}:{H}:flags=lanczos,setsar=1[v{i}]")
        parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                     f"afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    parts.append("".join(labels) + f"concat=n={len(SEGMENTS)}:v=1:a=1[cv][ca]")
    # blurred section for the "Bila perlu cabut?" list (like the example's 3 jenis pembersih)
    b0, b1 = o(15.40), o(22.74)
    parts.append(f"[cv]vignette=PI/4.5,split[m][bsrc]")
    parts.append(f"[bsrc]gblur=sigma=28,eq=brightness=-0.06,format=yuva420p,"
                 f"fade=t=in:st={b0:.3f}:d=0.3:alpha=1,fade=t=out:st={b1 - 0.3:.3f}:d=0.3:alpha=1[bl]")
    parts.append(f"[m][bl]overlay=shortest=1,tpad=stop_duration={END_CARD}:stop_mode=add:color=black[vo]")
    parts.append(f"[ca]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,apad=pad_dur={END_CARD}[ao]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter_complex", ";".join(parts),
           "-map", "[vo]", "-map", "[ao]", "-r", str(FPS), "-c:v", "libx264", "-crf", "14",
           "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.3f}", base]
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- animation
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(p, s=1.7):
    p -= 1
    return p * p * ((s + 1) * p + s) + 1


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def load(name):
    return Image.open(os.path.join(ASSETS, name + ".png")).convert("RGBA")


class El:
    """An overlay element: image centred at (x, y), visible t_in..t_out (output clock)."""

    def __init__(self, img, x, y, t_in, t_out, anim="pop", scale=1.0, grow=None):
        if scale != 1.0:
            img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        self.img, self.x, self.y, self.t_in, self.t_out, self.anim, self.grow = img, x, y, t_in, t_out, anim, grow
        self._cache = {}

    def draw(self, frame, t):
        if t < self.t_in or t > self.t_out:
            return
        p = clamp((t - self.t_in) / 0.38)
        q = clamp((self.t_out - t) / 0.22)
        alpha = min(clamp(p * 2.5), q)
        sc, dx, dy = 1.0, 0, 0
        if self.anim == "pop":
            sc = 0.55 + 0.45 * ease_out_back(p)
        elif self.anim == "slide":
            dx = round(160 * (1 - ease_out_cubic(p)))
        elif self.anim == "rise":
            dy = round(60 * (1 - ease_out_cubic(p)))
        elif self.anim == "fade":
            pass
        sc *= 0.92 + 0.08 * q  # shrink a touch on the way out
        if self.grow:  # (t_start, t_end, factor) slow scale-up, e.g. logo
            g0, g1, gf = self.grow
            sc *= 1 + (gf - 1) * ease_out_cubic(clamp((t - g0) / (g1 - g0)))
        key = (round(sc, 3), round(alpha, 2))
        im = self._cache.get(key)
        if im is None:
            im = self.img
            if abs(sc - 1) > 1e-3:
                im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            if alpha < 0.999:
                a = im.getchannel("A").point(lambda v: round(v * alpha))
                im = im.copy()
                im.putalpha(a)
            if len(self._cache) < 400:
                self._cache[key] = im
        frame.alpha_composite(im, (round(self.x - im.width / 2 + dx), round(self.y - im.height / 2 + dy)))


# ---------------------------------------------------------------- captions
F_CAP = ImageFont.truetype(os.path.join(FONTS, "Poppins-Bold.ttf"), 72)
WHITE, CREAM, BLUE = (255, 255, 255), (255, 233, 166), (110, 200, 255)
CAP_Y, CAP_MAXW, LINE_H = 1330, 900, 88


def chunk_list():
    out, i = [], 0
    for n in CHUNKS:
        out.append(list(range(i, i + n)))
        i += n
    assert i == len(WORDS), (i, len(WORDS))
    return out


def render_caption(idxs, active):
    words = [WORDS[i][0] for i in idxs]
    space = F_CAP.getlength(" ")
    widths = [F_CAP.getlength(w) for w in words]
    lines, cur, cw = [], [], 0
    for j, w in enumerate(widths):
        if cur and cw + space + w > CAP_MAXW:
            lines.append(cur)
            cur, cw = [], 0
        cw += (space if cur else 0) + w
        cur.append(j)
    lines.append(cur)
    pad = 40
    img = Image.new("RGBA", (W, LINE_H * len(lines) + 2 * pad), (0, 0, 0, 0))
    txt = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for li, line in enumerate(lines):
        lw = sum(widths[j] for j in line) + space * (len(line) - 1)
        x = (W - lw) / 2
        for j in line:
            gi = idxs[j]
            col = BLUE if gi in KEYWORDS else (CREAM if gi == active else WHITE)
            d.text((x, pad + li * LINE_H), words[j], font=F_CAP, fill=col)
            x += widths[j] + space
    sh = txt.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 0.75)))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.putalpha(sh)
    img.alpha_composite(shadow, (0, 5))
    img.alpha_composite(txt)
    return img


class Captions:
    def __init__(self):
        self.chunks = chunk_list()
        self.cache = {}
        self.spans = []
        for k, c in enumerate(self.chunks):
            start = o(WORDS[c[0]][1]) - 0.05
            if k + 1 < len(self.chunks):
                end = o(WORDS[self.chunks[k + 1][0]][1]) - 0.05
            else:
                end = o(WORDS[c[-1]][2]) + 0.15
            self.spans.append((start, end))

    def draw(self, frame, t):
        for k, (s, e) in enumerate(self.spans):
            if s <= t < e:
                idxs = self.chunks[k]
                active = None
                for i in idxs:
                    if o(WORDS[i][1]) - 0.03 <= t:
                        active = i
                im = self.cache.get((k, active))
                if im is None:
                    im = self.cache[(k, active)] = render_caption(idxs, active)
                p = clamp((t - s) / 0.12)
                sc = 0.9 + 0.1 * ease_out_cubic(p)
                if sc < 0.999:
                    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.BILINEAR)
                frame.alpha_composite(im, (round((W - im.width) / 2), round(CAP_Y - im.height / 2)))
                return


# ---------------------------------------------------------------- scene
def build_scene():
    els = []
    # hook
    els.append(El(load("title"), 540, 250, -1.0, o(3.10), "pop"))  # already on screen at frame 1 (thumbnail)
    els.append(El(load("pill"), 540, 400, -1.0, o(3.10), "pop"))
    els.append(El(load("inset"), 870, 720, 0.25, o(3.10), "pop"))
    # name lower third
    els.append(El(load("name"), 540, 1560, o(3.15), o(6.28) - 0.02, "rise"))
    # rawatan akar
    els.append(El(load("badge"), 260, 135, o(7.20), o(8.85) - 0.02, "pop"))
    els.append(El(load("rct"), 540, 440, o(7.24), o(8.85) - 0.02, "pop"))
    # asli vs palsu
    els.append(El(load("cmp"), 540, 440, o(9.40), o(14.97) - 0.02, "pop"))
    els.append(El(load("tag"), 760, 668, o(12.42), o(14.97) - 0.02, "pop"))
    # bila perlu cabut (blurred background)
    els.append(El(load("ltitle"), 540, 250, o(15.50), o(22.74) - 0.05, "pop"))
    els.append(El(load("item1"), 540, 490, o(17.78), o(22.74) - 0.05, "slide"))
    els.append(El(load("item2"), 540, 715, o(20.40), o(22.74) - 0.05, "slide"))
    # Dr. Smile
    logo = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((240, 240), Image.LANCZOS)
    els.append(El(with_shadow(logo, 14), 540, 270, o(24.60), MAIN_DUR - 0.02, "pop", grow=(o(25.20), o(25.9), 1.25)))
    els.append(El(load("loc"), 540, 470, o(24.90), MAIN_DUR - 0.02, "rise"))
    return els


def with_shadow(img, blur):
    pad = blur * 3
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(img.getchannel("A").point(lambda v: v * 0.5), (pad, pad + blur // 2))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(sh)
    out.alpha_composite(img, (pad, pad))
    return out


class EndCard:
    def __init__(self, t0):
        self.t0 = t0
        self.bg = load("end").crop((0, 0, W, H))
        big = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((440, 440), Image.LANCZOS)
        self.logo = El(with_shadow(big, 22), 540, 760, t0 + 0.15, TOTAL + 1, "pop")
        self.text = El(load("endtext"), 540, 1130, t0 + 0.55, TOTAL + 1, "rise")
        self.btn = El(load("btn"), 540, 1340, t0 + 0.95, TOTAL + 1, "pop")

    def draw(self, frame, t):
        if t < self.t0:
            return
        a = clamp((t - self.t0) / 0.25)
        if a < 1:
            bg = self.bg.copy()
            bg.putalpha(round(255 * a))
            frame.alpha_composite(bg)
        else:
            frame.alpha_composite(self.bg)
        for el in (self.logo, self.text, self.btn):
            el.draw(frame, t)


def build_sfx(els, end, path):
    """One sound cue per visual: pop for scale-ins, whoosh for slides/rises/transitions, ding for the logo."""
    ev = [(0.0, sfx.whoosh(0.5, 0.42))]                      # hook opens
    used = []
    for el in els:
        t = el.t_in
        if t < 0 or any(abs(t - u) < 0.12 for u in used):    # skip visuals already on screen / doubled cues
            continue
        used.append(t)
        if el.grow:                                           # logo
            ev.append((t, sfx.ding(0.30)))
        elif el.anim == "pop":
            ev.append((t, sfx.pop(0.55)))
        elif el.anim == "slide":
            ev.append((t - 0.05, sfx.whoosh(0.35, 0.36, 600, 5000)))
        else:                                                 # rise / fade
            ev.append((t - 0.05, sfx.whoosh(0.30, 0.22, 500, 3000)))
    ev.append((o(15.40) - 0.1, sfx.whoosh(0.55, 0.40, 250, 2600)))   # blur transition
    ev.append((end.t0 - 0.12, sfx.whoosh(0.5, 0.42)))                 # end card
    ev.append((end.logo.t_in, sfx.ding(0.34)))
    ev.append((end.btn.t_in, sfx.pop(0.55)))
    sfx.render(ev, TOTAL, path)
    return sorted(round(t, 2) for t, _ in ev)


def main():
    raw, out = sys.argv[1], sys.argv[2]
    tmp = os.path.join(HERE, "build")
    os.makedirs(tmp, exist_ok=True)
    base = os.path.join(tmp, "base.mp4")
    if not os.path.exists(base) or os.environ.get("REBUILD_BASE"):
        print("building graded base ...", flush=True)
        build_base(raw, base)
    els, caps, end = build_scene(), Captions(), EndCard(MAIN_DUR)
    sfx_wav = os.path.join(tmp, "sfx.wav")
    print("sfx at", build_sfx(els, end, sfx_wav), flush=True)
    n = round(TOTAL * FPS)
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-i", base,
         "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", sfx_wav,
         "-filter_complex", "[0:v][1:v]overlay=format=auto,format=yuv420p[v];"
                            "[2:a]volume=0.8[fx];[0:a][fx]amix=inputs=2:duration=first:normalize=0,"
                            "alimiter=limit=0.95[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-profile:v", "high", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k",
         "-t", f"{TOTAL:.3f}", out],
        stdin=subprocess.PIPE)
    blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for f in range(n):
        t = f / FPS
        frame = blank.copy()
        for el in els:
            el.draw(frame, t)
        if t < MAIN_DUR:
            caps.draw(frame, t)
        end.draw(frame, t)
        ff.stdin.write(frame.tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out, f"{TOTAL:.2f}s")


if __name__ == "__main__":
    main()
