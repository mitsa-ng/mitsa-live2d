"""Key a flat pure-blue (#0000FF) background out of a Gemini part image -> RGBA PNG.

Usage: python3 -I key.py <in.jpg|png> <out.png> [W H]   (W H: resize to the source canvas)
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1:3]
im = Image.open(src).convert("RGB")
if len(sys.argv) > 4:
    im = im.resize((int(sys.argv[3]), int(sys.argv[4])), Image.LANCZOS)
rgb = np.asarray(im, float)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
blueness = b - np.maximum(r, g)                      # bg ~255, every character colour <= ~20
alpha = 1 - np.clip((blueness - 40) / 110, 0, 1)
# drop specks (JPEG noise islands) and tiny holes are left alone
lab, n = ndimage.label(alpha > 0.5)
if n:
    area = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    alpha[np.isin(lab, 1 + np.where(area < 60)[0])] = 0
alpha[alpha < 0.04] = 0
out = rgb.copy()
out[..., 2] = np.where(alpha < 1, np.minimum(b, np.maximum(r, g)), b)   # despill blue fringe
Image.fromarray(np.dstack([out, alpha * 255]).round().astype(np.uint8), "RGBA").save(dst)
a = alpha > 0.5
ys, xs = np.where(a)
assert a.any(), "keyed image is empty"
print(dst, im.size, "opaque%%=%.1f" % (100 * a.mean()), "bbox", xs.min(), ys.min(), xs.max(), ys.max())
