#!/usr/bin/env python3
"""
Unified CLI to list, apply, and preview all 3D .cube LUTs using FFmpeg.

Supports single images or folders, category/LUT selection, optional film grain,
optional Orton soft-glow bloom (clean, orton-only, or both), and comparison grids.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from pathlib import Path
import subprocess
import sys

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
LUTS_ROOT = Path(__file__).resolve().parent


def discover_luts(root: Path = LUTS_ROOT) -> dict[str, list[Path]]:
    """Return {category_dir_name: [sorted .cube Paths]}."""
    catalog: dict[str, list[Path]] = {}
    for sub in sorted(root.iterdir()):
        if not sub.is_dir() or sub.name.startswith(".") or sub.name == "scripts":
            continue
        cubes = sorted(sub.glob("*.cube"))
        if cubes:
            catalog[sub.name] = cubes
    return catalog


def print_catalog(catalog: dict[str, list[Path]]) -> None:
    total = sum(len(v) for v in catalog.values())
    print(f"LUT Library: {LUTS_ROOT} ({total} .cube files)\n")
    for cat, cubes in catalog.items():
        print(f"[{cat}] ({len(cubes)})")
        for c in cubes:
            print(f"  - {c.stem:30s}  ({c.relative_to(LUTS_ROOT)})")
        print()


def resolve_selected_luts(args, catalog: dict[str, list[Path]]) -> list[Path]:
    all_cubes = [c for cubes in catalog.values() for c in cubes]
    by_stem = {c.stem.lower(): c for c in all_cubes}

    selected: list[Path] = []
    seen: set[Path] = set()

    def add(p: Path) -> None:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            selected.append(rp)

    if args.all:
        for c in all_cubes:
            add(c)

    for cat_query in args.category or []:
        q = cat_query.lower()
        matches = [cat for cat in catalog if cat.lower() == q or q in cat.lower()]
        if not matches:
            print(f"Error: category '{cat_query}' not found. Run --list to see categories.", file=sys.stderr)
            sys.exit(1)
        for m in matches:
            for c in catalog[m]:
                add(c)

    for lut_query in args.lut or []:
        p = Path(lut_query)
        if p.is_file():
            add(p)
            continue
        rel = LUTS_ROOT / lut_query
        if rel.is_file():
            add(rel)
            continue
        stem_key = p.stem.lower()
        if stem_key in by_stem:
            add(by_stem[stem_key])
            continue
        # Substring fallback if unique
        subs = [c for c in all_cubes if lut_query.lower() in c.stem.lower()]
        if len(subs) == 1:
            add(subs[0])
        elif len(subs) > 1:
            names = ", ".join(c.stem for c in subs)
            print(f"Error: ambiguous LUT '{lut_query}'; matches: {names}", file=sys.stderr)
            sys.exit(1)
        else:
            print(f"Error: LUT '{lut_query}' not found. Run --list to see available LUTs.", file=sys.stderr)
            sys.exit(1)

    return selected


def build_ffmpeg_cmd(
    src: Path,
    dst: Path,
    lut: Path,
    *,
    interp: str,
    grain: int,
    grain_flags: str,
    orton: bool,
    orton_sigma: float,
    orton_opacity: float,
    orton_mode: str,
    quality: int,
) -> list[str]:
    lut_expr = f"lut3d=file='{lut}':interp={interp}"
    noise_expr = f",noise=alls={grain}:allf={grain_flags}" if grain > 0 else ""

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src)]
    if orton:
        fc = (
            f"[0:v]{lut_expr},split[a][b];"
            f"[b]gblur=sigma={orton_sigma}[blur];"
            f"[a][blur]blend=all_mode={orton_mode}:all_opacity={orton_opacity}{noise_expr}"
        )
        cmd += ["-filter_complex", fc]
    else:
        cmd += ["-vf", f"{lut_expr}{noise_expr}"]

    if dst.suffix.lower() in {".jpg", ".jpeg"}:
        cmd += ["-q:v", str(quality)]
    cmd.append(str(dst))
    return cmd


def run_job(label: str, src: Path, dst: Path, cmd: list[str], skip_existing: bool) -> tuple[str, str, bool, str]:
    if skip_existing and dst.is_file():
        return label, src.name, True, "skipped"
    dst.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return label, src.name, False, res.stderr.strip()
    return label, src.name, True, ""


def build_grids(
    files: list[Path],
    out_root: Path,
    variants: list[tuple[str, str]],
    grid_count: int,
) -> None:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    def load_font(size: int):
        for fp in [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]:
            if Path(fp).exists():
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    # Pick visually diverse landscape-preferred images
    scored = []
    for p in files:
        bgr = cv2.imread(str(p))
        if bgr is None:
            continue
        h_img, w_img = bgr.shape[:2]
        small = cv2.resize(bgr, (200, max(1, int(200 * h_img / w_img))))
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        val = hsv[:, :, 2].astype(np.float32) / 255.0
        sat = hsv[:, :, 1].astype(np.float32) / 255.0
        orient = 1.0 if w_img >= h_img else 0.6
        scored.append((p, float(np.std(val) * np.mean(sat) * orient)))
    scored.sort(key=lambda x: x[1], reverse=True)
    picks = [p for p, _ in scored[:grid_count]] if scored else files[:grid_count]

    title_font = load_font(26)
    label_font = load_font(18)

    for idx_pic, src_img in enumerate(picks, start=1):
        tiles = [("Original", src_img)]
        for folder, title in variants:
            p = out_root / folder / src_img.name
            if p.is_file():
                tiles.append((title, p))

        sample = Image.open(src_img)
        sw, sh = sample.size
        tile_w = 540
        tile_h = int(round(tile_w * sh / sw))
        label_h = 38
        pad = 12
        cols = min(4, len(tiles))
        rows = (len(tiles) + cols - 1) // cols
        header_h = 54

        canvas_w = cols * tile_w + (cols + 1) * pad
        canvas_h = header_h + rows * (tile_h + label_h) + (rows + 1) * pad
        canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 18, 22))
        draw = ImageDraw.Draw(canvas)
        draw.text((pad, 13), f"LUT Comparison Grid — {src_img.name}", fill=(242, 240, 236), font=title_font)

        for i, (lbl, path) in enumerate(tiles):
            r, c = divmod(i, cols)
            x = pad + c * (tile_w + pad)
            y = header_h + pad + r * (tile_h + label_h + pad)
            im = Image.open(path).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            canvas.paste(im, (x, y))
            draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(30, 32, 38))
            draw.text((x + 10, y + tile_h + 9), lbl, fill=(238, 240, 244), font=label_font)

        out_grid = out_root / f"lut_grid_{idx_pic}_{src_img.stem}.jpg"
        canvas.save(out_grid, quality=92)
        print(f"Saved comparison grid: {out_grid}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Apply organized 3D .cube LUTs via FFmpeg with optional film grain and Orton soft-glow bloom.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("input", nargs="?", type=Path, help="Input image file or directory of images")
    p.add_argument("--list", action="store_true", help="List all available categories and LUTs, then exit")

    sel = p.add_argument_group("LUT selection (pick one or more)")
    sel.add_argument("--lut", action="append", metavar="NAME_OR_PATH", help="LUT stem, relative path, or .cube path (repeatable)")
    sel.add_argument("--category", action="append", metavar="CAT", help="Category name or partial match, e.g. 03_landscape_dreamy (repeatable)")
    sel.add_argument("--all", action="store_true", help="Apply every .cube LUT in the library")

    out = p.add_argument_group("Output options")
    out.add_argument("--output-dir", "-o", type=Path, default=None, help="Base output directory (default: input directory)")
    out.add_argument("--flat", action="store_true", help="Write directly into --output-dir without <lut_name> subfolders (single variant only)")
    out.add_argument("--quality", "-q", type=int, default=2, help="FFmpeg JPEG quality (-q:v, 1=best .. 31=lowest)")
    out.add_argument("--skip-existing", action="store_true", help="Skip files that already exist in output")
    out.add_argument("--grid", type=int, default=0, metavar="N", help="Generate N comparison contact sheets (folder inputs)")

    fx = p.add_argument_group("FFmpeg filter & look parameters")
    fx.add_argument("--interp", choices=["nearest", "trilinear", "tetrahedral"], default="tetrahedral", help="FFmpeg lut3d interpolation method")
    fx.add_argument("--grain", type=int, default=5, help="Film grain strength (noise alls=0..100; 0 disables grain)")
    fx.add_argument("--grain-flags", type=str, default="t+u", help="FFmpeg noise flags (allf=t+u, u, a+u, etc.)")
    fx.add_argument("--orton", action="store_true", help="Enable dreamy Orton soft-glow highlight bloom")
    fx.add_argument("--orton-both", action="store_true", help="Render BOTH Clean and + Orton Bloom variants per LUT")
    fx.add_argument("--orton-sigma", type=float, default=18.0, help="Orton Gaussian blur sigma (higher = wider glow)")
    fx.add_argument("--orton-opacity", type=float, default=0.18, help="Orton blend opacity (0.0..1.0; ~0.12-0.25 ideal)")
    fx.add_argument("--orton-mode", choices=["screen", "softlight", "overlay", "lighten"], default="screen", help="Orton FFmpeg blend mode")

    perf = p.add_argument_group("Execution options")
    perf.add_argument("--workers", "-w", type=int, default=min(12, os.cpu_count() or 4), help="Parallel FFmpeg worker threads")
    perf.add_argument("--dry-run", action="store_true", help="Print FFmpeg commands without running them")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    catalog = discover_luts()

    if args.list:
        print_catalog(catalog)
        return 0

    if args.input is None:
        print("Error: provide an input file or directory (or use --list).", file=sys.stderr)
        return 1

    selected = resolve_selected_luts(args, catalog)
    if not selected:
        print("Error: specify --lut, --category, or --all (run --list to browse).", file=sys.stderr)
        return 1

    if args.input.is_file():
        files = [args.input]
        base_out = args.output_dir or args.input.parent
    elif args.input.is_dir():
        files = sorted(p for p in args.input.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
        base_out = args.output_dir or args.input
    else:
        print(f"Error: input path not found: {args.input}", file=sys.stderr)
        return 1

    if not files:
        print(f"No image files found in {args.input}")
        return 0

    orton_modes = [False, True] if args.orton_both else [args.orton]
    variants: list[tuple[Path, bool, str, str]] = []
    for lut in selected:
        for is_orton in orton_modes:
            folder = f"{lut.stem}_orton" if is_orton else lut.stem
            label = f"{lut.stem} + Orton" if is_orton else lut.stem
            variants.append((lut, is_orton, folder, label))

    if args.flat and len(variants) > 1:
        print("Error: --flat can only be used when rendering a single LUT variant.", file=sys.stderr)
        return 1

    jobs = []
    for lut, is_orton, folder, _ in variants:
        for src in files:
            if args.flat:
                dst = base_out / src.name
            elif args.input.is_file() and args.output_dir is None:
                dst = base_out / f"{src.stem}_{folder}{src.suffix}"
            else:
                dst = base_out / folder / src.name
            cmd = build_ffmpeg_cmd(
                src, dst, lut,
                interp=args.interp,
                grain=args.grain,
                grain_flags=args.grain_flags,
                orton=is_orton,
                orton_sigma=args.orton_sigma,
                orton_opacity=args.orton_opacity,
                orton_mode=args.orton_mode,
                quality=args.quality,
            )
            jobs.append((folder, src, dst, cmd))

    if args.dry_run:
        for _, _, _, cmd in jobs[:20]:
            print(" ".join(cmd))
        if len(jobs) > 20:
            print(f"... ({len(jobs) - 20} more commands)")
        return 0

    print(f"Running {len(jobs)} FFmpeg job(s) ({len(variants)} variant(s) x {len(files)} image(s)) with {args.workers} worker(s)...")
    counts = {folder: 0 for _, _, folder, _ in variants}
    skipped = 0
    failures = []

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_job, folder, src, dst, cmd, args.skip_existing) for folder, src, dst, cmd in jobs]
        for fut in as_completed(futs):
            folder, name, ok, msg = fut.result()
            if ok:
                counts[folder] += 1
                if msg == "skipped":
                    skipped += 1
            else:
                failures.append((folder, name, msg))

    for _, _, folder, _ in variants:
        print(f"  {folder:34s}: {counts[folder]}/{len(files)}")
    if skipped:
        print(f"Skipped {skipped} existing file(s).")

    if failures:
        for folder, name, err in failures[:10]:
            print(f"FAILED {folder}/{name}: {err}", file=sys.stderr)
        return 1

    if args.grid > 0 and args.input.is_dir() and not args.flat:
        build_grids(files, base_out, [(folder, label) for _, _, folder, label in variants], args.grid)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
