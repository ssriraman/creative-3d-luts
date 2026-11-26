# Creative 3D LUT Library (`33×33×33 .cube`)

A curated collection of **23 standard `33×33×33` `.cube` 3D LUTs** (domain `[0.0, 1.0]`, R-fastest ordering) compatible with **FFmpeg**, **Darktable**, **DaVinci Resolve**, **Lightroom / Photoshop**, and **Affinity Photo**, bundled with a unified FFmpeg batch-processing CLI (`apply_luts.py`).

---

## 1. Directory Structure

```text
creative-3d-luts/
├── README.md                              # This documentation
├── apply_luts.py                          # Unified CLI for single images, batches, Orton bloom & grids
├── scripts/                               # Python source scripts to regenerate or customize LUTs
│   ├── generate_bleached_film_lut.py
│   ├── generate_creative_luts.py
│   └── generate_landscape_luts.py
├── 01_film_editorial/                     # 5 classic film & portrait/event stocks
│   ├── bleached_film.cube
│   ├── cinestill_800t.cube
│   ├── fuji_classic_chrome.cube
│   ├── kodachrome_64.cube
│   └── portra_400_warm_glow.cube
├── 02_cinema_mood/                        # 4 bold cinema & fine-art looks
│   ├── bleach_bypass.cube
│   ├── neon_emerald_wkw.cube
│   ├── pastel_sunset_alpenglow.cube
│   └── technicolor_2strip.cube
├── 03_landscape_dreamy/                   # 5 dreamy, ethereal & pastel landscape looks
│   ├── dreamy_fairytale_teal_peach.cube
│   ├── dreamy_golden_ethereal.cube
│   ├── dreamy_moonlit_blue_hour.cube
│   ├── dreamy_pastel_mist.cube
│   └── dreamy_twilight_lavender.cube
├── 04_landscape_scenic/                   # 3 atmospheric & iconic scenic landscape looks
│   ├── desert_canyon_terracotta.cube
│   ├── nordic_mist_slate.cube
│   └── velvia_50_vivid_scenic.cube
├── 05_monochrome_toning/                  # 3 black-and-white & fine-art print toning looks
│   ├── cyanotype_prussian.cube
│   ├── platinum_selenium_bw.cube
│   └── trix_400_bw.cube
└── 06_experimental_surreal/               # 3 surreal channel-swaps & analog cross-processing looks
    ├── autumn_gold_swap.cube
    ├── e6_c41_cross_process.cube
    └── kodak_aerochrome_ir.cube
```

---

## 2. Complete LUT Catalog (23 `.cube` Files)

### `01_film_editorial/` — Classic Film, Portraits & Events
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `bleached_film` | Warm WB, olive greens, retro cyan blues, lifted blacks (`0.07`), rolled highlights (`0.94`), warm cream/teal split-tone | Nostalgic sunlit portraits, weddings, lifestyle |
| `portra_400_warm_glow` | Creamy peach-gold skin tones, softened emerald-olive foliage, airy open shadows, smooth highlight roll-off | Portraits, engagements, ceremonies, golden hour |
| `kodachrome_64` | Deep velvety blacks, rich cherry/amber reds, crisp cyan-teal skies, punchy documentary contrast | Editorial, street, vibrant fabrics, crisp daylight |
| `fuji_classic_chrome` | Restrained saturation (`84%`), muted earthy greens, cool slate-cyan blues, clean magazine midtone separation | Editorial, documentary, modern architectural portraits |
| `cinestill_800t` | Tungsten-cool cyan shadows paired with warm amber-peach highlight glow | Night receptions, city lights, indoor warm bulbs, dusk |

### `02_cinema_mood/` — Bold Cinema & Fine-Art Grades
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `bleach_bypass` | Optical silver-retention blend: metallic desaturated midtones, dramatic contrast, deep charcoal blacks | High-fashion, moody portraits, dramatic overcast scenes |
| `technicolor_2strip` | 1930s two-strip dye model compressing the spectrum onto vermilion-red and antique patina-cyan | Vintage cinema look, retro editorial storytelling |
| `neon_emerald_wkw` | Deep jade-emerald shadows, rich crimson accents, warm sodium-amber highlights | Late-night cinema mood, moody indoor/foliage scenes |
| `pastel_sunset_alpenglow` | Luminous rose-apricot highlights with airy pastel twilight-lavender shadow fill | Golden-hour portraits, soft romantic editorial |

### `03_landscape_dreamy/` — Dreamy & Ethereal Landscapes *(Pairs great with `--orton`)*
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `dreamy_pastel_mist` | Airy morning haze: lifted lavender-blue shadows, misty sage-mint foliage, peach-cream sky highlights | Misty forests, meadows, lakes, overcast softness |
| `dreamy_golden_ethereal` | Sun-drenched honey-apricot glow with a soft violet-rose shadow veil (Pro-Mist sunset feel) | Backlit fields, golden-hour coastlines, warm meadows |
| `dreamy_twilight_lavender` | Luminous alpenglow rose-coral peaks/highlights with pastel periwinkle-lavender shadows | Mountains, snow, glaciers, aurora, alpine lakes |
| `dreamy_fairytale_teal_peach` | Enchanted misty seafoam-teal shadows & waters paired with luminous warm peach-cream highlights | Waterfalls, fjords, glacial lakes, woodland creeks |
| `dreamy_moonlit_blue_hour` | Serene cobalt-sapphire shadows, silvery ice highlights, preserved warm amber light accents | Blue hour, Arctic ice, twilight mountains, aurora |

### `04_landscape_scenic/` — Atmospheric & Classic Scenic Landscapes
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `nordic_mist_slate` | Moody Scandinavian palette: desaturated slate-teal waters, mossy pine greens, preserved warm ochre accents | Norway, Alaska, Pacific Northwest, moody fjords |
| `velvia_50_vivid_scenic` | Iconic slide-film vibrance: lush emerald greens, deep sapphire skies, velvety blacks, bold contrast | Dramatic mountain vistas, aurora, waterfalls, crisp light |
| `desert_canyon_terracotta` | Enriched sandstone rust/ochre/terracotta, crisp turquoise-cerulean skies, violet canyon shadow fill | Utah, Paria Canyon, badlands, red-rock deserts |

### `05_monochrome_toning/` — Black & White & Print Toning
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `trix_400_bw` | Red/orange-filter luminance mix (`0.56R + 0.36G + 0.08B`) brightening skin and darkening skies with punchy contrast | Timeless portraits, dramatic skies, street photography |
| `platinum_selenium_bw` | Long-scale gallery B&W with cool aubergine-selenium deep shadows rolling into warm cotton-ivory highlights | Fine-art wall prints, portraits, minimalist landscapes |
| `cyanotype_prussian` | 19th-century blueprint monochrome mapped from deep Prussian indigo shadows to warm cream paper highlights | Botanical, architectural, artistic fine-art studies |

### `06_experimental_surreal/` — Surreal & Analog Experimental
| LUT Name | Character & Color Profile | Best For |
| :--- | :--- | :--- |
| `kodak_aerochrome_ir` | Infrared foliage look: rotates saturated greens into vivid crimson/magenta while deepening skies to cobalt (neutrals & skin protected) | Outdoor greenery, forests, editorial portraits in foliage |
| `autumn_gold_swap` | Transforms summer foliage greens into burnished copper/amber autumn hues while keeping skin tones & blue skies natural | Turning summer landscapes or park portraits into autumn |
| `e6_c41_cross_process` | Raw 1990s slide-in-C41 shift: acidic yellow-lime highlights, deep indigo/violet shadows, high contrast | Retro editorial, experimental street & creative shoots |

---

## 3. Using the Unified CLI (`apply_luts.py`)

Run from Linux / macOS / WSL (`bash`). On WSL, Windows drives map under `/mnt/<drive>/` (for example, `C:\Users\<user>\Pictures\...` → `/mnt/c/Users/<user>/Pictures/...`).

### Quick-Start Examples

```bash
# 1. List all 23 LUTs and categories
python3 apply_luts.py --list

# 2. Apply a single LUT to a single photo (writes photo_portra_400_warm_glow.jpg next to it)
python3 apply_luts.py "/path/to/photo.jpg" \
  --lut portra_400_warm_glow

# 3. Apply a single LUT to a folder (creates subfolder <folder>/bleached_film/)
python3 apply_luts.py "/path/to/portraits" \
  --lut bleached_film --grain 8

# 4. Run all Dreamy Landscape LUTs in BOTH Clean and + Orton Bloom modes, plus 3 comparison grids
python3 apply_luts.py "/path/to/landscapes" \
  --category 03_landscape_dreamy --orton-both --grid 3 --workers 16

# 5. Run multiple categories or specific LUTs together
python3 apply_luts.py "/path/to/landscapes" \
  --category 03_landscape_dreamy --category 04_landscape_scenic \
  --orton --orton-sigma 22 --orton-opacity 0.22 --grain 4

# 6. Export directly into a custom folder without creating a LUT-named subfolder (--flat)
python3 apply_luts.py "/path/to/landscapes" \
  --lut dreamy_twilight_lavender --orton \
  --output-dir "/path/to/dreamy_final" --flat

# 7. Preview exact FFmpeg commands without executing anything
python3 apply_luts.py "/path/to/photo.jpg" \
  --lut kodak_aerochrome_ir --orton-both --dry-run
```

---

### Complete CLI Parameter Reference (`apply_luts.py`)

#### Positional & Discovery Arguments
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `input` | Path | *(required unless `--list`)* | Path to a single image (`.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`, `.webp`) or a folder of images (non-recursive). |
| `--list` | Flag | `False` | Print all discovered categories and `.cube` LUTs in `/mnt/e/wsl/luts/` and exit. |

#### LUT Selection Arguments *(pass at least one)*
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--lut NAME_OR_PATH` | String *(repeatable)* | `None` | Select a LUT by stem (e.g. `dreamy_pastel_mist`), relative path (`03_landscape_dreamy/dreamy_pastel_mist.cube`), full path, or unique substring (`aerochrome`). Repeat to run multiple LUTs. |
| `--category CAT` | String *(repeatable)* | `None` | Select an entire category folder by full name (`03_landscape_dreamy`) or partial match (`dreamy`, `monochrome`, `01`). Repeat to combine categories. |
| `--all` | Flag | `False` | Select every `.cube` file across all categories (`23` LUTs). |

#### Output Arguments
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--output-dir`, `-o` | Path | Input directory | Base output directory. By default, outputs go into `<output-dir>/<lut_stem>/` (or `<lut_stem>_orton/`). For a single input file with no `-o`, writes `<name>_<lut_stem>.<ext>` alongside the source file. |
| `--flat` | Flag | `False` | Write output images directly into `--output-dir` without creating a `<lut_stem>` subfolder. Allowed only when rendering a single LUT variant. |
| `--quality`, `-q` | Int (`1..31`) | `2` | FFmpeg JPEG encoder quality (`-q:v`). Lower = higher quality (`1–2` archival/high quality, `3–5` web/sharing, `8+` smaller files). Ignored for PNG/TIFF outputs. |
| `--skip-existing` | Flag | `False` | Skip rendering if the destination file already exists (useful for resuming large batches). |
| `--grid N` | Int | `0` | When processing a folder (without `--flat`), automatically pick `N` visually diverse images and generate labeled comparison contact sheets (`lut_grid_1_<name>.jpg`, etc.). |

#### FFmpeg Filter & Look Arguments
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--interp` | Choice | `tetrahedral` | FFmpeg `lut3d` 3D color interpolation method: `tetrahedral` (smoothest/most accurate, recommended), `trilinear` (slightly faster), or `nearest` (stepped/raw). |
| `--grain` | Int (`0..100`) | `5` | Film grain intensity (`noise=alls=<N>`). Set `0` to disable grain completely. Recommended ranges: `0` = ultra-clean, `4–6` = fine landscape/digital grain, `8–12` = 35mm film grain, `15+` = gritty vintage grain. |
| `--grain-flags` | String | `t+u` | FFmpeg `noise` `allf=` flags controlling grain distribution: `u` (uniform), `t` (temporal, varies per frame in video), `a` (averaged/softer grain), `p` (pattern). Combine with `+`, e.g., `t+u` (crisp film grain) or `a+u` (softer organic grain). |
| `--orton` | Flag | `False` | Enable the dreamy **Orton Soft-Glow Bloom** effect (blends a Gaussian-blurred copy over the LUT-graded image). |
| `--orton-both` | Flag | `False` | Render **both** Clean (`<lut_stem>`) and `+ Orton Bloom` (`<lut_stem>_orton`) variants for every selected LUT. |
| `--orton-sigma` | Float | `18.0` | Gaussian blur radius (`gblur=sigma=`) for the Orton glow layer. Lower (`8–12`) = tight subtle halation around bright edges; medium (`16–24`) = dreamy Pro-Mist/Orton haze; high (`30–50`) = wide ethereal atmosphere. *(Scale up slightly on very high-MP images, e.g., 25–35 for 45MP files.)* |
| `--orton-opacity` | Float (`0.0..1.0`) | `0.18` | Opacity (`blend=all_opacity=`) of the Orton glow layer. `0.10–0.14` = subtle polish, `0.18–0.22` = classic dreamy bloom, `0.28–0.38` = heavy fairytale mist. |
| `--orton-mode` | Choice | `screen` | FFmpeg `blend=all_mode=` for the Orton layer: `screen` (luminous airy highlight bloom, best for dreamy looks), `softlight` (keeps contrast deeper while softening micro-texture), `overlay` (punchier contrast + dreaminess), `lighten` (only blooms bright highlights without lifting darks). |

#### Performance & Debugging Arguments
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--workers`, `-w` | Int | `min(12, CPUs)` | Number of parallel FFmpeg worker processes. On a 24-thread machine, `12–18` gives maximum throughput. |
| `--dry-run` | Flag | `False` | Print the exact FFmpeg commands (up to 20 shown) without executing them. |

---

## 4. Direct FFmpeg Commands (Without Python)

### A. Standard LUT + Film Grain (Single Pass)
```bash
ffmpeg -i input.jpg \
  -vf "lut3d=file='01_film_editorial/bleached_film.cube':interp=tetrahedral,noise=alls=8:allf=t+u" \
  -q:v 2 output.jpg
```

### B. Dreamy Landscape LUT + Orton Soft-Glow Bloom + Fine Grain
```bash
ffmpeg -i input.jpg \
  -filter_complex "[0:v]lut3d=file='03_landscape_dreamy/dreamy_pastel_mist.cube':interp=tetrahedral,split[a][b];[b]gblur=sigma=18[blur];[a][blur]blend=all_mode=screen:all_opacity=0.18,noise=alls=5:allf=t+u" \
  -q:v 2 output_dreamy.jpg
```

### C. Pure LUT Only (Zero Grain, Lossless PNG Output)
```bash
ffmpeg -i input.jpg \
  -vf "lut3d=file='04_landscape_scenic/velvia_50_vivid_scenic.cube':interp=tetrahedral" \
  output.png
```

### D. Applying to Video (`.mp4` / `.mov`)
```bash
ffmpeg -i clip.mp4 \
  -vf "lut3d=file='01_film_editorial/cinestill_800t.cube':interp=tetrahedral,noise=alls=6:allf=t+u" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy clip_graded.mp4
```

### FFmpeg Filter Parameter Summary
- `lut3d=file='<path>':interp=<mode>`
  - `file`: Path to `.cube` file (wrap in single quotes if the path has spaces or Windows colons).
  - `interp`: `tetrahedral` (best color accuracy), `trilinear`, or `nearest`.
- `noise=alls=<0..100>:allf=<flags>`
  - `alls`: Noise/grain strength across all planes (`0` = off, `5` = subtle, `8` = filmic, `15` = heavy).
  - `allf`: `t` (temporal/random per frame), `u` (uniform distribution), `a` (averaged/softer grain).
- `gblur=sigma=<float>`
  - `sigma`: Standard deviation of the Gaussian blur in pixels (`12–28` for Orton glow).
- `blend=all_mode=<mode>:all_opacity=<0.0..1.0>`
  - `all_mode`: `screen`, `softlight`, `overlay`, or `lighten`.
  - `all_opacity`: Blend strength of the blurred layer (`0.12–0.25`).
- `-q:v <1..31>`
  - JPEG compression quality (`2` = visually near-lossless).

---

## 5. Using These `.cube` Files in Darktable & DaVinci Resolve

### Darktable (`lut 3D` module)
1. Open **Darktable → Preferences → Processing → 3D LUT root folder** and point it to your cloned `creative-3d-luts` directory (e.g., `E:\wsl\luts`).
2. In the **Darkroom**, enable the **`lut 3D`** module.
3. Browse into any of the numbered subfolders (`01_film_editorial`, `03_landscape_dreamy`, etc.) and pick a `.cube` file.
4. Set **application color space** to `sRGB` and **interpolation** to `tetrahedral`.
5. Use the module's **opacity slider** (`0–100%`) to dial the look strength gently!

### DaVinci Resolve
1. Open **Project Settings → Color Management → Open LUT Folder** (or add your cloned `creative-3d-luts` directory under **Lookup Tables**).
2. Click **Update Lists** — all 6 numbered subfolders appear directly in the LUT browser.
3. Drag any LUT onto a node and use **Key → Key Output Gain** (`0.0–1.0`) to control intensity.

---

## 6. Regenerating or Customizing the LUTs

All `.cube` files are generated programmatically by the scripts in `scripts/` (requires `numpy`, `scipy`, `opencv-python`). You can edit any curve, hue rotation, or tint and regenerate cleanly:

```bash
# Regenerate bleached_film.cube -> 01_film_editorial/
python3 scripts/generate_bleached_film_lut.py

# Regenerate the 14 creative LUTs -> 01, 02, 05, 06
python3 scripts/generate_creative_luts.py

# Regenerate the 8 landscape LUTs -> 03_landscape_dreamy, 04_landscape_scenic
python3 scripts/generate_landscape_luts.py
```

### Tunable Function Parameters (`generate_bleached_film_lut.py`)
| Parameter | Default | Effect |
| :--- | :--- | :--- |
| `size` | `33` | 3D LUT grid resolution (`17`, `33`, or `65`). `33` is the universal industry standard. |
| `black_lift` | `0.07` | Shadow floor lift (`0.0` = pure black, `0.05–0.09` = faded matte film toe). |
| `highlight_roll` | `0.94` | Highlight ceiling (`1.0` = crisp white, `0.92–0.96` = soft rolled-off film highlights). |
| `warmth` | `0.05` | Warm white-balance push (`0.0` = neutral, `0.03–0.08` = warm golden/magenta cast). |
