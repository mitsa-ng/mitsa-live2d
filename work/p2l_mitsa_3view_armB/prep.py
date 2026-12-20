"""Gemini part JPEGs (pure-blue bg) -> registered-size RGBA parts in nb3_raw/, plus source_rgba.png.

Usage: python3 -I prep.py   (run from anywhere; paths are relative to this file)
Local splits the drawings need: jacket -> front/back, hat -> top/flap, closed mouth from the source.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "nb3_raw"
RAW.mkdir(exist_ok=True)
SRC = Image.open(ROOT / "source.png").convert("RGB")
W, H = SRC.size


def key(im: Image.Image) -> np.ndarray:
    """RGB on #0000FF -> float RGBA array (0..255) at the source canvas size."""
    rgb = np.asarray(im.convert("RGB").resize((W, H), Image.LANCZOS), float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    alpha = 1 - np.clip((b - np.maximum(r, g) - 40) / 110, 0, 1)   # bg blueness ~255, character <= ~20
    lab, n = ndimage.label(alpha > 0.5)
    if n:
        area = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        alpha[np.isin(lab, 1 + np.where(area < 60)[0])] = 0          # JPEG noise islands
    alpha[alpha < 0.04] = 0
    out = rgb.copy()
    out[..., 2] = np.where(alpha < 1, np.minimum(b, np.maximum(r, g)), b)   # despill the blue fringe
    return np.dstack([out, alpha * 255])


def save(name: str, rgba: np.ndarray, clip: bool = True) -> None:
    if clip:                       # a pixel outside the source silhouette is visible and wrong at rest
        rgba = rgba.copy()
        rgba[..., 3] *= SIL
    a = rgba[..., 3] > 127
    assert a.sum() > 50, f"{name}: empty part"
    ys, xs = np.where(a)
    Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), "RGBA").save(RAW / f"{name}.png")
    print(f"{name:13s} opaque={a.sum():8d} bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()})")


def drop_crumbs(rgba: np.ndarray) -> np.ndarray:
    """Cutting hair under the cap leaves stray outline islands; on head turns they float beside the cap."""
    lab, n = ndimage.label(rgba[..., 3] > 40)
    if n > 1:
        area = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        rgba[np.isin(lab, 1 + np.where(area < 0.02 * area.max())[0]), 3] = 0
    return rgba


def part(name: str) -> np.ndarray:
    return key(Image.open(ROOT / "gemini" / f"{name}.jpg"))


src = key(SRC)


def mouth_core_mask() -> np.ndarray:
    """The closed-mouth stroke of the source, incl. its anti-aliased edge."""
    box = np.zeros((H, W), bool); box[895:950, 790:930] = True
    luma = 0.299 * src[..., 0] + 0.587 * src[..., 1] + 0.114 * src[..., 2]
    skin = np.median(src[box & (luma > 200), :3], axis=0)
    return box & (np.abs(src[..., :3] - skin).sum(axis=2) > 12)
SIL = ndimage.binary_dilation(src[..., 3] > 127, iterations=3)
Image.fromarray(src.round().astype(np.uint8), "RGBA").save(ROOT / "source_rgba.png")
sr, sg, sb = src[..., 0], src[..., 1], src[..., 2]

save("mouth_open", part("mouth_open"), clip=False)
for name in ("eye_iris", "eye_lash", "brows"):
    save(name, part(name))
ew = part("eye_white")
ew[..., 3] *= ndimage.binary_erosion(ew[..., 3] > 127, iterations=4)   # far eye: white spilled past the lashes
save("eye_white", ew)

# Body: Gemini stopped the neck right under the chin, so a head tilt opened a gap. Extrude its top rows upward.
body = part("body")
cols = np.where(body[1040, :, 3] > 127)[0]
cols = cols[(cols > 780) & (cols < 960)]                              # the neck, not the shoulders
x0, x1 = cols.min(), cols.max() + 1
top_y = int(np.where((body[:, x0:x1, 3] > 127).mean(axis=1) > 0.9)[0].min())
body[top_y - 80:top_y + 10, x0:x1] = body[top_y + 10:top_y + 16, x0:x1].mean(axis=0)[None]   # below the keyed fringe
save("body", body, clip=False)                                        # hidden behind the face at rest
save("eye_close", part("eye_closed"), clip=False)

# Jacket: Gemini drew the inside lining too. The whole jacket goes behind the body; the copy in front
# of the body keeps only what the source shows as jacket (not shirt / tie / shorts / skin).
jacket = part("jacket")
save("jacket_back", jacket)
not_jacket = ndimage.binary_opening((sr - sg > 12) & (src[..., 3] > 127), iterations=2)   # warm colours
not_jacket = ndimage.binary_dilation(not_jacket, iterations=2)
front = jacket.copy()
front[..., 3] *= ~not_jacket
# dark shirt/belt outlines are not "warm", so thin lining slivers survive the cut: an opening drops them
solid = ndimage.binary_opening(front[..., 3] > 127, iterations=5)
front[..., 3] *= ndimage.binary_dilation(solid, iterations=2)
save("jacket_front", front)

# No hat (user decision 2026-12-20). The hat still sits in the source drawing, so it is only used as a mask:
# where it was, the look source (source_nohat.png) takes Gemini's hair instead, which drew the full crown.
yy, xx = np.mgrid[0:H, 0:W]
hat = part("hat")
hatm = ndimage.binary_dilation(hat[..., 3] > 127, iterations=3)

# Gemini drew a full crown on both hair layers; the two crowns slide apart on turns and show as a double
# outline. The crown belongs to the back hair only: the bangs keep what showed below the hat, fading out
# 40 px into where the hat was so their roots blend into the back hair.
hf = part("hair_front")
d = ndimage.distance_transform_edt(hatm)
hf[..., 3] *= np.clip(1 - d / 40, 0, 1)   # under the old flap too: the back hair has those side locks drawn
hf[..., 3] *= hf[..., 3] > 90          # faint faded strand ends floated as stray dashes on turns
save("hair_front", drop_crumbs(hf), clip=False)

# Face: the bald scalp showed as a pale patch when the bangs slid on a head turn. On the crown and the
# temples keep only a 25 px tuck of skin under the hair and cap, so sliding hair shows the back hair there.
# The forehead and eye area under the bangs stay: the bangs sway over them.
face = part("face")
cover = (hf[..., 3] > 127) | hatm   # the crown (where the hat was) now shows the back hair, not scalp
scalp = (yy < 600) | (((xx > 1150) | (xx < 560)) & (yy < 740))
face[..., 3] *= ~(ndimage.binary_erosion(cover, iterations=25) & scalp)
# NB3 left a grey smudge where the mouth was; it ghosts below the closed mouth on turns. Paint it skin.
# fill from the source skin around the mouth (the face part is re-projected from it everywhere else, so a
# flat median stood out as a blob once the mouth slid on turns)
mb = ndimage.binary_dilation(mouth_core_mask(), iterations=6)
import cv2
face[mb, :3] = cv2.inpaint(np.ascontiguousarray(src[..., :3].clip(0, 255).astype(np.uint8)),
                           mb.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)[mb]
save("face", face)

# Back hair only fills behind the head on turns: nothing below the ear line (it slid out under the chin
# like a beard), and from the ears down nothing wider than the head itself (no flat cut edge showing).
hb = part("hair_back")
head = ndimage.binary_dilation(part("face")[..., 3] > 127, iterations=10)
# soft bottom, and beside the face fade out over 40 px instead of a hard cut (its straight edge showed on turns)
outside = ndimage.distance_transform_edt(~head) * np.clip((yy - 700) / 60, 0, 1)
hb[..., 3] *= np.clip((880 - yy) / 60, 0, 1) * np.clip(1 - outside / 40, 0, 1)
save("hair_back", drop_crumbs(hb), clip=False)   # the crown is outside the hatted source silhouette
# Bangs tips that stick out past the back hair on the right ride a different deformer and poke out on turns
hf[:, 1150:, 3] *= ndimage.binary_dilation((hb[..., 3] > 127) | (face[..., 3] > 127), iterations=4)[:, 1150:]
save("hair_front", drop_crumbs(hf), clip=False)

# Closed mouth: the dark stroke of the source inside the mouth box (the face part has no mouth).
box = np.zeros((H, W), bool)
box[895:950, 790:930] = True
luma = 0.299 * sr + 0.587 * sg + 0.114 * sb
mouth = src.copy()
skin = np.median(src[box & (luma > 200), :3], axis=0)
dist = np.abs(src[..., :3] - skin).sum(axis=2)
core = box & (dist > 12)                                              # stroke incl. its anti-aliased edge
soft = ndimage.binary_dilation(core, iterations=3)
# alpha >= 0.15 over the whole edge: the face under it then counts as hidden and is not re-projected,
# else the face keeps a faint copy of the mouth that ghosts below the real one on head turns
mouth[..., 3] = np.where(soft, np.clip((dist - 12) / 60, 0, 1) * 255, 0)
# Not written to the layout: an opaque patch over the mouth so the face under it keeps its own painted
# skin instead of a re-projected copy of the source mouth (that copy ghosted below the real mouth on turns).
cover = src.copy(); cover[..., 3] = np.where(ndimage.binary_dilation(mouth_core_mask(), iterations=6), 255, 0)
save("mouth_cover", cover, clip=False)
save("mouth_closed", mouth)


# Look source without the hat: the drawing where there was no hat, the hatless part stack where there was.
order = ("jacket_back", "hair_back", "body", "jacket_front", "face", "mouth_closed",
         "eye_white", "eye_iris", "eye_lash", "brows", "hair_front")
comp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for n in order:
    comp = Image.alpha_composite(comp, Image.open(RAW / f"{n}.png"))
comp = np.asarray(comp, float)
nohat = np.where(hatm[..., None], comp, src)
Image.fromarray(nohat.round().clip(0, 255).astype(np.uint8), "RGBA").save(ROOT / "source_nohat.png")

# One outline: on head turns the two hair layers slide apart and each showed its own drawn outline. The front
# layer now carries every hair pixel visible at rest (bangs + the crown and side locks the back hair showed);
# the back layer is only a flat hair-shadow fill inset from the outline, so whatever it exposes reads as hair.
above = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for n in ("body", "jacket_front", "face", "mouth_closed", "eye_white", "eye_iris", "eye_lash", "brows"):
    above = Image.alpha_composite(above, Image.open(RAW / f"{n}.png"))
fa, ba = hf[..., 3] / 255, hb[..., 3] / 255
bvis = (1 - fa) * ba * (1 - np.asarray(above, float)[..., 3] / 255)
alpha = fa + bvis
rgb = (hf[..., :3] * fa[..., None] + hb[..., :3] * bvis[..., None]) / np.maximum(alpha, 1e-6)[..., None]
hair = np.dstack([rgb, alpha * 255])
hair[..., 3] *= hair[..., 3] > 20
save("hair_front", drop_crumbs(hair), clip=False)

# B1 (inset 45) and B2 (inset 110 + all of the cut scalp) still stuck out past the outline on +-25..30 deg turns.
# The crown is solid hair, so deep inside is enough there; only the cut scalp under the strand gaps
# (forehead and temples) needs backing nearer the edge.
solid = hair[..., 3] > 127
shade = np.percentile(nohat[solid][:, :3], 25, axis=0)          # hair shadow tone
inside = ndimage.binary_fill_holes(solid | ((face[..., 3] > 127) & (yy < 700)))
d = ndimage.distance_transform_edt(inside)
scalp_cut = (part("face")[..., 3] > 127) & (face[..., 3] < 127) & (yy < 760)
fill_m = (d > 160) | (ndimage.binary_dilation(scalp_cut, iterations=6) & (d > 60) & (yy > 430))
fill = np.zeros((H, W, 4))
fill[..., :3] = shade
fill[..., 3] = ndimage.gaussian_filter(fill_m.astype(float), 3) * 255   # soft edge, no stroke
save("hair_back", fill, clip=False)
print("shade", shade.round())
