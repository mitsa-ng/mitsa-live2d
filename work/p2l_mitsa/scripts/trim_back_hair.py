"""Trim back_hair.png so it stays tucked behind hair/ears and never peeks past the hat or chin on head turns."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
layout_path = root / "layout.json"
layout = json.loads(layout_path.read_text(encoding="utf-8"))

bh_layer = next(l for l in layout["layers"] if l["id"] == "back_hair")
bh_path = root / bh_layer["image"]["path"]
im = Image.open(bh_path).convert("RGBA")
arr = np.array(im)

left = int(bh_layer["rect"]["left"])
top = int(bh_layer["rect"]["top"])
h, w = arr.shape[:2]
yy, xx = np.ogrid[:h, :w]
cy = top + yy
cx = left + xx

# Keep only the nape/behind-ear hair region: below hat crown (cy >= 245) and above chin/collar (cy <= 575),
# and tucked within the hair/face width (cx in 135..605)
keep = (cy >= 245) & (cy <= 575) & (cx >= 135) & (cx <= 605)
arr[~keep, 3] = 0

Image.fromarray(arr, "RGBA").save(bh_path, optimize=True)
print("Trimmed back_hair.png cleanly")
