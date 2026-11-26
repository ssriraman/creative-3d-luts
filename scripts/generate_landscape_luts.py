from pathlib import Path
import numpy as np

from generate_creative_luts import (
    apply_curve_1d,
    apply_matrix,
    apply_rgb_curves,
    apply_split_tone,
    from_hsv,
    hue_mask,
    make_grid,
    smoothstep,
    to_hsv,
    write_cube,
)


def apply_vibrance(s: np.ndarray, amount: float) -> np.ndarray:
    """Boost lower/mid saturations smoothly without clipping already-vivid colors."""
    boost = amount * (1.0 - s) * smoothstep(s, 0.04, 0.18)
    return np.clip(s + boost, 0.0, 1.0)


# ---------------------------------------------------------------------------
# 8 Landscape & Dreamy 3D LUTs
# ---------------------------------------------------------------------------

def lut_dreamy_pastel_mist(img: np.ndarray) -> np.ndarray:
    """Airy morning mist: lifted lavender-blue shadows, soft sage greens, peach-cream sky highlights."""
    img = apply_matrix(img, [
        [1.02, 0.01, 0.00],
        [0.01, 1.00, 0.01],
        [0.01, 0.02, 1.01],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)

    # Gentle overall pastel softness
    s = s * 0.86

    # Foliage -> soft misty sage-mint
    m_green = hue_mask(h, 118.0, 52.0) * sg
    h = (h + m_green * 14.0) % 360.0
    s = s * (1.0 - m_green * 0.26)
    v = v + m_green * 0.055

    # Skies/water -> airy periwinkle-aqua
    m_blue = hue_mask(h, 215.0, 48.0) * sg
    h = (h - m_blue * 6.0) % 360.0
    s = s * (1.0 - m_blue * 0.14)
    v = v + m_blue * 0.04

    # Warm sun/earth -> delicate pastel apricot
    m_warm = hue_mask(h, 35.0, 38.0) * sg
    h = (h - m_warm * 6.0) % 360.0
    v = v + m_warm * 0.04

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.22, 0.50, 0.78, 1.0], [0.078, 0.285, 0.555, 0.820, 0.972])
    img = apply_split_tone(
        img,
        shadow_tint=(0.86, 0.90, 1.0), shadow_strength=0.28,
        highlight_tint=(1.0, 0.94, 0.89), highlight_strength=0.22,
        shadow_range=(0.0, 0.58), highlight_range=(0.45, 1.0),
    )
    return img


def lut_dreamy_golden_ethereal(img: np.ndarray) -> np.ndarray:
    """Sun-drenched golden honey haze with soft violet-rose shadow veil (Pro-Mist sunset feel)."""
    img = apply_matrix(img, [
        [1.06, 0.02, -0.01],
        [0.01, 1.00,  0.00],
        [0.00, 0.01,  0.92],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)

    # Foliage -> warm honey-olive glow
    m_green = hue_mask(h, 112.0, 52.0) * sg
    h = (h - m_green * 24.0) % 360.0
    s = s * (1.0 - m_green * 0.20)
    v = v + m_green * 0.04

    # Skies -> warm champagne-aqua
    m_blue = hue_mask(h, 215.0, 48.0) * sg
    h = (h - m_blue * 16.0) % 360.0
    s = s * (1.0 - m_blue * 0.26)
    v = v + m_blue * 0.045

    # Golden sunlight -> rich glowing apricot
    m_gold = hue_mask(h, 40.0, 36.0) * sg
    h = (h - m_gold * 5.0) % 360.0
    s = np.clip(s * (1.0 + m_gold * 0.14), 0.0, 1.0)
    v = v + m_gold * 0.045

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.22, 0.50, 0.78, 1.0], [0.064, 0.265, 0.545, 0.825, 0.968])
    img = apply_split_tone(
        img,
        shadow_tint=(0.93, 0.85, 0.97), shadow_strength=0.22,
        highlight_tint=(1.0, 0.91, 0.76), highlight_strength=0.28,
        shadow_range=(0.0, 0.52), highlight_range=(0.40, 1.0),
    )
    return img


def lut_dreamy_twilight_lavender(img: np.ndarray) -> np.ndarray:
    """Luminous mountain alpenglow: rose-peach sunlit peaks with airy twilight-lavender shadow fill."""
    img = apply_matrix(img, [
        [1.04, 0.00,  0.02],
        [0.00, 0.99,  0.01],
        [0.02, 0.01,  1.03],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)

    # Greens -> pastel seafoam-sage
    m_green = hue_mask(h, 118.0, 50.0) * sg
    h = (h + m_green * 18.0) % 360.0
    s = s * (1.0 - m_green * 0.30)
    v = v + m_green * 0.045

    # Blues -> dreamy violet-periwinkle
    m_blue = hue_mask(h, 218.0, 48.0) * sg
    h = (h + m_blue * 18.0) % 360.0
    s = s * (1.0 - m_blue * 0.10)
    v = v + m_blue * 0.03

    # Warm peaks/clouds -> alpenglow rose-coral
    m_warm = hue_mask(h, 28.0, 38.0) * sg
    h = (h - m_warm * 12.0) % 360.0
    s = np.clip(s * (1.0 + m_warm * 0.12), 0.0, 1.0)
    v = v + m_warm * 0.04

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.22, 0.50, 0.78, 1.0], [0.070, 0.265, 0.540, 0.815, 0.975])
    img = apply_split_tone(
        img,
        shadow_tint=(0.82, 0.80, 1.0), shadow_strength=0.34,
        highlight_tint=(1.0, 0.88, 0.89), highlight_strength=0.25,
        shadow_range=(0.0, 0.58), highlight_range=(0.45, 1.0),
    )
    return img


def lut_dreamy_fairytale_teal_peach(img: np.ndarray) -> np.ndarray:
    """Storybook pastel teal-and-peach: enchanted seafoam-teal shadows & warm peach-cream highlights."""
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)

    # Foliage -> enchanted soft seafoam-teal
    m_green = hue_mask(h, 118.0, 52.0) * sg
    h = (h + m_green * 24.0) % 360.0
    s = s * (1.0 - m_green * 0.20)
    v = v + m_green * 0.035

    # Skies/waters -> dreamy pastel aqua-cyan
    m_blue = hue_mask(h, 215.0, 48.0) * sg
    h = (h - m_blue * 18.0) % 360.0
    s = s * (1.0 - m_blue * 0.12)
    v = v + m_blue * 0.03

    # Earth/sunlight -> luminous peach-apricot
    m_warm = hue_mask(h, 32.0, 36.0) * sg
    h = (h - m_warm * 6.0) % 360.0
    s = np.clip(s * (1.0 + m_warm * 0.10), 0.0, 1.0)
    v = v + m_warm * 0.04

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.22, 0.50, 0.78, 1.0], [0.060, 0.255, 0.535, 0.815, 0.968])
    img = apply_split_tone(
        img,
        shadow_tint=(0.76, 0.96, 0.96), shadow_strength=0.26,
        highlight_tint=(1.0, 0.90, 0.82), highlight_strength=0.24,
        shadow_range=(0.0, 0.55), highlight_range=(0.45, 1.0),
    )
    return img


def lut_nordic_mist_slate(img: np.ndarray) -> np.ndarray:
    """Tranquil Scandinavian fjord & alpine mist: cool slate blues, mossy pine greens, warm ochre accents."""
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)
    s = s * 0.82

    # Pines/moss -> muted cool pine-slate
    m_green = hue_mask(h, 118.0, 52.0) * sg
    h = (h + m_green * 16.0) % 360.0
    s = s * (1.0 - m_green * 0.36)
    v = v * (1.0 - m_green * 0.06)

    # Waters/skies -> moody slate-teal
    m_blue = hue_mask(h, 215.0, 50.0) * sg
    h = (h - m_blue * 10.0) % 360.0
    s = s * (1.0 - m_blue * 0.20)
    v = v * (1.0 - m_blue * 0.04)

    # Keep rustic ochre/copper/wood warm & clean
    m_ochre = hue_mask(h, 30.0, 30.0) * sg
    s = np.clip(s * (1.0 + m_ochre * 0.22), 0.0, 1.0)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.20, 0.50, 0.80, 1.0], [0.054, 0.220, 0.505, 0.800, 0.955])
    img = apply_split_tone(
        img,
        shadow_tint=(0.82, 0.90, 0.98), shadow_strength=0.24,
        highlight_tint=(0.97, 0.98, 0.99), highlight_strength=0.10,
        shadow_range=(0.0, 0.55), highlight_range=(0.50, 1.0),
    )
    return img


def lut_velvia_50_vivid_scenic(img: np.ndarray) -> np.ndarray:
    """Iconic Fuji Velvia 50 slide film: rich emerald greens, deep sapphire skies, glowing magenta-gold sunsets."""
    img = apply_matrix(img, [
        [1.06, -0.03, -0.01],
        [-0.02, 1.05, -0.02],
        [-0.01, -0.02, 1.06],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.20)

    # Vibrance boost without blowing out high-sat channels
    s = apply_vibrance(s, 0.22)

    # Lush emerald greens
    m_green = hue_mask(h, 122.0, 48.0) * sg
    h = (h + m_green * 8.0) % 360.0
    s = np.clip(s * (1.0 + m_green * 0.16), 0.0, 1.0)
    v = v * (1.0 - m_green * 0.04)

    # Deep dramatic sapphire skies
    m_blue = hue_mask(h, 218.0, 46.0) * sg
    h = (h + m_blue * 6.0) % 360.0
    s = np.clip(s * (1.0 + m_blue * 0.20), 0.0, 1.0)
    v = v * (1.0 - m_blue * 0.08)

    # Rich sunset reds & golds
    m_warm = hue_mask(h, 18.0, 38.0) * sg
    s = np.clip(s * (1.0 + m_warm * 0.18), 0.0, 1.0)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.16, 0.38, 0.62, 0.84, 1.0], [0.008, 0.125, 0.365, 0.655, 0.890, 0.990])
    img = apply_split_tone(
        img,
        shadow_tint=(0.90, 0.93, 1.0), shadow_strength=0.10,
        highlight_tint=(1.0, 0.94, 0.96), highlight_strength=0.10,
    )
    return img


def lut_desert_canyon_terracotta(img: np.ndarray) -> np.ndarray:
    """Tailored for sandstone canyons & desert light: rich rust-terracotta rock, turquoise skies, violet shadows."""
    img = apply_matrix(img, [
        [1.05, 0.01, -0.02],
        [0.00, 1.00,  0.00],
        [-0.01, 0.01, 0.97],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)

    # Sandstone / terracotta enrichment
    m_rock = hue_mask(h, 24.0, 34.0) * sg
    h = (h - m_rock * 5.0) % 360.0
    s = np.clip(s * (1.0 + m_rock * 0.20), 0.0, 1.0)

    # Desert skies -> crisp turquoise-cerulean
    m_sky = hue_mask(h, 215.0, 48.0) * sg
    h = (h - m_sky * 14.0) % 360.0
    s = np.clip(s * (1.0 + m_sky * 0.15), 0.0, 1.0)
    v = v * (1.0 - m_sky * 0.06)

    # Sparse desert sagebrush -> dusty sage-olive
    m_sage = hue_mask(h, 115.0, 45.0) * sg
    h = (h - m_sage * 12.0) % 360.0
    s = s * (1.0 - m_sage * 0.24)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.20, 0.50, 0.80, 1.0], [0.025, 0.185, 0.515, 0.835, 0.975])
    img = apply_split_tone(
        img,
        shadow_tint=(0.84, 0.83, 0.99), shadow_strength=0.20,
        highlight_tint=(1.0, 0.93, 0.82), highlight_strength=0.18,
    )
    return img


def lut_dreamy_moonlit_blue_hour(img: np.ndarray) -> np.ndarray:
    """Serene nocturnal/blue-hour dream: luminous cobalt-sapphire shadows, silvery ice highlights, glowing amber accents."""
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.05, 0.22)

    # Foliage -> deep moonlit pine-teal
    m_green = hue_mask(h, 120.0, 52.0) * sg
    h = (h + m_green * 34.0) % 360.0
    s = s * (1.0 - m_green * 0.34)
    v = v * (1.0 - m_green * 0.08)

    # Skies/water -> rich dreamy twilight sapphire
    m_blue = hue_mask(h, 215.0, 52.0) * sg
    h = (h + m_blue * 6.0) % 360.0
    s = np.clip(s * (1.0 + m_blue * 0.14), 0.0, 1.0)

    # Preserve warm sunset strips or cabin lights as soft golden-amber accents
    m_warm = hue_mask(h, 30.0, 30.0) * sg
    s = np.clip(s * (1.0 + m_warm * 0.16), 0.0, 1.0)
    v = v + m_warm * 0.03

    img = from_hsv(h, s, v)
    img = apply_rgb_curves(
        img,
        [0.0, 0.22, 0.50, 0.78, 1.0], [0.032, 0.190, 0.460, 0.760, 0.935],
        [0.0, 0.22, 0.50, 0.78, 1.0], [0.048, 0.235, 0.515, 0.800, 0.960],
        [0.0, 0.22, 0.50, 0.78, 1.0], [0.088, 0.305, 0.585, 0.845, 0.985],
    )
    img = apply_split_tone(
        img,
        shadow_tint=(0.72, 0.84, 1.0), shadow_strength=0.26,
        highlight_tint=(0.93, 0.97, 1.0), highlight_strength=0.16,
        shadow_range=(0.0, 0.60), highlight_range=(0.50, 1.0),
    )
    return img


LANDSCAPE_LUTS = [
    ("03_landscape_dreamy", "dreamy_pastel_mist", "Dreamy Pastel Mist", lut_dreamy_pastel_mist),
    ("03_landscape_dreamy", "dreamy_golden_ethereal", "Dreamy Golden Ethereal", lut_dreamy_golden_ethereal),
    ("03_landscape_dreamy", "dreamy_twilight_lavender", "Dreamy Twilight Lavender", lut_dreamy_twilight_lavender),
    ("03_landscape_dreamy", "dreamy_fairytale_teal_peach", "Dreamy Fairytale Teal & Peach", lut_dreamy_fairytale_teal_peach),
    ("03_landscape_dreamy", "dreamy_moonlit_blue_hour", "Dreamy Moonlit Blue Hour", lut_dreamy_moonlit_blue_hour),
    ("04_landscape_scenic", "nordic_mist_slate", "Nordic Mist & Slate", lut_nordic_mist_slate),
    ("04_landscape_scenic", "velvia_50_vivid_scenic", "Fuji Velvia 50 Vivid Scenic", lut_velvia_50_vivid_scenic),
    ("04_landscape_scenic", "desert_canyon_terracotta", "Desert Canyon Terracotta", lut_desert_canyon_terracotta),
]


def main() -> None:
    root_dir = Path(__file__).resolve().parent.parent
    base = make_grid(33)

    for category, stem, title, fn in LANDSCAPE_LUTS:
        out_dir = root_dir / category
        out_dir.mkdir(parents=True, exist_ok=True)
        graded = fn(base.copy())
        assert not np.isnan(graded).any(), f"NaN in {stem}"
        out_path = out_dir / f"{stem}.cube"
        write_cube(out_path, title, graded, size=33)
        print(f"Generated {category}/{out_path.name} ({title})")


if __name__ == "__main__":
    main()
