"""Replace the white teeth band of the open mouth with the mouth-cavity colour drawn right below it."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
img = np.array(Image.open(root / "mouth_open_v4.png").convert("RGBA"))
low = img[..., :3].min(2).astype(float)
X0, X1, TOP, BOTTOM = 802, 862, 502, 520      # the teeth band

rows = {}
for x in range(X0, X1 + 1):
    first = TOP + int(np.argmax((low[TOP:BOTTOM, x] < 80) & (img[TOP:BOTTOM, x, 3] > 200)))
    up = first + int(np.argmin(low[first:first + 2, x]))        # upper lip line, not the one under the teeth
    tooth = up + 1 + int(np.argmax(low[up + 1:up + 9, x]))
    line = tooth + 1 + int(np.argmin(low[tooth + 1:tooth + 8, x]))                                  # line under the teeth
    rows[x] = (up, tooth, line + 3) if low[tooth, x] > 120 else (up, up + 1, up + 6)
cavity = np.array([img[rows[x][2]:rows[x][2] + 2, x, :3].mean(0) for x in rows])
cavity = cv2.GaussianBlur(cavity.astype(np.float32).reshape(-1, 1, 3), (1, 9), 0).reshape(-1, 3)
for (x, (up, tooth, end)), colour in zip(rows.items(), cavity):
    for y in range(up + 1, end):
        shade = min(1.0, low[y, x] / 235) if y <= tooth else 1.0       # keep the soft inner edge of the lip line
        img[y, x, :3] = colour * shade

left = [(x, y) for x, (up, _, _) in rows.items() for y in range(up + 1, BOTTOM) if img[y, x, :3].min() > 200]
assert not left, f"tooth pixels left at {left}"
Image.fromarray(img, "RGBA").save(root / "raw_rgba" / "mouth_open.png")
