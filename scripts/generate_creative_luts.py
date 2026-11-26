from pathlib import Path
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator


def make_grid(size: int = 33) -> np.ndarray:
    """Standard .cube RGB grid (R fastest, then G, then B) shaped (size*size, size, 3)."""
    axis = np.linspace(0.0, 1.0, size, dtype=np.float32)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")
    return np.stack([r, g, b], axis=-1).reshape(size * size, size, 3)


def smoothstep(x: np.ndarray, edge0: float, edge1: float) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def hue_mask(h: np.ndarray, center: float, half_width: float) -> np.ndarray:
    """Smooth circular cosine mask in [0, 1] for OpenCV float32 hue in [0, 360)."""
    d = np.abs((h - center + 180.0) % 360.0 - 180.0)
    t = np.clip(d / half_width, 0.0, 1.0)
    return 0.5 * (1.0 + np.cos(np.pi * t))


def apply_curve_1d(arr: np.ndarray, x_pts, y_pts) -> np.ndarray:
    fn = PchipInterpolator(np.asarray(x_pts, dtype=np.float64), np.asarray(y_pts, dtype=np.float64))
    out = fn(np.clip(arr, 0.0, 1.0).astype(np.float64))
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def apply_rgb_curves(img: np.ndarray, rx, ry, gx, gy, bx, by) -> np.ndarray:
    out = np.empty_like(img)
    out[:, :, 0] = apply_curve_1d(img[:, :, 0], rx, ry)
    out[:, :, 1] = apply_curve_1d(img[:, :, 1], gx, gy)
    out[:, :, 2] = apply_curve_1d(img[:, :, 2], bx, by)
    return out


def luma_709(img: np.ndarray) -> np.ndarray:
    return 0.2126 * img[:, :, 0] + 0.7152 * img[:, :, 1] + 0.0722 * img[:, :, 2]


def apply_split_tone(
    img: np.ndarray,
    shadow_tint=(1.0, 1.0, 1.0),
    shadow_strength: float = 0.0,
    highlight_tint=(1.0, 1.0, 1.0),
    highlight_strength: float = 0.0,
    shadow_range=(0.0, 0.55),
    highlight_range=(0.45, 1.0),
) -> np.ndarray:
    y = luma_709(img)
    s_mask = (1.0 - smoothstep(y, shadow_range[0], shadow_range[1]))[..., None]
    h_mask = smoothstep(y, highlight_range[0], highlight_range[1])[..., None]

    out = img.copy()
    if shadow_strength > 0:
        st = np.asarray(shadow_tint, dtype=np.float32)
        # Blend additive lift in deep shadows + multiplicative tint so pure black can pick up tone
        tinted = out * st + (st - np.mean(st)) * 0.06 * (1.0 - y[..., None])
        w = shadow_strength * s_mask
        out = out * (1.0 - w) + tinted * w
    if highlight_strength > 0:
        ht = np.asarray(highlight_tint, dtype=np.float32)
        w = highlight_strength * h_mask
        out = out * (1.0 - w) + (out * ht) * w
    return np.clip(out, 0.0, 1.0)


def apply_matrix(img: np.ndarray, mat) -> np.ndarray:
    m = np.asarray(mat, dtype=np.float32)
    return np.clip(img @ m.T, 0.0, 1.0)


def to_hsv(img: np.ndarray):
    hsv = cv2.cvtColor(np.clip(img, 0.0, 1.0).astype(np.float32), cv2.COLOR_RGB2HSV)
    return hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]


def from_hsv(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    hsv = np.stack([h % 360.0, np.clip(s, 0.0, 1.0), np.clip(v, 0.0, 1.0)], axis=-1).astype(np.float32)
    return np.clip(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB), 0.0, 1.0)


def blend_hue(h: np.ndarray, target_deg: float, weight: np.ndarray) -> np.ndarray:
    """Shortest-arc circular blend from hue h toward target_deg."""
    diff = (target_deg - h + 180.0) % 360.0 - 180.0
    return (h + diff * np.clip(weight, 0.0, 1.0)) % 360.0


def write_cube(path: Path, title: str, img: np.ndarray, size: int = 33) -> None:
    flat = np.clip(img, 0.0, 1.0).reshape(-1, 3)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'TITLE "{title}"\n')
        f.write(f"LUT_3D_SIZE {size}\n")
        f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
        f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
        for r, g, b in flat:
            f.write(f"{r:.6f} {g:.6f} {b:.6f}\n")


# ---------------------------------------------------------------------------
# 14 Creative LUT Definitions
# ---------------------------------------------------------------------------

def lut_portra_400_warm_glow(img: np.ndarray) -> np.ndarray:
    # Subtle golden-warm balance + Portra channel cohesion
    img = apply_matrix(img, [
        [1.04, 0.01, -0.01],
        [0.01, 1.00,  0.00],
        [-0.01, 0.02, 0.94],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)

    m_green = hue_mask(h, 120.0, 50.0) * sg
    h = (h - m_green * 8.0) % 360.0
    s = s * (1.0 - m_green * 0.22)
    v = v + m_green * 0.02

    m_skin = hue_mask(h, 24.0, 28.0) * sg
    h = (h + m_skin * 3.0) % 360.0
    s = s * (1.0 - m_skin * 0.06)
    v = v + m_skin * 0.035

    m_blue = hue_mask(h, 215.0, 45.0) * sg
    h = (h - m_blue * 6.0) % 360.0
    s = s * (1.0 - m_blue * 0.12)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.20, 0.50, 0.78, 1.0], [0.035, 0.215, 0.535, 0.815, 0.968])
    img = apply_split_tone(
        img,
        shadow_tint=(0.98, 0.97, 0.94), shadow_strength=0.06,
        highlight_tint=(1.0, 0.96, 0.88), highlight_strength=0.11,
    )
    return img


def lut_kodachrome_64(img: np.ndarray) -> np.ndarray:
    img = apply_matrix(img, [
        [1.06, -0.03, -0.02],
        [-0.01, 1.01,  0.00],
        [-0.02, 0.03,  1.00],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.20)

    m_red = hue_mask(h, 0.0, 30.0) * sg
    s = s * (1.0 + m_red * 0.22)
    v = v * (1.0 - m_red * 0.06)

    m_yel = hue_mask(h, 46.0, 30.0) * sg
    h = (h - m_yel * 6.0) % 360.0
    s = s * (1.0 + m_yel * 0.12)

    m_green = hue_mask(h, 125.0, 45.0) * sg
    h = (h + m_green * 8.0) % 360.0
    s = s * (1.0 - m_green * 0.14)
    v = v * (1.0 - m_green * 0.08)

    m_blue = hue_mask(h, 220.0, 45.0) * sg
    h = (h - m_blue * 12.0) % 360.0
    s = s * (1.0 + m_blue * 0.14)
    v = v * (1.0 - m_blue * 0.07)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.15, 0.35, 0.55, 0.80, 1.0], [0.012, 0.115, 0.325, 0.575, 0.855, 0.985])
    img = apply_split_tone(
        img,
        shadow_tint=(0.92, 0.95, 1.0), shadow_strength=0.09,
        highlight_tint=(1.0, 0.96, 0.90), highlight_strength=0.09,
    )
    return img


def lut_fuji_classic_chrome(img: np.ndarray) -> np.ndarray:
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)
    s = s * 0.84

    m_blue = hue_mask(h, 215.0, 50.0) * sg
    h = (h - m_blue * 14.0) % 360.0
    s = s * (1.0 - m_blue * 0.22)
    v = v * (1.0 - m_blue * 0.06)

    m_green = hue_mask(h, 115.0, 48.0) * sg
    h = (h - m_green * 16.0) % 360.0
    s = s * (1.0 - m_green * 0.30)
    v = v * (1.0 - m_green * 0.07)

    m_skin = hue_mask(h, 22.0, 26.0) * sg
    v = v + m_skin * 0.02

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.20, 0.50, 0.80, 1.0], [0.025, 0.175, 0.505, 0.825, 0.970])
    img = apply_split_tone(
        img,
        shadow_tint=(0.88, 0.94, 0.98), shadow_strength=0.12,
        highlight_tint=(1.0, 0.98, 0.93), highlight_strength=0.08,
    )
    return img


def lut_cinestill_800t(img: np.ndarray) -> np.ndarray:
    # Tungsten-balanced cool base
    img = apply_matrix(img, [
        [0.95, 0.00, 0.00],
        [0.00, 1.00, 0.01],
        [0.00, 0.02, 1.07],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)

    m_warm = hue_mask(h, 32.0, 36.0) * sg
    h = (h - m_warm * 8.0) % 360.0
    s = s * (1.0 + m_warm * 0.18)
    v = v + m_warm * 0.04

    m_cool = hue_mask(h, 205.0, 50.0) * sg
    h = (h - m_cool * 10.0) % 360.0
    s = s * (1.0 + m_cool * 0.15)

    img = from_hsv(h, s, v)
    img = apply_rgb_curves(
        img,
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.015, 0.195, 0.520, 0.840, 0.990],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.032, 0.220, 0.510, 0.790, 0.960],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.062, 0.260, 0.515, 0.750, 0.895],
    )
    img = apply_split_tone(
        img,
        shadow_tint=(0.74, 0.96, 1.0), shadow_strength=0.18,
        highlight_tint=(1.0, 0.88, 0.72), highlight_strength=0.18,
    )
    return img


def lut_bleach_bypass(img: np.ndarray) -> np.ndarray:
    y = luma_709(img)[..., None]
    desat = y * 0.58 + img * 0.42
    silver = apply_curve_1d(y, [0.0, 0.18, 0.45, 0.70, 0.88, 1.0], [0.005, 0.075, 0.390, 0.740, 0.935, 0.995])

    # Hard-light blend with high-contrast silver layer
    hl = np.where(silver < 0.5, 2.0 * desat * silver, 1.0 - 2.0 * (1.0 - desat) * (1.0 - silver))
    out = desat * 0.55 + hl * 0.45
    out = apply_curve_1d(out, [0.0, 0.18, 0.50, 0.80, 1.0], [0.010, 0.120, 0.490, 0.860, 0.990])
    out = apply_split_tone(
        out,
        shadow_tint=(0.86, 0.92, 0.97), shadow_strength=0.14,
        highlight_tint=(0.99, 0.99, 0.97), highlight_strength=0.06,
    )
    return out


def lut_technicolor_2strip(img: np.ndarray) -> np.ndarray:
    r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
    rec_r = 0.84 * r + 0.16 * g
    rec_bg = 0.60 * g + 0.40 * b
    two_strip = np.stack([
        0.98 * rec_r + 0.05 * rec_bg,
        0.20 * rec_r + 0.80 * rec_bg,
        0.04 * rec_r + 0.86 * rec_bg,
    ], axis=-1)
    two_strip = np.clip(two_strip, 0.0, 1.0)
    out = img * 0.16 + two_strip * 0.84

    # Slight saturation punch on the red/cyan axis
    h, s, v = to_hsv(out)
    s = np.clip(s * 1.15, 0.0, 1.0)
    out = from_hsv(h, s, v)

    out = apply_curve_1d(out, [0.0, 0.22, 0.50, 0.78, 1.0], [0.038, 0.195, 0.510, 0.815, 0.955])
    out = apply_split_tone(
        out,
        shadow_tint=(0.84, 0.97, 0.95), shadow_strength=0.14,
        highlight_tint=(1.0, 0.94, 0.84), highlight_strength=0.14,
    )
    return out


def lut_neon_emerald_wkw(img: np.ndarray) -> np.ndarray:
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)

    m_red = hue_mask(h, 355.0, 28.0) * sg
    s = s * (1.0 + m_red * 0.26)

    m_green = hue_mask(h, 130.0, 52.0) * sg
    h = (h + m_green * 18.0) % 360.0
    s = s * (1.0 + m_green * 0.16)

    m_amber = hue_mask(h, 40.0, 32.0) * sg
    h = (h - m_amber * 5.0) % 360.0
    s = s * (1.0 + m_amber * 0.16)

    img = from_hsv(h, s, v)
    img = apply_rgb_curves(
        img,
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.010, 0.185, 0.515, 0.835, 0.985],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.048, 0.255, 0.525, 0.790, 0.950],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.032, 0.205, 0.445, 0.675, 0.855],
    )
    img = apply_split_tone(
        img,
        shadow_tint=(0.68, 1.0, 0.85), shadow_strength=0.22,
        highlight_tint=(1.0, 0.90, 0.70), highlight_strength=0.18,
    )
    return img


def lut_pastel_sunset_alpenglow(img: np.ndarray) -> np.ndarray:
    img = apply_matrix(img, [
        [1.06, 0.01, 0.00],
        [0.01, 1.00, 0.00],
        [0.02, 0.00, 0.99],
    ])
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.06, 0.22)

    m_green = hue_mask(h, 115.0, 50.0) * sg
    h = (h + m_green * 16.0) % 360.0
    s = s * (1.0 - m_green * 0.26)
    v = v + m_green * 0.05

    m_warm = hue_mask(h, 35.0, 40.0) * sg
    h = (h - m_warm * 10.0) % 360.0
    v = v + m_warm * 0.04

    m_blue = hue_mask(h, 220.0, 45.0) * sg
    h = (h + m_blue * 16.0) % 360.0
    s = s * (1.0 - m_blue * 0.18)
    v = v + m_blue * 0.04

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.25, 0.50, 0.78, 1.0], [0.068, 0.275, 0.550, 0.820, 0.975])
    img = apply_split_tone(
        img,
        shadow_tint=(0.86, 0.82, 1.0), shadow_strength=0.28,
        highlight_tint=(1.0, 0.90, 0.86), highlight_strength=0.22,
    )
    return img


def lut_trix_400_bw(img: np.ndarray) -> np.ndarray:
    # Red/orange-weighted film B&W mix
    y = 0.56 * img[:, :, 0] + 0.36 * img[:, :, 1] + 0.08 * img[:, :, 2]
    y = apply_curve_1d(y, [0.0, 0.15, 0.35, 0.60, 0.82, 1.0], [0.028, 0.105, 0.320, 0.640, 0.880, 0.975])
    return np.stack([y, y, y], axis=-1)


def lut_platinum_selenium_bw(img: np.ndarray) -> np.ndarray:
    y = 0.34 * img[:, :, 0] + 0.54 * img[:, :, 1] + 0.12 * img[:, :, 2]
    y = apply_curve_1d(y, [0.0, 0.20, 0.50, 0.80, 1.0], [0.025, 0.180, 0.510, 0.830, 0.965])
    base = np.stack([y, y, y], axis=-1)
    # Selenium cool aubergine-charcoal shadows + warm ivory-platinum highlights
    return apply_split_tone(
        base,
        shadow_tint=(0.94, 0.90, 0.99), shadow_strength=0.35,
        highlight_tint=(1.0, 0.975, 0.92), highlight_strength=0.30,
        shadow_range=(0.0, 0.50), highlight_range=(0.40, 1.0),
    )


def lut_cyanotype_prussian(img: np.ndarray) -> np.ndarray:
    y = 0.30 * img[:, :, 0] + 0.56 * img[:, :, 1] + 0.14 * img[:, :, 2]
    y = apply_curve_1d(y, [0.0, 0.20, 0.50, 0.80, 1.0], [0.0, 0.150, 0.480, 0.820, 1.0])
    stops = [0.0, 0.25, 0.50, 0.78, 1.0]
    r = apply_curve_1d(y, stops, [0.035, 0.075, 0.185, 0.630, 0.975])
    g = apply_curve_1d(y, stops, [0.095, 0.225, 0.425, 0.775, 0.960])
    b = apply_curve_1d(y, stops, [0.220, 0.440, 0.645, 0.855, 0.925])
    return np.stack([r, g, b], axis=-1)


def lut_kodak_aerochrome_ir(img: np.ndarray) -> np.ndarray:
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.08, 0.25)

    # Foliage greens -> Aerochrome crimson/magenta
    m_foliage = hue_mask(h, 115.0, 58.0) * sg
    h = blend_hue(h, 346.0, m_foliage * 0.95)
    s = np.clip(s * (1.0 + m_foliage * 0.38), 0.0, 1.0)
    v = np.clip(v + m_foliage * 0.08, 0.0, 1.0)

    # Yellow-greens -> vivid coral-red
    m_yg = hue_mask(h, 68.0, 24.0) * sg * (1.0 - m_foliage * 0.5)
    h = blend_hue(h, 6.0, m_yg * 0.75)
    v = np.clip(v + m_yg * 0.04, 0.0, 1.0)

    # Deep cobalt skies
    m_blue = hue_mask(h, 218.0, 48.0) * sg
    h = (h + m_blue * 10.0) % 360.0
    s = np.clip(s * (1.0 + m_blue * 0.22), 0.0, 1.0)
    v = v * (1.0 - m_blue * 0.24)

    # Slight porcelain-gold lift on skin/oranges
    m_skin = hue_mask(h, 25.0, 22.0) * sg
    h = (h + m_skin * 7.0) % 360.0
    s = s * (1.0 - m_skin * 0.12)
    v = np.clip(v + m_skin * 0.03, 0.0, 1.0)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.20, 0.50, 0.80, 1.0], [0.015, 0.160, 0.510, 0.840, 0.985])
    return img


def lut_autumn_gold_swap(img: np.ndarray) -> np.ndarray:
    h, s, v = to_hsv(img)
    sg = smoothstep(s, 0.08, 0.24)

    # Shift summer greens -> burnished copper/amber/gold autumn hues
    m_green = hue_mask(h, 112.0, 52.0) * sg
    h = (h - m_green * 78.0) % 360.0
    s = np.clip(s * (1.0 + m_green * 0.14), 0.0, 1.0)
    v = v * (1.0 - m_green * 0.04)

    # Crisp autumn sky blues
    m_blue = hue_mask(h, 215.0, 45.0) * sg
    h = (h - m_blue * 6.0) % 360.0
    s = np.clip(s * (1.0 + m_blue * 0.10), 0.0, 1.0)
    v = v * (1.0 - m_blue * 0.05)

    img = from_hsv(h, s, v)
    img = apply_curve_1d(img, [0.0, 0.22, 0.50, 0.78, 1.0], [0.024, 0.200, 0.515, 0.815, 0.972])
    img = apply_split_tone(
        img,
        shadow_tint=(0.92, 0.95, 0.99), shadow_strength=0.07,
        highlight_tint=(1.0, 0.94, 0.82), highlight_strength=0.14,
    )
    return img


def lut_e6_c41_cross_process(img: np.ndarray) -> np.ndarray:
    img = apply_rgb_curves(
        img,
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.008, 0.180, 0.545, 0.845, 0.985],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.015, 0.205, 0.560, 0.865, 0.990],
        [0.0, 0.22, 0.50, 0.76, 1.0], [0.095, 0.275, 0.460, 0.650, 0.805],
    )
    h, s, v = to_hsv(img)
    s = np.clip(s * 1.16, 0.0, 1.0)
    img = from_hsv(h, s, v)
    img = apply_split_tone(
        img,
        shadow_tint=(0.82, 0.84, 1.0), shadow_strength=0.18,
        highlight_tint=(0.98, 1.0, 0.80), highlight_strength=0.16,
    )
    return img


LUTS = [
    ("01_film_editorial", "portra_400_warm_glow", "Portra 400 Warm Glow", lut_portra_400_warm_glow),
    ("01_film_editorial", "kodachrome_64", "Kodachrome 64", lut_kodachrome_64),
    ("01_film_editorial", "fuji_classic_chrome", "Fuji Classic Chrome", lut_fuji_classic_chrome),
    ("01_film_editorial", "cinestill_800t", "CineStill 800T Tungsten", lut_cinestill_800t),
    ("02_cinema_mood", "bleach_bypass", "Bleach Bypass Silver", lut_bleach_bypass),
    ("02_cinema_mood", "technicolor_2strip", "2-Strip Technicolor", lut_technicolor_2strip),
    ("02_cinema_mood", "neon_emerald_wkw", "Neon Emerald WKW", lut_neon_emerald_wkw),
    ("02_cinema_mood", "pastel_sunset_alpenglow", "Pastel Sunset Alpenglow", lut_pastel_sunset_alpenglow),
    ("05_monochrome_toning", "trix_400_bw", "Tri-X 400 Red-Filter BW", lut_trix_400_bw),
    ("05_monochrome_toning", "platinum_selenium_bw", "Platinum Selenium Print", lut_platinum_selenium_bw),
    ("05_monochrome_toning", "cyanotype_prussian", "Cyanotype Prussian Blue", lut_cyanotype_prussian),
    ("06_experimental_surreal", "kodak_aerochrome_ir", "Kodak Aerochrome IR", lut_kodak_aerochrome_ir),
    ("06_experimental_surreal", "autumn_gold_swap", "Autumn Gold Swap", lut_autumn_gold_swap),
    ("06_experimental_surreal", "e6_c41_cross_process", "E6 to C41 Cross-Process", lut_e6_c41_cross_process),
]


def main() -> None:
    root_dir = Path(__file__).resolve().parent.parent
    base = make_grid(33)

    for category, stem, title, fn in LUTS:
        out_dir = root_dir / category
        out_dir.mkdir(parents=True, exist_ok=True)
        graded = fn(base.copy())
        assert not np.isnan(graded).any(), f"NaN in {stem}"
        out_path = out_dir / f"{stem}.cube"
        write_cube(out_path, title, graded, size=33)
        print(f"Generated {category}/{out_path.name} ({title})")


if __name__ == "__main__":
    main()
