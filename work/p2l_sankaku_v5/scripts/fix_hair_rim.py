"""Give the bangs a continuous skull outline when the head turns.

The skull outline is drawn only on hair_back, so bangs that slide past it show a bare edge. Two outputs:
  hair_front.png  bangs grown out to the inner side of that outline (pixels from hair_back)
  hair_rim.png    the same silhouette in line colour, one line-width larger; it is painted behind hair_back and
                  moves with the bangs, so it appears only on the side where they stick out
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

root = Path(__file__).resolve().parent.parent
raw = root / "raw_rgba"
front = np.array(Image.open(root / "hair_front_v4.png").convert("RGBA"))
back = np.array(Image.open(root / "hair_back_v4.png").convert("RGBA"))
TUFT_Y = 352        # below this the bangs carry their own outline
RIM_Y = 388         # the rim follows the trimmed tufts down to here
REACH = 24          # widest gap between the old bangs edge and the skull outline, px
LINE = 4
cross = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
yy, xx = np.mgrid[0:front.shape[0], 0:front.shape[1]]
# Only the crown; the growth runs out towards the ribbon knot at (705, 230) so it ends without a corner. Nearer the face centre lies the gap between the bangs.
to_bangs = cv2.distanceTransform((front[..., 3] <= 128).astype(np.uint8), cv2.DIST_L2, 5)
crown = (to_bangs < np.clip((xx - 692) * 0.28, 0, REACH)) & (np.hypot(xx - 834, yy - 340) > 120)

light = (back[..., 3] > 250) & (back[..., :3].max(2) > 150) & (yy < TUFT_Y) & crown
solid = front[..., 3] > 128
grown = (solid & (yy < TUFT_Y)).astype(np.uint8)
for _ in range(REACH):      # step by step, so it stops at the outline instead of jumping into the ponytail
    grown = cv2.dilate(grown, cross) & (light | (grown > 0)).astype(np.uint8)
grown = cv2.morphologyEx(grown, cv2.MORPH_CLOSE, disc(5)) & (back[..., 3] > 250).astype(np.uint8)
add = (grown > 0) & crown & (front[..., 3] < 255)
out = front.copy()
out[add] = back[add]

# v4 cut both side tufts square at y=353. Trim them to a curve so their outline tapers in; hair_back has the same
# drawing underneath.
out[(yy < 353) & (out[..., 3] < 200)] = 0
left = np.interp(yy, [300, 330, 353, 388], [664, 666.5, 663, 654])
right = np.interp(yy, [335, 353, 388], [1003, 1001, 1010])
trim = (yy >= 300) & (yy < 388) & ((xx < left) & (xx < 700) | (xx > right) & (xx > 980))
out[trim] = 0
inside = cv2.distanceTransform((out[..., 3] > 128).astype(np.uint8), cv2.DIST_L2, 5)
# The crown edge still carries dark fringe from the outline: repaint it from the hair next to it.
fringe = (inside > 0) & (inside < 4) & (yy < 345) & crown
unknown = (inside < 4).astype(np.uint8)     # transparent pixels hold black, so they must not feed the repaint
out[fringe, :3] = cv2.inpaint(out[..., :3].copy(), unknown, 4, cv2.INPAINT_TELEA)[fringe]
out[fringe, 3] = 255
# The left edge always lies over more hair, so it can fade instead of ending in a hard cut.
fade = (inside > 0) & (xx < 728) & (yy > 236) & (yy < 388) & (inside < 10) & (xx < left + 14 + np.clip(330 - yy, 0, 110))
out[fade, 3] = (out[fade, 3] * np.clip(inside[fade] / 10, 0, 1)).astype(np.uint8)

silhouette = ((out[..., 3] > 128) | fade).astype(np.uint8)
upper = silhouette * (yy < RIM_Y)
rim = cv2.dilate(upper, disc(LINE)) | cv2.erode(silhouette, disc(2))
rim[RIM_Y:] &= silhouette[RIM_Y:]
hull = cv2.distanceTransform((back[..., 3] > 0).astype(np.uint8), cv2.DIST_L2, 5)
rim[(hull < 1.5) & (out[..., 3] < 20)] = 0      # nothing may show in the rest pose
alpha = cv2.GaussianBlur(rim.astype(np.float32) * 255, (3, 3), 0)
rim_rgba = np.zeros_like(out)
rim_rgba[..., :3] = (22, 24, 48)
rim_rgba[..., 3] = alpha.astype(np.uint8)
rim_rgba[alpha < 1] = 0

outside = (rim_rgba[..., 3] > 128) & (back[..., 3] < 20) & (out[..., 3] < 20)
print("added px", int(add.sum()), "| rim px visible at rest", int(outside.sum()))
Image.fromarray(out, "RGBA").save(raw / "hair_front.png")
Image.fromarray(rim_rgba, "RGBA").save(raw / "hair_rim.png")
assert outside.sum() < 200, "the rim would show at rest"
