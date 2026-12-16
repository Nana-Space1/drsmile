#!/usr/bin/env python3
"""Style B of the 'Cabut atau rawatan akar?' reel: bold kinetic (black / yellow / red).

Same cut and transcript as edit.py, but a different look: contrasty cool grade + grain,
slamming Anton headlines with screen shake and flashes, tape stickers, a stamp, a strike-through,
a yellow checklist section with the video as a tilted picture-in-picture, and a black end card.

Usage:  python3 edit_b.py RAW.MOV OUT.mp4
Needs:  build/assets_b/*.png  (node render_assets.js assets_b.html build/assets_b)
"""
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

import edit as E
import sfx

W, H, FPS = E.W, E.H, E.FPS
HERE = E.HERE
AS = os.path.join(HERE, "build", "assets_b")
o, clamp = E.o, E.clamp
MAIN = E.MAIN_DUR
END = 3.0
TOTAL = MAIN + END
YELLOW, RED, BLACK, WHITE = (255, 212, 0), (232, 32, 42), (11, 11, 11), (255, 255, 255)

# segments: same cut as style A, steadier framing (zoom is animated in Python instead)
SEGS = [(s, e, 1.20 if i % 2 == 0 else 1.27, 800 if i % 2 == 0 else 780)
        for i, (s, e, _z, _c) in enumerate(E.SEGMENTS)]
SEG_OUT = [(E.OFFS[i], E.OFFS[i] + e - s) for i, (s, e, *_r) in enumerate(SEGS)]

L0, L1 = o(15.40), o(22.74)          # yellow checklist section
HOOK_END = o(3.00)


def ease_out(p):
    return 1 - (1 - p) ** 3


def load(n):
    return Image.open(os.path.join(AS, n + ".png")).convert("RGBA")


# ---------------------------------------------------------------- base video
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1440:2560,")
GRADE_B = ("eq=contrast=1.18:saturation=0.82:brightness=-0.04,"
           "colorbalance=rs=-0.05:gs=0.0:bs=0.06:rm=-0.02:bm=0.03:rh=0.05:bh=-0.03")


def build_base(raw, out, look=GRADE_B, vignette="vignette=PI/4,"):
    grade = TONEMAP + look
    K = E.K
    parts = [f"[0:v]{grade},split={len(SEGS)}" + "".join(f"[s{i}]" for i in range(len(SEGS)))]
    labels = []
    for i, (s, e, z, cy) in enumerate(SEGS):
        cw, ch = W * K / z, H * K / z
        x, y = (540 - 540 / z) * K, max(0, (cy - 960 / z) * K)
        parts.append(f"[s{i}]trim={s}:{e},setpts=PTS-STARTPTS,crop={cw:.0f}:{ch:.0f}:{x:.0f}:{y:.0f},"
                     f"scale={W}:{H}:flags=lanczos,setsar=1[v{i}]")
        parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                     f"afade=t=out:st={e - s - 0.03:.3f}:d=0.03[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    parts.append("".join(labels) + f"concat=n={len(SEGS)}:v=1:a=1[cv][ca]")
    parts.append(f"[cv]{vignette}tpad=stop_duration={END}:stop_mode=add:color=black[vo]")
    parts.append(f"[ca]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,apad=pad_dur={END}[ao]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter_complex", ";".join(parts),
                    "-map", "[vo]", "-map", "[ao]", "-r", str(FPS), "-c:v", "libx264", "-crf", "14",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{TOTAL:.3f}", out], check=True)


# ---------------------------------------------------------------- overlay elements
class El:
    """anim: slam (big->1, hard), stamp (huge->1), left/right (slide in), pop. Exits are hard cuts."""

    def __init__(self, img, x, y, t_in, t_out, anim="slam", snd=None, scale=1.0):
        if scale != 1:
            img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        self.img, self.x, self.y, self.t_in, self.t_out, self.anim = img, x, y, t_in, t_out, anim
        self.snd = snd if snd is not None else {"slam": "slam", "stamp": "slam", "left": "swipe",
                                                "right": "swipe", "pop": "pop"}[anim]

    def draw(self, fr, t):
        if not (self.t_in <= t < self.t_out):
            return
        p = clamp((t - self.t_in) / {"slam": 0.13, "stamp": 0.12, "left": 0.22, "right": 0.22, "pop": 0.25}[self.anim])
        sc, dx, a = 1.0, 0, 1.0
        if self.anim == "slam":
            sc, a = 1.0 + 0.6 * (1 - ease_out(p)), clamp(p * 3)
        elif self.anim == "stamp":
            sc, a = 1.0 + 1.3 * (1 - ease_out(p)), clamp(p * 2)
        elif self.anim in ("left", "right"):
            dx = (-1 if self.anim == "left" else 1) * round(1100 * (1 - ease_out(p)))
        elif self.anim == "pop":
            sc, a = 0.5 + 0.5 * E.ease_out_back(p), clamp(p * 3)
        im = self.img
        if abs(sc - 1) > 1e-3:
            im = im.resize((round(im.width * sc), round(im.height * sc)), Image.BILINEAR)
        if a < 0.999:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: round(v * a)))
        fr.alpha_composite(im, (round(self.x - im.width / 2 + dx), round(self.y - im.height / 2)))


class Wipe:
    """Reveal an image left-to-right (check marks)."""

    def __init__(self, img, x, y, t_in, t_out, dur=0.22):
        self.img, self.x, self.y, self.t_in, self.t_out, self.dur = img, x, y, t_in, t_out, dur
        self.snd = "tick"

    def draw(self, fr, t):
        if not (self.t_in <= t < self.t_out):
            return
        p = ease_out(clamp((t - self.t_in) / self.dur))
        w = max(1, round(self.img.width * p))
        fr.alpha_composite(self.img.crop((0, 0, w, self.img.height)),
                           (round(self.x - self.img.width / 2), round(self.y - self.img.height / 2)))


class Strike:
    """Red marker line drawn across a word."""

    def __init__(self, x0, y0, x1, y1, t_in, t_out, dur=0.2):
        self.p0, self.p1, self.t_in, self.t_out, self.dur = (x0, y0), (x1, y1), t_in, t_out, dur
        self.snd = "swipe_hi"

    def draw(self, fr, t):
        if not (self.t_in <= t < self.t_out):
            return
        p = ease_out(clamp((t - self.t_in) / self.dur))
        (x0, y0), (x1, y1) = self.p0, self.p1
        ImageDraw.Draw(fr).line((x0, y0, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p), fill=RED + (255,), width=26)


def scene():
    els = []
    # hook — the words slam in as he says them
    els += [El(load("h_cabut"), 380, 330, 0.0, HOOK_END),
            El(load("h_atau"), 830, 360, o(1.30), HOOK_END),
            El(load("h_rawatan"), 540, 590, o(1.68), HOOK_END)]
    # who
    els += [El(load("t_name"), 330, 260, o(2.96), o(6.28), "left"),
            El(load("t_sub"), 560, 420, o(3.98), o(6.28), "right")]
    # semestinya rawatan akar
    els += [El(load("hl_rawatan"), 540, 330, o(7.24), o(8.85)),
            El(load("stamp"), 800, 640, o(7.70), o(8.85), "stamp")]
    # gigi palsu ... tak sama
    els += [El(load("palsu"), 540, 330, o(9.68), o(14.97)),
            Strike(250, 360, 840, 300, o(10.90), o(14.97)),
            El(load("taksama"), 560, 580, o(12.42), o(14.97))]
    # checklist (on yellow)
    els += [El(load("ltitle"), 540, 300, L0 + 0.30, L1 - 0.12),
            El(load("item1"), 540, 600, o(17.78), L1 - 0.12, "left"),
            Wipe(load("check"), 150, 585, o(19.35), L1 - 0.12),
            El(load("item2"), 540, 740, o(20.40), L1 - 0.12, "left"),
            Wipe(load("check"), 150, 725, o(22.42) - 0.15, L1 - 0.12)]
    # Dr. Smile
    logo = E.with_shadow(Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((300, 300), Image.LANCZOS), 14)
    els += [El(logo, 540, 330, o(24.60), MAIN),
            El(load("t_loc"), 540, 1540, o(24.86), MAIN, "right"),
            El(load("jom"), 270, 640, o(25.24), MAIN, "pop"),
            El(load("arrow"), 300, 450, o(25.24), MAIN, "pop", snd="")]
    # end card
    big = E.with_shadow(Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((400, 400), Image.LANCZOS), 18)
    els += [El(big, 540, 560, MAIN + 0.10, TOTAL + 1),
            El(load("e_tempah"), 540, 960, MAIN + 0.45, TOTAL + 1),
            El(load("e_temujanji"), 540, 1150, MAIN + 0.75, TOTAL + 1),
            El(load("e_sub"), 540, 1330, MAIN + 1.10, TOTAL + 1, "pop", snd="")]
    return els


SHAKES = None  # filled in main(): times of slams


def shake_offset(t):
    dx = dy = 0.0
    for s in SHAKES:
        if 0 <= t - s < 0.28:
            a = 20 * math.exp(-(t - s) / 0.08)
            dx += a * math.sin((t - s) * 95)
            dy += a * math.cos((t - s) * 120)
    return round(dx), round(dy)


FLASHES = [0.0, L0, MAIN]
PUNCH = [(o(1.68), HOOK_END), (o(5.50), o(6.28)), (o(7.24), o(8.85)), (o(12.42), o(14.97)), (o(25.24), MAIN)]


def zoom_at(t):
    z = 1.0
    for a, b in SEG_OUT:
        if a <= t < b:
            z *= 1 + 0.045 * (t - a) / max(0.5, b - a)       # slow push-in within each shot
    for a, b in PUNCH:
        if a <= t < b:
            z *= 1 + 0.10 * ease_out(clamp((t - a) / 0.10))  # punch on key words
    return z


# ---------------------------------------------------------------- captions
F = ImageFont.truetype(os.path.join(E.FONTS, "Anton-Regular.ttf"), 104)


def render_cap(idxs, active, on_yellow=False):
    words = [w if w == "DR." else w.rstrip(",.") for w in (E.WORDS[i][0].upper() for i in idxs)]
    sp = F.getlength(" ") + 6
    ws = [F.getlength(w) for w in words]
    lines, cur, cw = [], [], 0
    for j, w in enumerate(ws):
        if cur and cw + sp + w > 920:
            lines.append(cur)
            cur, cw = [], 0
        cw += (sp if cur else 0) + w
        cur.append(j)
    lines.append(cur)
    lh = 128
    img = Image.new("RGBA", (W, lh * len(lines) + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for li, line in enumerate(lines):
        lw = sum(ws[j] for j in line) + sp * (len(line) - 1)
        x = (W - lw) / 2
        y = 30 + li * lh
        for j in line:
            if idxs[j] == active:
                box, ink = (BLACK, YELLOW) if on_yellow else (YELLOW, BLACK)
                d.rounded_rectangle((x - 14, y + 4, x + ws[j] + 14, y + 126), 10, fill=box + (255,))
                d.text((x, y), words[j], font=F, fill=ink)
            else:
                d.text((x, y), words[j], font=F, fill=WHITE, stroke_width=8, stroke_fill=BLACK)
            x += ws[j] + sp
    return img


class Captions:
    def __init__(self):
        self.chunks = E.chunk_list()
        self.spans, self.cache = [], {}
        for k, c in enumerate(self.chunks):
            s = o(E.WORDS[c[0]][1]) - 0.04
            e = o(E.WORDS[self.chunks[k + 1][0]][1]) - 0.04 if k + 1 < len(self.chunks) else o(E.WORDS[c[-1]][2]) + 0.15
            self.spans.append((s, e))

    def draw(self, fr, t):
        for k, (s, e) in enumerate(self.spans):
            if k < 2 or not (s <= t < e):    # hook words are already the headline
                continue
            act = None
            for i in self.chunks[k]:
                if o(E.WORDS[i][1]) - 0.03 <= t:
                    act = i
            yl = L0 <= t < L1
            im = self.cache.get((k, act, yl))
            if im is None:
                im = self.cache[(k, act, yl)] = render_cap(self.chunks[k], act, yl)
            sc = 1 + 0.15 * (1 - ease_out(clamp((t - s) / 0.09)))
            if sc > 1.001:
                im = im.resize((round(im.width * sc), round(im.height * sc)), Image.BILINEAR)
            y = 1770 if L0 <= t < L1 else 1340
            fr.alpha_composite(im, (round((W - im.width) / 2), round(y - im.height / 2)))
            return


# ---------------------------------------------------------------- PIP (checklist section)
PIP_W, PIP_H, PIP_CX, PIP_CY, PIP_ROT = 470, 836, 540, 1250, 3.0


def pip_progress(t):
    if t < L0 or t >= L1:
        return 0.0
    return min(ease_out(clamp((t - L0) / 0.35)), ease_out(clamp((L1 - t) / 0.3)))


def compose_pip(video, p, listbg):
    """p=0 full frame, p=1 tilted card on yellow."""
    w = round(W + (PIP_W - W) * p)
    h = round(H + (PIP_H - H) * p)
    cx = W / 2 + (PIP_CX - W / 2) * p
    cy = H / 2 + (PIP_CY - H / 2) * p
    border = round(16 * p)
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), WHITE + (255,))
    card.paste(video.resize((w, h), Image.BILINEAR), (border, border))
    card = card.rotate(PIP_ROT * p, resample=Image.BICUBIC, expand=True)
    out = listbg.copy()
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    shadow.putalpha(card.getchannel("A").point(lambda v: v * 0.9))
    sh_black = Image.new("RGBA", card.size, BLACK + (255,))
    sh_black.putalpha(shadow.getchannel("A"))
    off = round(18 * p)
    out.alpha_composite(sh_black, (round(cx - card.width / 2) + off, round(cy - card.height / 2) + off))
    out.alpha_composite(card, (round(cx - card.width / 2), round(cy - card.height / 2)))
    return out


# ---------------------------------------------------------------- sound
def build_sfx(els, path):
    snd = {"slam": lambda: sfx.slam(0.7), "swipe": lambda: sfx.whoosh(0.28, 0.4, 700, 5200),
           "swipe_hi": lambda: sfx.whoosh(0.22, 0.35, 1500, 7000), "pop": lambda: sfx.pop(0.55),
           "tick": lambda: sfx.tick(0.55)}
    ev = []
    for el in els:
        if el.snd and el.t_in >= 0:
            ev.append((el.t_in - (0.06 if el.snd.startswith("swipe") else 0), snd[el.snd]()))
    for f in FLASHES:
        ev.append((f, sfx.shutter(0.45)))
    ev.append((L0 - 0.05, sfx.whoosh(0.45, 0.45, 300, 3000)))
    ev.append((L1 - 0.2, sfx.whoosh(0.35, 0.35, 300, 3000)))
    ev.append((o(25.24), sfx.ding(0.28)))
    sfx.render(ev, TOTAL, path)


# ---------------------------------------------------------------- main
def main():
    global SHAKES
    raw, out = sys.argv[1], sys.argv[2]
    tmp = os.path.join(HERE, "build")
    base = os.path.join(tmp, "base_b.mp4")
    if not os.path.exists(base) or os.environ.get("REBUILD_BASE"):
        print("building base ...", flush=True)
        build_base(raw, base)
    els = scene()
    SHAKES = [el.t_in for el in els if getattr(el, "anim", "") in ("slam", "stamp") and 0 <= el.t_in < MAIN]
    fx = os.path.join(tmp, "sfx_b.wav")
    build_sfx(els, fx)
    caps = Captions()
    listbg, endbg = load("listbg").crop((0, 0, W, H)), load("endbg").crop((0, 0, W, H))
    random.seed(3)

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", base, "-i", fx,
         "-filter_complex", "[0:v]noise=alls=4:allf=t,format=yuv420p[v];"
                            "[2:a]volume=0.8[f];[1:a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-preset", "medium", "-profile:v", "high",
         "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.3f}", out],
        stdin=subprocess.PIPE)
    n, fsz = round(TOTAL * FPS), W * H * 3
    for f in range(n):
        t = f / FPS
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        vid = Image.frombytes("RGB", (W, H), buf)
        if t < MAIN:
            z = zoom_at(t)
            if z > 1.001:
                cw, ch = W / z, H / z
                cx, cy = 540, 880
                x0, y0 = clamp(cx - cw / 2, 0, W - cw), clamp(cy - ch / 2, 0, H - ch)
                vid = vid.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
            p = pip_progress(t)
            fr = compose_pip(vid, p, listbg) if p > 0 else vid.convert("RGBA")
            if t < HOOK_END:  # darken behind the hook headline
                fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 90)))
        else:
            fr = endbg.copy()
        for el in els:
            el.draw(fr, t)
        if t < MAIN:
            caps.draw(fr, t)
            ImageDraw.Draw(fr).rectangle((0, 0, round(W * t / MAIN), 12), fill=YELLOW + (255,))
        dx, dy = shake_offset(t)
        if dx or dy:
            big = fr.resize((round(W * 1.04), round(H * 1.04)), Image.BILINEAR)
            ox, oy = (big.width - W) // 2 + dx, (big.height - H) // 2 + dy
            fr = big.crop((ox, oy, ox + W, oy + H))
        for s in FLASHES:
            if 0 <= t - s < 0.14:
                a = round(200 * (1 - (t - s) / 0.14))
                fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))
        enc.stdin.write(fr.convert("RGB").tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{n}", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.stdout.close()
    dec.kill()
    dec.wait()
    print("done", out, f"{TOTAL:.2f}s")


if __name__ == "__main__":
    main()
