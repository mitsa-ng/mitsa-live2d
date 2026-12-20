"""Fix hair_bangs fragmentation/hat-gap and smooth back_hair silhouette."""
import json
import shutil
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
studio_parts = Path("/Users/mac/Movies/L2D/studio/public/characters/mitsa_shou/parts")
layout_path = root / "layout.json"
layout = json.loads(layout_path.read_text(encoding="utf-8"))

# 1. Restore clean hair_bangs.png and back_hair.png from studio_parts
for pid in ("hair_bangs", "back_hair"):
    shutil.copy2(studio_parts / f"{pid}.png", root / "parts" / f"{pid}.png")

# 2. Extend hair_bangs upward under the hat brim (+32px) & fill small interior pinholes
bangs_layer = next(l for l in layout["layers"] if l["id"] == "hair_bangs")
bangs_path = root / bangs_layer["image"]["path"]
b_im = Image.open(bangs_path).convert("RGBA")
b_arr = np.array(b_im)

# Fill small enclosed pinholes (< 200px) inside hair_bangs so mesh doesn't fragment
ba = (b_arr[..., 3] > 12).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(1 - ba, connectivity=4)
border = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
hole_ids = [i for i in range(1, n) if i not in border and st[i, cv2.CC_STAT_AREA] <= 200]
holes = np.isin(lab, hole_ids) & (ba == 0)
if holes.any():
    rgb = cv2.inpaint(np.ascontiguousarray(b_arr[..., :3]), holes.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
    b_arr[holes, :3] = rgb[holes]
    b_arr[holes, 3] = 255

# Pad top by 32px and smear the topmost opaque hair pixels upward to tuck under hat
PAD_TOP = 32
bh, bw = b_arr.shape[:2]
ext = np.zeros((bh + PAD_TOP, bw, 4), dtype=np.uint8)
ext[PAD_TOP:] = b_arr
for x in range(bw):
    ys = np.where(b_arr[:, x, 3] > 128)[0]
    if len(ys) > 0:
        y0 = ys[0]
        # Only extend if this column is in the upper bangs region (y0 < 120 in local coords)
        if y0 < 120:
            fill_y0 = max(0, y0)  # y0 + PAD_TOP - PAD_TOP
            fill_y1 = y0 + PAD_TOP
            ext[fill_y0:fill_y1, x] = b_arr[y0, x]

Image.fromarray(ext, "RGBA").save(bangs_path, optimize=True)
bangs_layer["image"]["width"] = bw
bangs_layer["image"]["height"] = bh + PAD_TOP
bangs_layer["rect"]["top"] = float(bangs_layer["rect"]["top"]) - PAD_TOP
bangs_layer["rect"]["height"] = float(bh + PAD_TOP)

# 3. Smooth back_hair.png into a rounded nape/behind-ear silhouette (no hat halo, no straight cut)
bh_layer = next(l for l in layout["layers"] if l["id"] == "back_hair")
bh_path = root / bh_layer["image"]["path"]
bh_im = Image.open(bh_path).convert("RGBA")
bh_arr = np.array(bh_im)
# Reset rect to original studio bounds (x=66, y=46, w=645, h=560)
bh_layer["rect"] = {"left": 66.0, "top": 46.0, "width": float(bh_arr.shape[1]), "height": float(bh_arr.shape[0])}
bh_layer["image"]["width"] = int(bh_arr.shape[1])
bh_layer["image"]["height"] = int(bh_arr.shape[0])

hh, hw = bh_arr.shape[:2]
yy, xx = np.ogrid[:hh, :hw]
cy = 46 + yy
cx = 66 + xx

# Rounded ellipse centered behind head/nape (cx=355, cy=405), rx=215, ry=165
# Keeps hair behind ears & neck while staying well inside hat crown and above chin
ell = (((cx - 355) / 215.0) ** 2 + ((cy - 405) / 165.0) ** 2) <= 1.0
bh_arr[~ell, 3] = 0
Image.fromarray(bh_arr, "RGBA").save(bh_path, optimize=True)

# 4. Keep hand_R from swinging away from chin/mouth
for layer in layout["layers"]:
    if layer["id"] == "hand_R":
        layer["tags"] = ["object"]

layout_path.write_text(json.dumps(layout, ensure_ascii=False, indent=2), encoding="utf-8")
print("Fixed hair_bangs, back_hair, and hand_R in layout.json")
