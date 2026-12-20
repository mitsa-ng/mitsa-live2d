"""Build PSD2Live v1 layout.json and cropped parts/ PNGs directly from calibrated raw_rgba/ PNGs."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
src_dir = root / "raw_rgba"
out_dir = root / "layout_out"
parts_dir = out_dir / "parts"
parts_dir.mkdir(parents=True, exist_ok=True)


def split_lr(im: Image.Image):
    w, _ = im.size
    mid = w // 2
    arr = np.array(im)
    r_arr = arr.copy(); r_arr[:, mid:, :] = 0  # viewer's left = character's right
    l_arr = arr.copy(); l_arr[:, :mid, :] = 0  # viewer's right = character's left
    return Image.fromarray(r_arr, "RGBA"), Image.fromarray(l_arr, "RGBA")


src_im = Image.open(src_dir / "source.png").convert("RGBA")
W, H = src_im.size

groups = [
    {"path": "body/hair", "visible": True, "opacity": 1.0},
    {"path": "body", "visible": True, "opacity": 1.0},
    {"path": "head/face", "visible": True, "opacity": 1.0},
    {"path": "head/eyes", "visible": True, "opacity": 1.0},
    {"path": "head/hair", "visible": True, "opacity": 1.0},
    {"path": "head/hat", "visible": True, "opacity": 1.0},
]

specs = [
    ("hair_rim", "hair_rim.png", "head/hair", ["hair", "front"], False),
    ("hair_back", "hair_back.png", "body/hair", ["hair", "back"], False),
    ("body_clothes", "body_noarm.png", "body", ["clothes"], False),
    ("arm_l_wave", "arm_l_wave.png", "body", ["clothes"], False),
    ("arm_l_down", "arm_l_down.png", "body", ["clothes"], False),
    ("face_base", "face_base.png", "head/face", ["face"], False),
    ("mouth_closed", "mouth_closed.png", "head/face", ["mouth", "closed"], False),
    ("mouth_open", "mouth_open.png", "head/face", ["mouth", "open"], False),
    ("eye_white", "eye_white.png", "head/eyes", ["eye", "white"], True),
    ("eye_iris", "eye_iris.png", "head/eyes", ["eye", "iris"], True),
    ("eye_lash", "eye_lash.png", "head/eyes", ["eye", "lash", "upper"], True),
    ("eye_close", "eye_close.png", "head/eyes", ["eye", "close"], True),
    ("brow", "brows.png", "head/eyes", ["brow"], True),
    ("hair_temple", "hair_temple.png", "head/hair", ["hair", "front"], False),
    ("hair_gather", "hair_gather.png", "head/hair", ["hair", "back"], False),
    ("ear", "ear.png", "head/face", ["face"], False),
    ("hair_front", "hair_front.png", "head/hair", ["hair", "front"], False),
    ("ribbon_hair", "ribbon_hair.png", "head/hair", ["hair", "back"], False),
]

layers_json = []
idx = 0

def add_layer(lid: str, im: Image.Image, group: str, tags: list):
    global idx
    bb = im.getbbox()
    if bb is None:
        return
    left, top, right, bottom = bb
    crop = im.crop(bb)
    cw, ch = crop.size
    rel_path = f"parts/{idx:02d}_{lid}.png"
    crop.save(out_dir / rel_path, optimize=True)
    layers_json.append({
        "id": lid,
        "name": lid,
        "image": {"path": rel_path, "width": cw, "height": ch},
        "rect": {"left": float(left), "top": float(top), "width": float(cw), "height": float(ch)},
        "group": group,
        "tags": tags,
        "visible": True,
        "opacity": 1.0,
    })
    idx += 1

for lid, fname, group, tags, do_split in specs:
    im = Image.open(src_dir / fname).convert("RGBA")
    if do_split:
        im_r, im_l = split_lr(im)
        add_layer(f"{lid}_r", im_r, group, tags + ["right"])
        add_layer(f"{lid}_l", im_l, group, tags + ["left"])
    else:
        add_layer(lid, im, group, tags)

layout = {
    "format": "psd2live-layout",
    "version": 1,
    "name": "sankaku_meridian",
    "canvas": {"width": W, "height": H},
    "groups": groups,
    "layers": layers_json,
}
(out_dir / "layout.json").write_text(json.dumps(layout, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {out_dir / 'layout.json'} with {len(layers_json)} layers.")
