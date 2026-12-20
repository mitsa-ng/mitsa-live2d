"""Convert white-background PNGs in raw/ to clean transparent RGBA PNGs in raw_rgba/ and fix layer alignment."""
import shutil
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
raw_dir = root / "raw"
out_dir = root / "raw_rgba"
out_dir.mkdir(parents=True, exist_ok=True)

# Copy skill scripts if not already present
scripts_dir = root / "scripts"
v1_scripts = root.parent / "p2l_mitsa" / "scripts"
for f in ("live2d_pipeline.py", "nb3_parts.py", "rig_tools.py", "studio.py", "tracking.mjs", "verify_web.mjs"):
    if not (scripts_dir / f).exists() and (v1_scripts / f).exists():
        shutil.copy2(v1_scripts / f, scripts_dir / f)
if not (scripts_dir / "viewer").exists() and (v1_scripts / "viewer").exists():
    shutil.copytree(v1_scripts / "viewer", scripts_dir / "viewer")

def remove_white_bg(path: Path, dst: Path, is_eye_lash: bool = False):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    h, w = arr.shape[:2]
    # If already transparent at corners, keep alpha; otherwise flood-fill near-white from borders
    if arr[0, 0, 3] > 200 and arr[0, w - 1, 3] > 200:
        near_white = (arr[..., 0] > 240) & (arr[..., 1] > 240) & (arr[..., 2] > 240)
        ff = np.zeros((h + 2, w + 2), np.uint8)
        mask = near_white.astype(np.uint8)
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
            if mask[seed[1], seed[0]] == 1:
                cv2.floodFill(mask, ff, seed, 2)
        bg = mask == 2
        bg_erode = cv2.erode(bg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        arr[bg_erode, 3] = 0
        edge = bg & ~bg_erode
        arr[edge, 3] = 80
    if is_eye_lash:
        cut_y = int(h * 0.325)
        arr[:cut_y, :, 3] = 0
    Image.fromarray(arr, "RGBA").save(dst, optimize=True)

for png in sorted(raw_dir.glob("*.png")):
    remove_white_bg(png, out_dir / png.name, is_eye_lash=(png.name == "eye_lash.png"))
    print("Prepared:", png.name)


def remove_extra_ears_from_hair_back():
    hb_path = out_dir / "hair_back.png"
    if not hb_path.exists():
        return
    im = Image.open(hb_path).convert("RGBA")
    arr = np.array(im)
    h, w = arr.shape[:2]
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]

    # Detect pale skin pixels in the ear regions on left/right sides (excluding neck below 0.44*h)
    skin = (a > 20) & (r > 205) & (g > 170) & (b > 145) & ((r.astype(int) - b.astype(int)) > 15)
    roi = np.zeros((h, w), dtype=bool)
    roi[int(h * 0.33):int(h * 0.44), :int(w * 0.40)] = True
    roi[int(h * 0.33):int(h * 0.44), int(w * 0.60):] = True
    ear_skin = skin & roi

    if ear_skin.any():
        # Dilate slightly to catch the dark ear outline, without eating lighter brown hair
        near_ear = cv2.dilate(ear_skin.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        dark_outline = (r < 140) & (g < 110) & (b < 100)
        erase = ear_skin | (near_ear & dark_outline)

        # Fill interior holes left in hair_back after erasing the extra ears
        remaining = ((a > 20) & (~erase)).astype(np.uint8)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (65, 65))
        closed = cv2.morphologyEx(remaining, cv2.MORPH_CLOSE, kernel) > 0
        hole_to_fill = erase & closed

        arr[erase, 3] = 0
        if hole_to_fill.any():
            inpaint_mask = ((cv2.dilate(erase.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) | (~remaining.astype(bool))) & closed
            inpainted_rgb = cv2.inpaint(arr[..., :3], inpaint_mask.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
            arr[hole_to_fill, :3] = inpainted_rgb[hole_to_fill]
            arr[hole_to_fill, 3] = 255

        Image.fromarray(arr, "RGBA").save(hb_path, optimize=True)
        print("Removed extra ears and filled hair holes in: hair_back.png")


def lower_hat():
    hat_path = out_dir / "hat.png"
    if not hat_path.exists():
        return
    im = Image.open(hat_path).convert("RGBA")
    w, h = im.size
    dy = int(round(h * 0.030))
    shifted = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shifted.alpha_composite(im, (0, dy))
    shifted.save(hat_path, optimize=True)
    print(f"Lowered hat.png by {dy}px")


def align_irises_to_sclera():
    iris_path = out_dir / "eye_iris.png"
    white_path = out_dir / "eye_white.png"
    if not iris_path.exists() or not white_path.exists():
        return
    iris_im = Image.open(iris_path).convert("RGBA")
    white_im = Image.open(white_path).convert("RGBA")
    iris_arr = np.array(iris_im)
    white_arr = np.array(white_im)
    h, w = iris_arr.shape[:2]
    mid_x = w // 2
    new_iris = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    for side_slice in (slice(0, mid_x), slice(mid_x, w)):
        w_alpha = white_arr[:, side_slice, 3] > 20
        i_alpha = iris_arr[:, side_slice, 3] > 20
        wy, wx = np.where(w_alpha)
        iy, ix = np.where(i_alpha)
        if len(wy) == 0 or len(iy) == 0:
            continue
        x_off = side_slice.start
        wx0, wx1 = int(wx.min()) + x_off, int(wx.max()) + x_off + 1
        wy0, wy1 = int(wy.min()), int(wy.max()) + 1
        ix0, ix1 = int(ix.min()) + x_off, int(ix.max()) + x_off + 1
        iy0, iy1 = int(iy.min()), int(iy.max()) + 1

        sw, sh = wx1 - wx0, wy1 - wy0
        iw, ih = ix1 - ix0, iy1 - iy0
        scale = min((sw * 0.72) / iw, (sh * 0.98) / ih)
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        crop = iris_im.crop((ix0, iy0, ix1, iy1)).resize((nw, nh), Image.LANCZOS)

        cx = (wx0 + wx1) // 2
        cy = (wy0 + wy1) // 2 + int(round(sh * 0.03))
        new_iris.alpha_composite(crop, (cx - nw // 2, cy - nh // 2))

    new_iris.save(iris_path, optimize=True)
    print("Aligned: eye_iris.png -> eye_white.png")


remove_extra_ears_from_hair_back()
lower_hat()
align_irises_to_sclera()

# If source.png was not provided in raw/, composite it from the visible layers
source_out = out_dir / "source.png"
if not (raw_dir / "source.png").exists():
    order = [
        "hair_back.png",
        "body_clothes.png",
        "face_base.png",
        "eye_white.png",
        "eye_iris.png",
        "eye_lash.png",
        "brows.png",
        "hair_front.png",
        "hat.png",
    ]
    base = None
    for name in order:
        p = out_dir / name
        if not p.exists():
            continue
        im = Image.open(p).convert("RGBA")
        if base is None:
            base = Image.new("RGBA", im.size, (0, 0, 0, 0))
        elif im.size != base.size:
            im = im.resize(base.size, Image.LANCZOS)
        base.alpha_composite(im)
    if base is not None:
        base.save(source_out, optimize=True)
        print("Synthesized: source.png")
