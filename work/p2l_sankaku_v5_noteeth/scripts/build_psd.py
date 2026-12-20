"""Build standards-compliant multi-layer PSD (8-bit RGBA, PackBits RLE, Layer Groups) from raw_rgba/ PNGs."""
import struct
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
src_dir = root / "raw_rgba"
psd_dir = root / "psd"
psd_dir.mkdir(parents=True, exist_ok=True)


def packbits_encode(data: bytes) -> bytes:
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        run_len = 1
        while i + run_len < n and run_len < 128 and data[i + run_len] == data[i]:
            run_len += 1
        if run_len >= 3:
            out.append((257 - run_len) & 0xFF)
            out.append(data[i])
            i += run_len
        else:
            lit_start = i
            lit_len = 0
            while i < n and lit_len < 128:
                if i + 2 < n and data[i] == data[i + 1] == data[i + 2]:
                    break
                i += 1
                lit_len += 1
            out.append(lit_len - 1)
            out.extend(data[lit_start:lit_start + lit_len])
    return bytes(out)


def encode_channel_rle(arr_2d: np.ndarray) -> bytes:
    h, _ = arr_2d.shape
    rows = [packbits_encode(arr_2d[y].tobytes()) for y in range(h)]
    counts = b"".join(struct.pack(">H", len(r)) for r in rows)
    return struct.pack(">H", 1) + counts + b"".join(rows)


def make_pascal_string(name: str, pad: int = 4) -> bytes:
    b = name.encode("ascii", errors="replace")[:255]
    raw = bytes([len(b)]) + b
    rem = len(raw) % pad
    if rem:
        raw += b"\x00" * (pad - rem)
    return raw


def make_luni_block(name: str) -> bytes:
    utf16 = name.encode("utf-16-be")
    data = struct.pack(">I", len(name)) + utf16
    if len(data) % 2:
        data += b"\x00"
    return b"8BIMluni" + struct.pack(">I", len(data)) + data


def write_psd(out_path: Path, width: int, height: int, layer_specs: list, merged_rgba: Image.Image):
    records = []
    channel_blobs = []
    for spec in layer_specs:
        t = spec["type"]
        if t in ("group_end", "group_start"):
            name = "</Layer group>" if t == "group_end" else spec["name"]
            lsct_val = 3 if t == "group_end" else 1
            ch_ids = [-1, 0, 1, 2]
            ch_info = b"".join(struct.pack(">hI", cid, 2) for cid in ch_ids)
            ch_data = b"".join(struct.pack(">H", 0) for _ in ch_ids)
            extra = bytearray()
            extra += struct.pack(">I", 0) + struct.pack(">I", 0)
            extra += make_pascal_string(name, 4) + make_luni_block(name)
            extra += b"8BIMlsct" + struct.pack(">II", 4, lsct_val)
            rec = struct.pack(">iiiiH", 0, 0, 0, 0, len(ch_ids)) + ch_info + b"8BIMnorm"
            rec += struct.pack(">BBBB", 255, 0, 0, 0) + struct.pack(">I", len(extra)) + extra
            records.append(rec)
            channel_blobs.append(ch_data)
        else:
            name = spec["name"]
            im = spec["image"]
            visible = spec.get("visible", True)
            bb = im.getbbox()
            if bb is None:
                top, left, bottom, right = 0, 0, 0, 0
                ch_ids = [-1, 0, 1, 2]
                ch_bytes = [struct.pack(">H", 0) for _ in ch_ids]
            else:
                left, top, right, bottom = bb
                crop = np.array(im.crop((left, top, right, bottom)))
                ch_ids = [-1, 0, 1, 2]
                ch_arrays = [crop[..., 3], crop[..., 0], crop[..., 1], crop[..., 2]]
                ch_bytes = [encode_channel_rle(c) for c in ch_arrays]
            ch_info = b"".join(struct.pack(">hI", cid, len(cb)) for cid, cb in zip(ch_ids, ch_bytes))
            extra = bytearray()
            extra += struct.pack(">I", 0) + struct.pack(">I", 0)
            extra += make_pascal_string(name, 4) + make_luni_block(name)
            flags = 0 if visible else 2
            rec = struct.pack(">iiiiH", top, left, bottom, right, len(ch_ids)) + ch_info + b"8BIMnorm"
            rec += struct.pack(">BBBB", 255, 0, flags, 0) + struct.pack(">I", len(extra)) + extra
            records.append(rec)
            channel_blobs.append(b"".join(ch_bytes))

    layer_info = struct.pack(">h", len(records)) + b"".join(records) + b"".join(channel_blobs)
    if len(layer_info) % 2:
        layer_info += b"\x00"
    layer_and_mask = struct.pack(">I", len(layer_info)) + layer_info + struct.pack(">I", 0)
    if len(layer_and_mask) % 2:
        layer_and_mask += b"\x00"

    m_arr = np.array(merged_rgba)
    rows_all, counts_all = [], []
    for ch in (0, 1, 2, 3):
        c_arr = m_arr[..., ch]
        for y in range(height):
            r = packbits_encode(c_arr[y].tobytes())
            counts_all.append(struct.pack(">H", len(r)))
            rows_all.append(r)
    image_data = struct.pack(">H", 1) + b"".join(counts_all) + b"".join(rows_all)

    with open(out_path, "wb") as f:
        f.write(struct.pack(">4sH6sHIIHH", b"8BPS", 1, b"\x00" * 6, 4, height, width, 8, 3))
        f.write(struct.pack(">I", 0))
        f.write(struct.pack(">I", 0))
        f.write(struct.pack(">I", len(layer_and_mask)))
        f.write(layer_and_mask)
        f.write(image_data)


def split_lr(im: Image.Image):
    w, _ = im.size
    mid = w // 2
    arr = np.array(im)
    r_arr = arr.copy(); r_arr[:, mid:, :] = 0
    l_arr = arr.copy(); l_arr[:, :mid, :] = 0
    return Image.fromarray(l_arr, "RGBA"), Image.fromarray(r_arr, "RGBA")


names = [
    "source", "hair_rim", "hair_back", "body_noarm", "arm_l_wave", "arm_l_down", "face_base", "hair_temple", "hair_gather", "ear", "hair_front",
    "eye_white", "eye_iris", "eye_lash", "eye_close", "brows", "mouth_closed", "mouth_open", "ribbon_hair"
]
layers = {k: Image.open(src_dir / f"{k}.png").convert("RGBA") for k in names}
W, H = layers["source"].size

eye_white_L, eye_white_R = split_lr(layers["eye_white"])
eye_iris_L, eye_iris_R = split_lr(layers["eye_iris"])
eye_lash_L, eye_lash_R = split_lr(layers["eye_lash"])
eye_close_L, eye_close_R = split_lr(layers["eye_close"])
brow_L, brow_R = split_lr(layers["brows"])

psd_layers = [
    {"type": "group_end"},
    {"type": "layer", "name": "hair_rim", "image": layers["hair_rim"], "visible": True},
    {"type": "layer", "name": "hair_back", "image": layers["hair_back"], "visible": True},
    {"type": "group_start", "name": "hair_back_group"},

    {"type": "group_end"},
    {"type": "layer", "name": "body_clothes", "image": layers["body_noarm"], "visible": True},
    {"type": "layer", "name": "arm_l_wave", "image": layers["arm_l_wave"], "visible": False},
    {"type": "layer", "name": "arm_l_down", "image": layers["arm_l_down"], "visible": True},
    {"type": "group_start", "name": "body"},

    {"type": "group_end"},
    {"type": "layer", "name": "face_base", "image": layers["face_base"], "visible": True},
    {"type": "layer", "name": "mouth_closed", "image": layers["mouth_closed"], "visible": True},
    {"type": "layer", "name": "mouth_open", "image": layers["mouth_open"], "visible": False},

    {"type": "group_end"},
    {"type": "layer", "name": "eye_white_L", "image": eye_white_L, "visible": True},
    {"type": "layer", "name": "eye_iris_L", "image": eye_iris_L, "visible": True},
    {"type": "layer", "name": "eye_lash_L", "image": eye_lash_L, "visible": True},
    {"type": "layer", "name": "eye_close_L", "image": eye_close_L, "visible": False},
    {"type": "layer", "name": "brow_L", "image": brow_L, "visible": True},
    {"type": "group_start", "name": "eye_L"},

    {"type": "group_end"},
    {"type": "layer", "name": "eye_white_R", "image": eye_white_R, "visible": True},
    {"type": "layer", "name": "eye_iris_R", "image": eye_iris_R, "visible": True},
    {"type": "layer", "name": "eye_lash_R", "image": eye_lash_R, "visible": True},
    {"type": "layer", "name": "eye_close_R", "image": eye_close_R, "visible": False},
    {"type": "layer", "name": "brow_R", "image": brow_R, "visible": True},
    {"type": "group_start", "name": "eye_R"},

    {"type": "layer", "name": "hair_temple", "image": layers["hair_temple"], "visible": True},
    {"type": "layer", "name": "hair_gather", "image": layers["hair_gather"], "visible": True},
    {"type": "layer", "name": "ear", "image": layers["ear"], "visible": True},
    {"type": "layer", "name": "hair_front", "image": layers["hair_front"], "visible": True},
    {"type": "layer", "name": "ribbon_hair", "image": layers["ribbon_hair"], "visible": True},
    {"type": "group_start", "name": "head"},
]

merged = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for k in ("hair_rim", "hair_back", "body_noarm", "arm_l_down", "face_base", "mouth_closed", "eye_white", "eye_iris", "eye_lash", "brows", "hair_temple", "hair_gather", "ear", "hair_front", "ribbon_hair"):
    merged.alpha_composite(layers[k])

out_psd = psd_dir / "sankaku_flat_v5_noteeth.psd"
write_psd(out_psd, W, H, psd_layers, merged)
print(f"Built local PSD: {out_psd} ({out_psd.stat().st_size / 1024 / 1024:.2f} MB)")
