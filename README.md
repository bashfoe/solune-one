# Solune One

**Design concept. Not a real product.** A portfolio study: over-ear headphones that open into a
table speaker. Brand, form, colours and all numbers are invented.

## Run it

```bash
npm install
npm run dev        # http://localhost:5173
npm run build && npm run preview   # production build on http://localhost:4173
npm test           # player helpers
```

## What is where

| Path | What |
|---|---|
| `index.html`, `src/` | The page: Vite, TypeScript, GSAP ScrollTrigger, Lenis |
| `src/sequence.ts` | Scroll-driven image-sequence player (canvas) |
| `public/sequences/` | The rendered frames (WebP, 12 fps, transparent) and `manifest.json`: `main` is the one continuous move for Hero, Solo, The Turn and Room; `s5` is Inside (horizontal, desktop), `s5m` Inside for phones (vertical) |
| `assets/reference/`, `public/reference/` | Concept images of the design: the source PNGs, and the WebP copies the page shows in the bento tiles and in Inside (calm version) |
| `src/s5-anchors.json` | Where each Inside part ends up in the frame; written by the Blender script, read by the page to place the text cards |
| `blender/build_scenes.py` | Builds the low-poly blocking model, the continuous camera move (S1–S4) and the Inside scene (S5) |
| `blender/solune_blocking.blend` | The result: Blender scenes `MAIN` (S1–S4, 22 s, one camera), `S5` and `S5M` |
| `blender/mp4/` | Camera-move templates per part, 1920×1080, 24 fps; neighbouring parts share their boundary frame |
| `blender/keyframes/` | Those boundary frames as PNG (start/end images) |
| `docs/storyboard.md` | Storyboard |
| `docs/higgsfield-assets.md` | Every image and video to replace later, with prompt drafts |
| `docs/screenshots/` | Desktop (1440) and phone (390): every chapter and every transition |
| `docs/preview-scroll.mp4` | A recorded slow scroll through the page |

## Final renders (Cycles)

The product on the page is rendered in Blender, photoreal, on a transparent background. Needs
Blender 5.2 (`/Applications/Blender 5.2.app`), ffmpeg and cwebp.

| Path | What |
|---|---|
| `blender/build_final.py` | Final parts, materials, studio light. Rig, timings and camera come unchanged from `build_scenes.py` |
| `blender/solune_final.blend` | The result: scenes `MAIN`, `S5`, `S5M` |
| `blender/hdri/` | Studio HDRI for the reflections (Poly Haven, CC0; see `SOURCE.md`) |
| `blender/render_final.sh` | Renders the whole film to `.render/final/<scene>/` (PNG with alpha) plus the table shadow `main_shadow`. Resumable |
| `blender/render_4k.sh` | The same film at 3840x2160 to `.render/final4k/` (`--scale 200 --out`). Resumable, about 3.5 h |
| `blender/publish_final.sh` | Frames -> `public/sequences/` (WebP, 24 fps, alpha, shadow laid under the product), `manifest.json`, Specs close-ups, colour stills. Source, size and quality via `F`, `SCENES`, `SUFFIX`, `W`, `H`, `Q`, `EVERY` (see the file head) |
| `blender/compare.sh` | Test stills next to the reference photos: `docs/screenshots/final_test_N_compare.png` |
| `src/ring-anchors.json` | Where the two marigold rings sit when the product is set down; the page pulses them in CSS |

```bash
B="/Applications/Blender 5.2.app/Contents/MacOS/Blender"
$B -b --factory-startup -P blender/build_final.py                # build and save the .blend, write the anchors
$B -b --factory-startup -P blender/build_final.py -- --check     # collision check, must stay clean after any model change
$B -b --factory-startup -P blender/build_final.py -- --test && blender/compare.sh   # 4 test stills
$B -b --factory-startup -P blender/build_final.py -- --bento --samples 512          # close-ups for the Specs tiles
$B -b --factory-startup -P blender/build_final.py -- --colours --samples 512        # chalk and graphite stills for the Colours section
$B -b --factory-startup -P blender/build_final.py -- --spin --steps 144 --samples 384 --noise 0.008   # 144-view turntable of both colourways (.render/final/spin), resumable
caffeinate -dims blender/render_final.sh                         # the film at 1080p, about 1.5 h on an M5 Max (also renders the shadow pass)
caffeinate -dims blender/render_4k.sh                            # the film at 4K
F=.render/final4k SCENES="main s5" W=2560 H=1440 Q=76 blender/publish_final.sh       # desktop sets, what the page ships
SCENES=main SUFFIX=-m EVERY=2 W=1280 H=720 blender/publish_final.sh                  # phone set main-m
```

The page ships `main` and `s5` at 2560x1440 (24 fps, 66 MB together) for desktop and `main-m`, `s5m` at
1280 wide for phones. `404.html` is a second Vite page (`vite.config.ts`, `src/404.ts`).

## Re-render the low-poly blocking (older placeholders)

Needs Blender 5.2 and ffmpeg.

```bash
npm run render            # overwrites public/sequences/ with the blocking frames
blender/render.sh s5      # one scene
npm run screenshots -- --video   # screenshots plus docs/preview-scroll.mp4 (after npm run build)
```

## Motion and accessibility

Scrolling is damped, never taken over; every scene plays backwards when you scroll back. With
`prefers-reduced-motion`, or without JavaScript, the page shows still images and all text, with no
pinning and no sequences loaded.
