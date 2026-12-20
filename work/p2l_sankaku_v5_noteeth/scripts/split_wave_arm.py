"""Split the viewer-right arm out of body_clothes.png, using wave_arm_source.jpg (pixel-registered) for the raised arm.

Every pixel comes from one of the two drawings; nothing is painted here.
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent.parent
raw = root / "raw_rgba"
body = np.array(Image.open(raw / "body_clothes.png").convert("RGBA"))
wave = np.array(Image.open(root / "wave_arm_source.jpg").convert("RGB"))
H, W = body.shape[:2]
assert wave.shape[:2] == (H, W)

# Arm side of the cut: under the armlet's lower outline, then just right of the torso outline until the sleeve leaves it.
ARM_SIDE = [(1060, 754), (1029, 755), (1008, 760), (988, 769), (962, 786), (962, 812), (958, 832), (948, 860),
            (940, 900), (940, 1500), (W, 1500), (W, 400), (1060, 400)]
m = Image.new("L", (W, H), 0)
ImageDraw.Draw(m).polygon(ARM_SIDE, fill=255)
side = np.array(m) > 0
# The arm layers also keep the shared outline, so body and arm overlap instead of meeting edge to edge.
shared = cv2.dilate(side.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & (body[..., :3].max(2) < 110) & (body[..., 3] > 0)
shared[:745] = shared[815:] = False


def component(mask, seed):
    _, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=4)
    assert lab[seed[1], seed[0]], f"seed {seed} is not inside the mask"
    return lab == lab[seed[1], seed[0]]


def key_white(rgb):
    """RGBA of line art on white: background = near-white reachable from the border; its edge is unmixed."""
    near = (rgb.min(2) > 225).astype(np.uint8)
    _, lab = cv2.connectedComponents(near, connectivity=4)
    bg = lab == lab[5, W - 5]
    edge = cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool) & ~bg
    a = np.where(bg, 0.0, 1.0)
    line = np.array([30, 20, 45], float)
    mix = np.clip((255 - rgb.min(2).astype(float)) / (255 - 30), 0, 1)
    a[edge] = mix[edge]
    out = np.dstack([rgb, np.round(a * 255).astype(np.uint8)])
    soft = edge & (mix < 0.95)
    out[soft, :3] = line
    return out


wk = key_white(wave)
arm_wave = component((wk[..., 3] > 0) & side, (1220, 640))

flat = (body[..., :3] * (body[..., 3:] / 255.0) + 255 * (1 - body[..., 3:] / 255.0))
differs = np.abs(flat - wave).max(2) > 40
solid = body[..., 3] > 0
down = solid & side & (differs | arm_wave | (wk[..., 3] == 0))
down = cv2.morphologyEx(down.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool) & solid & side
down = component(down, (1200, 1200))
# v4 left an unkeyed white sliver between cuff and skirt; the skirt now exists behind it
sliver = np.zeros_like(down)
sliver[1110:1190, 1070:1130] = True
down &= ~(sliver & (body[..., :3].min(2) > 200))

base = body.copy()
hole = cv2.dilate(down.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & side
base[hole] = np.where((arm_wave[hole] | (wk[hole, 3] == 0))[:, None], 0, wk[hole])


def save(name, rgba, mask=None):
    out = rgba.copy()
    if mask is not None:
        out[~mask] = 0
    Image.fromarray(out, "RGBA").save(raw / name)
    return out


d = save("arm_l_down.png", body, down | shared)
w = save("arm_l_wave.png", wk, arm_wave | shared)
b = save("body_noarm.png", base)

rest = Image.alpha_composite(Image.fromarray(b), Image.fromarray(d))
premul = lambda a: a[..., :3] * (a[..., 3:] / 255.0)
err = np.abs(premul(np.array(rest)) - premul(body)).max(2)
err[1110:1190, 1070:1130] = 0  # the sliver above is meant to change
print("rest-pose pixels that changed by more than 40:", int((err > 40).sum()))
assert (err > 40).sum() < 400, "the split arm no longer reproduces the rest pose"
