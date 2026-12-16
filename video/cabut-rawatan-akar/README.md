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
