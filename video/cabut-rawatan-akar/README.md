# Reel: Cabut atau rawatan akar?

Edited to follow the Dr. Smile example reel (floss gigi) in Drive `Video/Example`.

**Final video:** `output/cabut-atau-rawatan-akar.mp4` (1080×1920, 30fps, ~26s)

## Structure
| Time | Section |
|---|---|
| 0–2s | Hook: **CABUT GIGI** + pill *atau rawatan akar?* + circle inset |
| 2–5s | Lower-third: Dr. Zai · Dentis · 6 tahun pengalaman |
| 5–7s | Badge *PILIHAN UTAMA* + "Rawatan akar" diagram card |
| 7–13s | "Gigi asli vs palsu" card + tag *✕ rasa tak sama* |
| 13–20s | Blurred background: *Bila perlu cabut?* → 01 Tak dapat diselamatkan, 02 Lubang terlalu dalam |
| 20–23s | Dr. Smile logo + location pill |
| 23–26s | Blue end card: Smile *with us* · Tempah temujanji |

Sound effects (synthesised in `sfx.py`): pop when a card appears, whoosh on slides and transitions, ding for the logo and end card.

Captions word by word (Poppins Bold); the spoken word is cream, key words blue.
Grade: HLG HDR → SDR (hable), darker and warmer, vignette; pauses removed with alternating punch-ins.

## Rebuild
```
NODE_PATH=$(npm root -g) node render_assets.js      # assets.html -> build/assets/*.png
python3 edit.py path/to/IMG_1209.MOV output/cabut-atau-rawatan-akar.mp4
```
Needs ffmpeg (zscale, tonemap), Pillow, and Playwright. Fonts: Poppins and Playfair Display (OFL).

---

# Style B: bold kinetic (black / yellow / red)

**Video:** `output/cabut-atau-rawatan-akar_STYLE-B.mp4` (1080×1920, ~26s). Same cut as style A, completely different look.

- Hook: **CABUT** / ATAU / **RAWATAN AKAR?** slam in word by word with screen shake and a white flash
- Grade: high contrast, cooler and desaturated, film grain; slow push-in on every shot plus punch zooms on key words
- Captions: Anton UPPERCASE with a black outline; the active word sits in a yellow box
- Tape stickers (Dr. Zai), a red **PILIHAN #1** stamp, a red marker strike through **GIGI PALSU**, **RASA TAK SAMA**
- "Bila perlu cabut?": full yellow screen, the video shrinks into a tilted polaroid, the checklist gets ticked with a red marker
- Logo + hand-drawn arrow "jom datang!", yellow progress bar at the top, black end card **TEMPAH TEMUJANJI**
- SFX: slam, swipe, tick, shutter, ding (`sfx.py`)

Rebuild:
```
NODE_PATH=$(npm root -g) node render_assets.js assets_b.html build/assets_b
python3 edit_b.py path/to/IMG_1209.MOV output/cabut-atau-rawatan-akar_STYLE-B.mp4
```

---

# Style C: fun & playful

**Video:** `output/cabut-atau-rawatan-akar_STYLE-C-FUN.mp4` (1080×1920, ~26s)

- Bright, warm, saturated grade; springy "boing" zoom on every cut and key word
- Tooth mascot with expressions (worried 😟, happy 😁, sad 😢, shocked 😱) that pops up from the bottom with a slide-whistle
- Pastel sticker bubbles with emoji (Fredoka font) that bounce in with squash-and-stretch and wiggle while on screen
- Karaoke captions: each word pops in as it is spoken, and the active word turns pink and jumps
- "Bila perlu cabut?": pink tint + colourful sticky notes 1 & 2
- Confetti at "Dr. Smile" and on the pastel end card (Smile with us! 💜 · 📅 Tempah temujanji)
- Cartoon SFX: boing, bloop, pop, sparkle, slide whistle (`sfx.py`)

Rebuild:
```
NODE_PATH=$(npm root -g) node render_assets.js assets_c.html build/assets_c
python3 edit_c.py path/to/IMG_1209.MOV output/cabut-atau-rawatan-akar_STYLE-C-FUN.mp4
```
