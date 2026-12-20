"""Lift the closed smile line off closed_mouth_source.jpg (pixel-registered with the model) as its own layer."""
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
rgb = np.array(Image.open(root / "closed_mouth_source.jpg").convert("RGB")).astype(float)
x0, y0, x1, y1 = 792, 506, 874, 536
patch = rgb[y0:y1, x0:x1].min(2)
skin, ink = np.median(patch), patch.min()
alpha = np.clip((skin - 14 - patch) / (skin - 14 - ink - 25), 0, 1)
out = np.zeros(rgb.shape[:2] + (4,), np.uint8)
out[y0:y1, x0:x1, :3] = (20, 14, 20)
out[y0:y1, x0:x1, 3] = np.round(alpha * 255)
out[out[..., 3] < 6] = 0
assert not out[[y0, y1 - 1], x0:x1, 3].any() and not out[y0:y1, [x0, x1 - 1], 3].any(), "mouth line touches the crop"
Image.fromarray(out, "RGBA").save(root / "raw_rgba" / "mouth_closed.png")
print("bbox", Image.fromarray(out).getbbox())
