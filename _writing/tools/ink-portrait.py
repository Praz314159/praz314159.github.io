"""Convert a raw editorial ink portrait into exact house-indigo (#22398C)
transparent PNG with JPEG noise removed and clean trimmed margins.

Usage:
    python3 ink-portrait.py <input-image> <output.png> [max-size=960]
"""
import sys
import numpy as np
from PIL import Image

INK_RGB = (0x22, 0x39, 0x8C)  # --indigo (#22398C)

def process(src_path, dst_path, max_size=960):
    img = Image.open(src_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32)

    # Luminance (standard Rec.709); pure white=255, dark ink~30-80
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    # Map luminance to smooth ink alpha:
    # >= 244 -> 0 (kills faint JPEG background noise completely)
    # <= 72  -> 1 (full crisp house indigo ink)
    alpha = np.clip((244.0 - lum) / (244.0 - 72.0), 0.0, 1.0)
    # Slight gamma lift (0.9) keeps fine hairlines crisp without thickening them
    alpha = np.power(alpha, 0.92)
    alpha_u8 = np.round(alpha * 255.0).astype(np.uint8)

    # Tight crop to ink bounding box with small uniform padding
    ys, xs = np.where(alpha_u8 > 10)
    if len(xs) > 0:
        pad = 24
        y0 = max(0, int(ys.min()) - pad)
        y1 = min(alpha_u8.shape[0], int(ys.max()) + pad)
        x0 = max(0, int(xs.min()) - pad)
        x1 = min(alpha_u8.shape[1], int(xs.max()) + pad)
        alpha_u8 = alpha_u8[y0:y1, x0:x1]

    h, w = alpha_u8.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = INK_RGB[0]
    out[:, :, 1] = INK_RGB[1]
    out[:, :, 2] = INK_RGB[2]
    out[:, :, 3] = alpha_u8

    res = Image.fromarray(out, mode="RGBA")
    if max(w, h) > max_size:
        res.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    res.save(dst_path, format="PNG", optimize=True)
    print(f"Saved {dst_path} ({res.size[0]}x{res.size[1]}, exact #22398C on transparent)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python3 ink-portrait.py <input> <output.png> [max-size]")
    mx = int(sys.argv[3]) if len(sys.argv) > 3 else 960
    process(sys.argv[1], sys.argv[2], mx)
