"""Paint catchlights onto the irises: a large one up-left, a small one down-right, a soft glow at the bottom
and a deeper shade under the lid.

They live in the iris layer, so gaze, blinking and the eye-white clip already handle them.
"""
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
iris = np.array(Image.open(root / "eye_iris_v4.png").convert("RGBA")).astype(float)
H, W = iris.shape[:2]
SS = 8
PUPIL = 0.45        # how much darker the pupil gets, so the white next to it reads


def ellipse(cx, cy, rx, ry, soft=0.0):
    """Coverage of an ellipse on the canvas, antialiased (soft > 0 fades it out towards the rim)."""
    x0, y0, x1, y1 = int(cx - rx) - 2, int(cy - ry) - 2, int(cx + rx) + 3, int(cy + ry) + 3
    yy, xx = (np.mgrid[0:(y1 - y0) * SS, 0:(x1 - x0) * SS] + 0.5) / SS
    d = np.hypot((xx + x0 - cx) / rx, (yy + y0 - cy) / ry)
    v = np.clip((1 - d) / soft, 0, 1) if soft else (d <= 1).astype(float)
    out = np.zeros((H, W))
    out[y0:y1, x0:x1] = v.reshape(y1 - y0, SS, x1 - x0, SS).mean((1, 3))
    return out


def blend(cover, colour):
    iris[..., :3] += (np.array(colour, float) - iris[..., :3]) * cover[..., None]


for x0, x1 in ((0, W // 2), (W // 2, W)):
    half = np.zeros((H, W), bool)
    half[:, x0:x1] = iris[:, x0:x1, 3] > 0
    ys, xs = np.nonzero(half)
    cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
    ring = iris[..., :3].max(2) > 120            # leave the dark outline of the iris alone
    blend(ellipse(cx, cy - 17, 24, 19, 0.6) * 0.5 * half * ring, (104, 66, 190))
    blend(ellipse(cx, cy - 2.5, 4.2, 6.4, 0.25) * PUPIL, (62, 38, 120))
    blend(ellipse(cx, cy + 9.5, 10.5, 5.0, 0.9) * 0.75, (238, 222, 255))
    blend(ellipse(cx - 6.0, cy - 4.0, 4.6, 5.4), (255, 255, 255))
    blend(ellipse(cx + 6.6, cy + 6.8, 2.3, 2.5), (255, 255, 255))

Image.fromarray(np.clip(np.round(iris), 0, 255).astype(np.uint8), "RGBA").save(root / "raw_rgba" / "eye_iris.png")
