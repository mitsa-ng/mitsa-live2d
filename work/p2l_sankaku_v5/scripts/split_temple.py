"""Make the hair between the ribbon and the long side lock read as one piece while the head turns.

The strokes fanning out from the ribbon were drawn on hair_back, so the bangs cut them off as they slid across.
  hair_back.png    the same drawing without those strokes
  hair_temple.png  copy of the bangs, painted under the strokes; supplies the temple fill
  hair_gather.png  the strokes; they stay with the ribbon, over the temple and under the side lock
  hair_front.png   the bangs without the temple fill
  ear.png          the ear on the ribbon side, painted over the temple so its outline is never cut
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

root = Path(__file__).resolve().parent.parent
raw = root / "raw_rgba"
load = lambda p: np.array(Image.open(p).convert("RGBA"))
save = lambda a, n: Image.fromarray(a.astype(np.uint8), "RGBA").save(raw / f"{n}.png")
disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
back, front = load(root / "hair_back_v4.png"), load(raw / "hair_front.png")
H, W = back.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(float)

# hair_back leftovers from v4: light cut-out halo along the outline, and a ghost of the parting mark on the crown
depth_b = cv2.distanceTransform((back[..., 3] > 0).astype(np.uint8), cv2.DIST_L2, 5)
halo = (depth_b > 0) & (depth_b < 4) & (back[..., :3].min(2) > 60) & (np.ptp(back[..., :3].astype(int), axis=2) < 90)
back[halo, :3] = (22, 24, 48)
back[halo, 3] = (back[halo, 3] * np.clip(depth_b[halo] / 3, 0, 1)).astype(np.uint8)
ghost = (xx > 812) & (xx < 862) & (yy > 184) & (yy < 228) & (depth_b > 10)
ghost_hair = np.median(back[232:250, 815:860, :3].reshape(-1, 3), axis=0)
back[ghost & (np.abs(back[..., :3] - ghost_hair).max(2) > 5), :3] = ghost_hair

def dehalo(img, where):
    """Turn the light cut-out fringe outside the line art into a soft edge of the line itself."""
    d = cv2.distanceTransform((img[..., 3] > 0).astype(np.uint8), cv2.DIST_L2, 5)
    fringe = where & (d > 0) & (d < 3) & (img[..., :3].min(2) > 90) & (np.ptp(img[..., :3].astype(int), axis=2) < 60)
    img[fringe, :3] = (22, 18, 34)
    edge_a = ramp(cv2.GaussianBlur((img[..., 3] > 128).astype(np.float32), (0, 0), 1.2), 0.5, 0.95)   # 0 at the old cut edge, so no stairs stay
    band = where & (d > 0) & (d < 4)
    img[band, 3] = np.minimum(edge_a[band] * 255, 255).astype(np.uint8)
    return img


dehalo(front, yy > 390)
# the lower skull outline was cut out with stair steps: rebuild its edge from a blurred mask
nape = (xx > 640) & (yy > 372) & (yy < 620)
smooth = ramp(cv2.GaussianBlur((back[..., 3] > 128).astype(np.float32), (0, 0), 1.8), 0.3, 0.7)
new = nape & (smooth > 0) & (back[..., 3] < 255)
back[new, :3] = (22, 24, 48)
back[nape, 3] = (smooth[nape] * 255).astype(np.uint8)

# --- strokes on hair_back: anything darker than the plain hair inside the skull, next to the ribbon
skull_edge = np.interp(yy, [212, 230, 262, 285, 310, 350, 400], [722, 707, 686, 672, 663, 659, 662])
line = (back[..., :3].max(2) < 110) & (back[..., 3] > 128)
for y in range(372, 500):       # below the knot, read the inner side of the outline off the drawing so it is never erased
    x = 650 + int(np.argmax(line[y, 650:730]))
    skull_edge[y] = x + int(np.argmin(line[y, x:x + 20])) - 1
zone = (xx > skull_edge + np.where(yy < 262, 8, 4)) & (xx < 805) & (yy > 214) & (yy < 500)
plain = np.median(back[260:330, 760:800, :3].reshape(-1, 3), axis=0)
marks = zone & (np.abs(back[..., :3] - plain).max(2) > 14)
marks = cv2.dilate(marks.astype(np.uint8), disc(2)).astype(bool) & zone & ~(line & (xx < skull_edge + 5))
clean = np.where(marks[..., None], plain, back[..., :3].astype(float))

diff = np.abs(back[..., :3] - clean).max(2)
knot = np.hypot(xx - 690, yy - 262)
gather_a = ramp(diff, 5, 22) * marks * (1 - ramp(yy, 335, 372))   # gone before the ear, which rises on an upward look
gather_a *= np.where(yy < 285, 1 - ramp(knot, 34, 62), 1)      # the upper strokes run over the crown: fade them out
gather = np.dstack([back[..., :3], gather_a * 255])
gather[gather_a == 0] = 0
inked = cv2.dilate((marks & (diff > 70)).astype(np.uint8), disc(2)).astype(bool)
shade = cv2.inpaint(back[..., :3].copy(), inked.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
keep = ramp(yy, 400, 490)[..., None]      # the shade only starts beside the ear; above it all hair is one colour
new_back = back.astype(float)
new_back[..., :3] = np.where(marks[..., None], clean * (1 - keep) + shade * keep, back[..., :3])

# bits of those strokes also came along when fix_hair_rim.py grew the crown
stray = (xx < 765) & (yy < 256) & (front[..., 3] > 0) & (np.abs(front[..., :3] - plain).max(2) > 14) & (xx < 727 + (256 - yy))
front[stray, :3] = plain

# --- the bangs: everything between the ribbon and the outline of the side lock is temple
guide = np.interp(yy[:, 0], [251, 270, 293, 326, 358, 392, 418], [732, 722, 713, 704, 697, 691, 688])
dark = front[..., :3].max(2).astype(float)
lock = np.array([g - 6 + np.argmin(dark[y, int(g) - 6:int(g) + 7]) if 252 <= y <= 418 else g for y, g in enumerate(guide)])
lock[252:419] = cv2.GaussianBlur(lock[252:419].reshape(-1, 1), (1, 9), 0).ravel()
left = ramp(lock[:, None] - xx, 2.0, 3.0) * (yy > 250)
cut = left * ramp(yy, 250, 262) * (yy < 424)
new_front = front.astype(float)
new_front[..., 3] *= 1 - cut

# temple fill: no strokes of its own, its colour carried on under the lock outline
solid = front[..., 3] > 0
temple = front.astype(float)
area = solid & (yy > 246) & (yy < 400) & (xx < lock[:, None] + 7)
ink = area & (np.abs(front[..., :3] - plain).max(2) > 60)
ink = cv2.dilate(ink.astype(np.uint8), disc(2)).astype(bool) & area
fill = cv2.inpaint(front[..., :3].copy(), (ink | ~solid).astype(np.uint8), 5, cv2.INPAINT_TELEA)
temple[ink, :3] = fill[ink]
inner = cv2.erode((front[..., 3] > 200).astype(np.uint8), disc(2)).astype(bool)
temple[~inner & ~area] = 0
temple[(yy > 394) & ~inner] = 0

# the tuft outline over the ear grows out of nothing instead of starting as a full-width line
# and the tuft takes the plain hair colour: its own darker shade stood out as a patch above the ear
INK = np.array([22, 24, 48])
for layer in (new_front, temple):
    here = (yy > 250) & (yy < 425) & (xx < lock[:, None]) & solid
    t = ramp(layer[..., 2], 48, 205)
    t[(yy < 392) & (xx > 671) & (xx < lock[:, None] - 5)] = 1          # leftover strand line inside the tuft
    layer[..., :3] = np.where(here[..., None], INK + (plain - INK) * t[..., None], layer[..., :3])
tuft = (xx < 672) & (yy > 340) & (yy < 414) & solid
tuft &= cv2.distanceTransform((front[..., 3] > 0).astype(np.uint8), cv2.DIST_L2, 5) < 8
edge = plain
fade = ramp(yy, 386, 414)[..., None]
for layer in (new_front, temple):
    layer[..., :3] = np.where(tuft[..., None], layer[..., :3] * fade + edge * (1 - fade), layer[..., :3])

# The skull line of the face must not peek out beside the hair on the ribbon side: pull it in above that ear.
face = load(root / "face_base_v4.png")
depth = cv2.distanceTransform((face[..., 3] > 128).astype(np.uint8), cv2.DIST_L2, 5)
face[..., 3] = (face[..., 3] * ramp(depth - 18 * (1 - ramp(yy, 350, 396)) * (1 - ramp(xx, 740, 800)), -1, 1 + 1e-6)).astype(np.uint8)
dehalo(face, yy > 396)
# The ear's top line runs into the cheek line at (698, 405). Above that the cheek line crossed the hairline: cut it there.
whole_face = face.copy()
face[(yy < 404) & (xx < 704), 3] = 0
save(face, "face_base")
ear = whole_face
ear[~((yy > 396) & (yy < 499) & (xx < 701.5 + (yy - 405) * 0.326)) | ((xx > 690) & (yy < 397.5 + (xx - 688) * 0.5))] = 0
save(ear, "ear")
# the hairline from ear to side lock, taken over from the bangs, which no longer carry it
arch = (xx >= 664) & (xx < lock[:, None] + 3) & (yy > 386) & (yy < 424)
temple[arch] = front[arch]
tone = ramp(temple[..., 2], 48, 205)[..., None]
tone[(yy < 396) & (xx < lock[:, None] - 5) | (yy < 414) & (xx < 671)] = 1     # strand end and the left side of the tip
temple[..., :3] = np.where(arch[..., None], INK + (plain - INK) * tone, temple[..., :3])
# the tuft's pointed tip used to hang over the ear as a loose line: hair ends behind the ear instead
temple[..., 3] *= 1 - (1 - ramp(xx, 665, 669)) * ramp(yy, 368, 386)
ribbon = load(root / "ribbon_hair_v4.png")
save(dehalo(ribbon, np.ones_like(xx, bool)), "ribbon_hair")
# right tuft: same taper, but by transparency, since hair_back draws the identical outline underneath
depth_f = cv2.distanceTransform((front[..., 3] > 0).astype(np.uint8), cv2.DIST_L2, 5)
outline = (xx > 992) & (yy > 320) & (yy < 414) & (depth_f < 5.5)     # no wider than the line: hair_rim shows through here
for layer in (new_front, temple):
    layer[..., 3] = np.where(outline, layer[..., 3] * ramp(yy, 350, 412), layer[..., 3])

# where that outline is gone, the rim behind it must move in too, or it shows as a double-width line
rim = load(raw / "hair_rim.png")
far = cv2.distanceTransform((new_front[..., 3] < 128).astype(np.uint8), cv2.DIST_L2, 5)
side_r = (xx > 985) & (yy > 300) & (yy < 416)
rim[..., 3] = np.where(side_r, rim[..., 3] * (1 - ramp(far, 4, 5.5)), rim[..., 3]).astype(np.uint8)
save(rim, "hair_rim")

save(new_back, "hair_back"); save(gather, "hair_gather"); save(temple, "hair_temple"); save(new_front, "hair_front")
box = lambda a: Image.fromarray(a[..., 3].astype(np.uint8)).getbbox()
print("bbox front", box(front), "->", box(new_front), "temple", box(temple), "gather", box(gather))
assert all(abs(a - b) <= 3 for a, b in zip(box(front)[1:], box(new_front)[1:])), "bangs and temple must deform alike"
