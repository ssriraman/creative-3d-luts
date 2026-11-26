import cv2
import numpy as np


def generate_bleached_film_lut(
    output_cube_path: str = "bleached_film.cube",
    size: int = 33,
    black_lift: float = 0.07,
    highlight_roll: float = 0.94,
    warmth: float = 0.05,
):
    # Standard .cube ordering: R changes fastest, then G, then B
    axis = np.linspace(0.0, 1.0, size, dtype=np.float32)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")

    # Reshape to a 2D image (size*size, size, 3) so OpenCV color conversions work directly
    img = np.stack([r, g, b], axis=-1).reshape(size * size, size, 3)

    # 1. White Balance (Warm + slight magenta tint)
    img[:, :, 0] = np.clip(img[:, :, 0] * (1.0 + warmth), 0, 1)
    img[:, :, 1] = np.clip(img[:, :, 1] * (1.0 - warmth * 0.15), 0, 1)
    img[:, :, 2] = np.clip(img[:, :, 2] * (1.0 - warmth * 0.8), 0, 1)

    # 2. Selective HSL Shifts
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Greens -> warm olive & desaturated
    green_mask = np.clip(1.0 - np.abs(h - 115.0) / 45.0, 0, 1)
    h = (h - green_mask * 22.0) % 360.0
    s = np.clip(s * (1.0 - green_mask * 0.40), 0, 1)

    # Blues -> retro aqua/cyan & desaturated
    blue_mask = np.clip(1.0 - np.abs(h - 215.0) / 40.0, 0, 1)
    h = (h - blue_mask * 15.0) % 360.0
    s = np.clip(s * (1.0 - blue_mask * 0.22), 0, 1)

    # Oranges/Skin -> slight luminance lift
    orange_mask = np.clip(1.0 - np.abs(h - 25.0) / 20.0, 0, 1)
    v = np.clip(v + orange_mask * 0.04, 0, 1)

    img = cv2.cvtColor(np.stack([h, s, v], axis=-1), cv2.COLOR_HSV2RGB)

    # 3. Tone Curve (Lifted blacks + midtone S-curve + rolled highlights)
    x_pts = np.array([0.0, 0.25, 0.50, 0.75, 1.0], dtype=np.float32)
    y_pts = np.array([black_lift, 0.23, 0.52, 0.78, highlight_roll], dtype=np.float32)

    lut_x = np.linspace(0, 1, 1024, dtype=np.float32)
    lut_y = np.interp(lut_x, x_pts, y_pts)
    lut_y = cv2.GaussianBlur(lut_y.reshape(1, -1), (1, 51), 0).flatten()

    indices = np.clip((img * 1023).astype(np.int32), 0, 1023)
    img = lut_y[indices]

    # 4. Split Toning (Warm cream highlights, muted teal shadows)
    luma = 0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]
    highlight_mask = np.clip((luma - 0.5) * 2.0, 0, 1)[..., None]
    shadow_mask = np.clip((0.5 - luma) * 2.0, 0, 1)[..., None]

    warm_tint = np.array([1.0, 0.92, 0.78], dtype=np.float32)
    cool_tint = np.array([0.82, 0.95, 0.96], dtype=np.float32)

    img = img * (1 - 0.12 * highlight_mask) + (img * warm_tint) * (0.12 * highlight_mask)
    img = img * (1 - 0.08 * shadow_mask) + (img * cool_tint) * (0.08 * shadow_mask)
    img = np.clip(img, 0.0, 1.0)

    # Write .cube file
    flat_rgb = img.reshape(-1, 3)
    with open(output_cube_path, "w") as f:
        f.write('TITLE "Bleached Film Look"\n')
        f.write(f"LUT_3D_SIZE {size}\n")
        f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
        f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
        for px in flat_rgb:
            f.write(f"{px[0]:.6f} {px[1]:.6f} {px[2]:.6f}\n")

    print(f"Saved {size}x{size}x{size} LUT to {output_cube_path}")


if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).resolve().parent.parent / "01_film_editorial" / "bleached_film.cube"
    out.parent.mkdir(parents=True, exist_ok=True)
    generate_bleached_film_lut(str(out))
