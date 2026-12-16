#!/usr/bin/env python3
"""Style C of the 'Cabut atau rawatan akar?' reel: fun & playful.

Same cut and transcript as edit.py. Bright warm grade, a tooth mascot with expressions,
pastel sticker bubbles with emoji that bounce in (spring + squash/stretch) and wiggle,
karaoke captions where each word pops in, springy 'boing' zooms, confetti, cartoon SFX.

Usage:  python3 edit_c.py RAW.MOV OUT.mp4
Needs:  build/assets_c/*.png  (node render_assets.js assets_c.html build/assets_c)
"""
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

import edit as E
import edit_b as B
import sfx

W, H, FPS = E.W, E.H, E.FPS
HERE = E.HERE
AS = os.path.join(HERE, "build", "assets_c")
o, clamp = E.o, E.clamp
MAIN, END = E.MAIN_DUR, B.END
TOTAL = MAIN + END
INK, PINK, WHITE = (59, 29, 94), (255, 95, 168), (255, 255, 255)
CONF_COLORS = [(255, 95, 168), (61, 219, 180), (255, 210, 63), (107, 63, 209), (86, 195, 255), (255, 255, 255)]
L0, L1 = o(15.40), o(22.74)
HOOK_END = o(3.00)
GRADE_C = "eq=contrast=1.04:saturation=1.28:brightness=0.03:gamma=1.03,colorbalance=rs=0.04:gs=0.01:bs=-0.03:rh=0.03:bh=-0.02"


def load(n):
    return Image.open(os.path.join(AS, n + ".png")).convert("RGBA")


def spring(tau, k=7.0, w=15.0):
    """0 -> 1 with overshoot and wobble."""
    return 1 - math.exp(-k * tau) * math.cos(w * tau)


# ---------------------------------------------------------------- elements
class El:
    """Bouncy sticker. enter: 'bounce' (spring scale + squash) or 'rise' (spring up from below).
    Idle: gentle wiggle / bob. Exit: quick shrink."""

    def __init__(self, img, x, y, t_in, t_out, enter="bounce", snd="bloop", wiggle=2.5, bob=6, scale=1.0, phase=None):
        if scale != 1:
            img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        self.img, self.x, self.y, self.t_in, self.t_out = img, x, y, t_in, t_out
        self.enter, self.snd, self.wiggle, self.bob = enter, snd, wiggle, bob
        self.phase = random.random() * 6.28 if phase is None else phase

    def draw(self, fr, t):
        if not (self.t_in <= t < self.t_out):
            return
        tau = t - self.t_in
        out = clamp((self.t_out - t) / 0.18)
        s = spring(tau) if self.enter == "bounce" else 1.0
        dy = 0.0
        if self.enter == "rise":
            dy = 420 * (1 - spring(tau, 6, 11))
        sq = 0.16 * math.exp(-5 * tau) * math.sin(18 * tau)        # squash & stretch
        sx, sy = max(0.01, s * (1 + sq)), max(0.01, s * (1 - sq))
        sx, sy = sx * (out ** 0.7), sy * (out ** 0.7)
        if sx < 0.02 or sy < 0.02:
            return
        ang = self.wiggle * math.sin(2 * math.pi * 0.9 * t + self.phase)
        dy += self.bob * math.sin(2 * math.pi * 0.7 * t + self.phase)
        im = self.img.resize((max(1, round(self.img.width * sx)), max(1, round(self.img.height * sy))), Image.BILINEAR)
        if abs(ang) > 0.2:
            im = im.rotate(ang, resample=Image.BILINEAR, expand=True)
        fr.alpha_composite(im, (round(self.x - im.width / 2), round(self.y - im.height / 2 + dy)))


class Confetti:
    def __init__(self, t0, x, y, n=90, rain=False, seed=1):
        r = random.Random(seed)
        self.t0, self.ps = t0, []
        for _ in range(n):
            if rain:
                px, py = r.uniform(0, W), r.uniform(-500, -20)
                vx, vy = r.uniform(-60, 60), r.uniform(250, 520)
            else:
                a = r.uniform(0, 2 * math.pi)
                sp = r.uniform(500, 1400)
                px, py, vx, vy = x, y, math.cos(a) * sp, math.sin(a) * sp - 500
            self.ps.append((px, py, vx, vy, r.choice(CONF_COLORS), r.uniform(12, 24), r.uniform(0, 6.28),
                            r.uniform(-9, 9), r.random() < 0.35))
        self.snd = "confetti"
        self.t_in = t0

    def draw(self, fr, t):
        tau = t - self.t0
        if tau < 0 or tau > 3.2:
            return
        d = ImageDraw.Draw(fr)
        for px, py, vx, vy, col, sz, rot, vr, circ in self.ps:
            drag = math.exp(-1.6 * tau)
            x = px + vx * (1 - drag) / 1.6
            y = py + vy * (1 - drag) / 1.6 + 700 * tau * tau / 2 * 0.6
            if y > H + 40:
                continue
            a = 255 if tau < 2.6 else round(255 * (3.2 - tau) / 0.6)
            if circ:
                d.ellipse((x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2), fill=col + (a,))
            else:
                r = rot + vr * tau
                hw, hh = sz * 0.6, sz * 0.3 * abs(math.cos(r * 1.7)) + 2
                c, s_ = math.cos(r), math.sin(r)
                pts = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
                d.polygon(pts, fill=col + (a,))


def scene():
    random.seed(11)
    els = []
    # hook
    els += [El(load("q1"), 390, 300, 0.0, HOOK_END, snd="boing"),
            El(load("atau"), 720, 440, o(1.30), HOOK_END, snd="bloop", wiggle=8),
            El(load("q2"), 560, 570, o(1.68), HOOK_END, snd="boing"),
            El(load("m_worried"), 860, 850, 0.30, HOOK_END, "rise", "whistle", wiggle=5, bob=10, scale=1.05)]
    # hai
    els += [El(load("hai"), 540, 280, o(2.62), o(6.28), snd="bloop"),
            El(load("exp"), 600, 450, o(3.98), o(6.28), snd="pop", wiggle=4)]
    # rawatan akar
    els += [El(load("best"), 520, 330, o(7.24), o(8.85), snd="sparkle"),
            El(load("m_happy"), 860, 830, o(7.40), o(8.85), "rise", "whistle", wiggle=6, bob=12, scale=1.05)]
    # gigi palsu
    els += [El(load("palsu"), 470, 300, o(9.68), o(14.97), snd="boing"),
            El(load("rasa"), 640, 480, o(12.42), o(14.97), snd="bloop", wiggle=4),
            El(load("m_sad"), 860, 830, o(12.60), o(14.97), "rise", "whistle_down", wiggle=3, bob=6, scale=1.05)]
    # bila perlu cabut
    els += [El(load("bila"), 540, 250, L0 + 0.10, L1 - 0.05, snd="boing"),
            El(load("note1"), 520, 480, o(17.78), L1 - 0.05, snd="pop", wiggle=1.5, bob=4),
            El(load("note2"), 560, 700, o(20.40), L1 - 0.05, snd="pop", wiggle=1.5, bob=4),
            El(load("m_shocked"), 870, 930, o(21.42), L1 - 0.05, "rise", "whistle", wiggle=7, bob=8, scale=1.05)]
    # Dr. Smile
    logo = E.with_shadow(Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((300, 300), Image.LANCZOS), 12)
    els += [El(logo, 540, 330, o(24.60), MAIN, snd="boing", wiggle=4),
            El(load("loc"), 540, 1540, o(24.86), MAIN, snd="bloop", wiggle=1),
            El(load("jom"), 540, 570, o(25.24), MAIN, snd="", wiggle=5),
            El(load("m_happy"), 880, 870, o(24.70), MAIN, "rise", "whistle", wiggle=6, bob=12, scale=1.05),
            Confetti(o(25.24), 540, 330, 110, seed=2)]
    # end card
    big = E.with_shadow(Image.open(os.path.join(HERE, "logo.png")).convert("RGBA").resize((420, 420), Image.LANCZOS), 16)
    els += [El(big, 540, 560, MAIN + 0.10, TOTAL + 1, snd="sparkle", wiggle=3, bob=10),
            El(load("end1"), 540, 930, MAIN + 0.45, TOTAL + 1, snd="bloop", wiggle=2),
            El(load("btn"), 540, 1110, MAIN + 0.80, TOTAL + 1, snd="boing", wiggle=5, bob=0),
            El(load("end2"), 540, 1260, MAIN + 1.10, TOTAL + 1, snd="", wiggle=0, bob=0),
            El(load("m_happy"), 840, 1550, MAIN + 0.60, TOTAL + 1, "rise", "whistle", wiggle=7, bob=14, scale=0.9),
            Confetti(MAIN + 0.10, 0, 0, 160, rain=True, seed=5)]
    return els


# ---------------------------------------------------------------- springy camera
BOINGS = [0.0] + [a for a, _ in B.SEG_OUT[1:]] + [o(1.68), o(5.50), o(7.24), o(12.42), o(21.42), o(25.24)]


def zoom_at(t):
    z = 1.0
    for a, b in B.SEG_OUT:
        if a <= t < b:
            z *= 1 + 0.03 * (t - a) / max(0.5, b - a)
    for s in BOINGS:
        tau = t - s
        if 0 <= tau < 0.9:
            z *= 1 + 0.07 * math.exp(-5 * tau) * math.cos(14 * tau) + 0.02 * (1 - math.exp(-5 * tau)) * math.exp(-2 * tau)
    return max(1.0, z)


# ---------------------------------------------------------------- karaoke captions
FONT = ImageFont.truetype(os.path.join(E.FONTS, "Fredoka.ttf"), 84)
FONT.set_variation_by_name("Bold")
CAP_Y = 1340


def draw_caption(fr, idxs, t):
    words = [E.WORDS[i][0] for i in idxs]
    sp = FONT.getlength(" ")
    ws = [FONT.getlength(w) for w in words]
    lines, cur, cw = [], [], 0
    for j, w in enumerate(ws):
        if cur and cw + sp + w > 900:
            lines.append(cur)
            cur, cw = [], 0
        cw += (sp if cur else 0) + w
        cur.append(j)
    lines.append(cur)
    lh = 104
    top = CAP_Y - lh * len(lines) / 2
    d = ImageDraw.Draw(fr)
    starts = [o(E.WORDS[i][1]) for i in idxs]
    active = max([j for j in range(len(idxs)) if starts[j] - 0.03 <= t] or [0])
    for li, line in enumerate(lines):
        lw = sum(ws[j] for j in line) + sp * (len(line) - 1)
        x = (W - lw) / 2
        for j in line:
            tau = t - (starts[j] - 0.03)
            if tau < 0 and j != 0:
                x += ws[j] + sp
                continue                      # word not spoken yet: hidden (karaoke reveal)
            pop = 0.5 + 0.5 * spring(max(0.0, tau), 9, 18)
            y = top + li * lh
            is_act = j == active
            if is_act:
                y -= 14 * math.exp(-6 * max(0, tau)) * abs(math.sin(10 * max(0, tau))) + 4
            col = PINK if is_act else WHITE
            if pop < 0.98:
                # pop-in: draw scaled word as image
                f2 = ImageFont.truetype(os.path.join(E.FONTS, "Fredoka.ttf"), max(8, round(84 * pop)))
                f2.set_variation_by_name("Bold")
                cx = x + ws[j] / 2
                w2 = f2.getlength(words[j])
                yy = y + (84 - 84 * pop) / 2
                d.text((cx - w2 / 2, yy + 8), words[j], font=f2, fill=INK, stroke_width=9, stroke_fill=INK)
                d.text((cx - w2 / 2, yy), words[j], font=f2, fill=col, stroke_width=9, stroke_fill=INK)
            else:
                d.text((x, y + 8), words[j], font=FONT, fill=INK, stroke_width=9, stroke_fill=INK)
                d.text((x, y), words[j], font=FONT, fill=col, stroke_width=9, stroke_fill=INK)
            x += ws[j] + sp


class Captions:
    def __init__(self):
        self.chunks = E.chunk_list()
        self.spans = []
        for k, c in enumerate(self.chunks):
            s = o(E.WORDS[c[0]][1]) - 0.04
            e = o(E.WORDS[self.chunks[k + 1][0]][1]) - 0.04 if k + 1 < len(self.chunks) else o(E.WORDS[c[-1]][2]) + 0.15
            self.spans.append((s, e))

    def draw(self, fr, t):
        for k, (s, e) in enumerate(self.spans):
            if k >= 2 and s <= t < e:      # hook words are already the big stickers
                draw_caption(fr, self.chunks[k], t)
                return


# ---------------------------------------------------------------- sound
def build_sfx(els, path):
    snd = {"boing": lambda: sfx.boing(0.42), "bloop": lambda: sfx.bloop(0.45), "pop": lambda: sfx.pop(0.55),
           "sparkle": lambda: sfx.sparkle(0.3), "whistle": lambda: sfx.slide_whistle(0.28, True),
           "whistle_down": lambda: sfx.slide_whistle(0.28, False, 0.5)}
    ev = []
    for el in els:
        if not el.snd or el.t_in < 0:
            continue
        if el.snd == "confetti":
            ev.append((el.t_in, sfx.pop(0.6)))
            ev.append((el.t_in + 0.03, sfx.sparkle(0.32)))
        else:
            ev.append((el.t_in, snd[el.snd]()))
    sfx.render(ev, TOTAL, path)


# ---------------------------------------------------------------- main
def main():
    raw, out = sys.argv[1], sys.argv[2]
    tmp = os.path.join(HERE, "build")
    base = os.path.join(tmp, "base_c.mp4")
    if not os.path.exists(base) or os.environ.get("REBUILD_BASE"):
        print("building base ...", flush=True)
        B.build_base(raw, base, GRADE_C, vignette="")
    els = scene()
    fx = os.path.join(tmp, "sfx_c.wav")
    build_sfx(els, fx)
    caps = Captions()
    endbg = load("endbg").crop((0, 0, W, H))

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", base, "-i", fx,
         "-filter_complex", "[0:v]format=yuv420p[v];"
                            "[2:a]volume=0.8[f];[1:a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
         "-preset", "medium", "-profile:v", "high", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k",
         "-t", f"{TOTAL:.3f}", out],
        stdin=subprocess.PIPE)
    n, fsz = round(TOTAL * FPS), W * H * 3
    for f in range(n):
        t = f / FPS
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        if t < MAIN:
            vid = Image.frombytes("RGB", (W, H), buf)
            z = zoom_at(t)
            if z > 1.001:
                cw, ch = W / z, H / z
                x0, y0 = clamp(540 - cw / 2, 0, W - cw), clamp(880 - ch / 2, 0, H - ch)
                vid = vid.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
            fr = vid.convert("RGBA")
            if L0 <= t < L1:   # candy tint for the checklist part
                a = round(60 * min(clamp((t - L0) / 0.3), clamp((L1 - t) / 0.3)))
                fr.alpha_composite(Image.new("RGBA", (W, H), (255, 150, 210, a)))
        else:
            # end card slides up like a bubbly curtain
            fr = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
            off = max(0, round(H * (1 - spring(t - MAIN, 9, 8))))
            fr.alpha_composite(endbg, (0, off))
        for el in els:
            el.draw(fr, t)
        if t < MAIN:
            caps.draw(fr, t)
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
