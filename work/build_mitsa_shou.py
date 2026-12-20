"""Pack mitsa's pre-aligned 1024x1024 layer PNGs into a langcore-live2d-studio schema-2 pack.

Usage: python3 -I build_mitsa_shou.py <layers_dir> <parts_sheet.png> <out_dir>
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

src_dir, sheet_path, out_dir = sys.argv[1:4]
PACK = 'mitsa_shou'
N = 1024
X0, CW, CH = 128, 768, 1024           # 3:4 crop, no resampling
yy, xx = np.ogrid[:N, :N]

def load(name):
    im = Image.open(os.path.join(src_dir, name)).convert('RGBA')
    assert im.size == (N, N), f'{name} is {im.size}, expected {N}x{N}'
    return im

L = {k: load(f) for k, f in {
    'bangs': '01_前髮.png', 'hat': '02_帽子.png', 'brow_R': '03_眉毛_R.png', 'brow_L': '04_眉毛_L.png',
    'lash_R': '05_右眼_睫毛.png', 'iris_R': '06_右眼_瞳孔.png', 'sclera_R': '07_右眼_眼白.png',
    'lash_L': '08_左眼_睫毛.png', 'iris_L': '09_左眼_瞳孔.png', 'sclera_L': '10_左眼_眼白.png',
    'mouth': '11_嘴巴.png', 'hand': '12_右手.png', 'face': '13_臉部.png', 'ear': '14_耳朵.png',
    'tie': '15_領帶.png', 'shirt': '16_襯衫.png', 'jacket': '17_外套.png'}.items()}

def solidify(im, max_hole=3000, min_speck=40, fill=None):
    """Drop specks, fill enclosed holes (and `fill`) with colour inpainted from the layer itself."""
    lay = np.array(im)
    a = lay[..., 3] > 8
    n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=8)
    a = np.r_[False, st[1:, cv2.CC_STAT_AREA] >= min_speck][lab]
    lay[~a, 3] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((~a).astype(np.uint8), connectivity=4)
    border = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    ids = [i for i in range(1, n) if i not in border and st[i, cv2.CC_STAT_AREA] <= max_hole]
    holes = np.isin(lab, ids) & ~a
    if fill is not None:
        holes |= fill & ~a
    if holes.any():
        rgb = cv2.inpaint(np.ascontiguousarray(lay[..., :3]), holes.astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
        lay[holes, :3] = rgb[holes]
        lay[holes, 3] = 255
    return Image.fromarray(lay, 'RGBA')

def clean_hand(im):
    """Remove exterior cheek-skin polygon outside the hand's dark outline while keeping wrist/cuff."""
    hand = np.array(im)
    a = hand[..., 3] > 20
    lum = 0.299 * hand[..., 0] + 0.587 * hand[..., 1] + 0.114 * hand[..., 2]
    outline = (hand[..., 3] > 60) & (lum < 140)
    green = (hand[..., 3] > 60) & (hand[..., 1].astype(int) - hand[..., 0].astype(int) > 6) & (lum < 170)
    barrier = (outline | green).astype(np.uint8)
    ys_g, xs_g = np.where(green)
    p_cuff = (int(xs_g[np.argmax(ys_g)]), int(ys_g.max()))
    ys_w, xs_w = np.where(a & (xx > 420) & (xx < 475) & (yy > 620) & (yy < 670))
    p_wrist = (int(xs_w[np.argmax(ys_w)]), int(ys_w.max())) if len(ys_w) else (452, 642)
    cv2.line(barrier, p_cuff, p_wrist, 1, 3)
    cv2.line(barrier, (449, 619), p_wrist, 1, 3)
    barrier = cv2.morphologyEx(barrier, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    ff = np.zeros((N + 2, N + 2), np.uint8)
    mask_inv = (1 - barrier).astype(np.uint8)
    cv2.floodFill(mask_inv, ff, (0, 0), 2)
    keep = ((mask_inv != 2) | outline | green) & a
    n, lab, st, _ = cv2.connectedComponentsWithStats(keep.astype(np.uint8), connectivity=8)
    keep = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]))
    spur = (xx < 368) & (yy < 585) & (lum < 120)
    skin_hand = keep & (lum > 180)
    skin_dil = cv2.dilate(skin_hand.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    keep[spur & ~skin_dil] = False
    hand[~keep, 3] = 0
    return Image.fromarray(hand, 'RGBA')

def clean_face(im):
    """Fill interior face holes, extend forehead upward behind bangs, and inpaint dark bangs/lash artifacts."""
    face = np.array(im)
    fa = (face[..., 3] > 8).astype(np.uint8)
    closed = cv2.morphologyEx(fa, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))) > 0
    forehead_ext = (yy >= 315) & (yy <= 355) & (xx >= 325) & (xx <= 595)
    holes = (closed | forehead_ext) & (fa == 0)
    if holes.any():
        rgb = cv2.inpaint(np.ascontiguousarray(face[..., :3]), holes.astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
        face[holes, :3] = rgb[holes]
        face[holes, 3] = 255
    flum = 0.299 * face[..., 0] + 0.587 * face[..., 1] + 0.114 * face[..., 2]
    forehead = face[345:380, 350:550]
    skin_med = np.median(forehead[forehead[..., 3] > 200, :3], axis=0).astype(np.uint8)
    dark_upper = (face[..., 3] > 0) & (
        (yy < 475) |
        ((yy < 507) & (xx > 430) & (xx < 515))
    ) & (flum < 210)
    dark_upper = cv2.dilate(dark_upper.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    face[dark_upper, :3] = skin_med
    face[..., :3] = cv2.inpaint(np.ascontiguousarray(face[..., :3]), dark_upper.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
    return Image.fromarray(face, 'RGBA')

def clean_bangs(im):
    """Remove peach skin and white sclera cutouts from lower bangs while preserving upper highlights."""
    bangs = np.array(im)
    ba = bangs[..., 3] > 20
    blum = 0.299 * bangs[..., 0] + 0.587 * bangs[..., 1] + 0.114 * bangs[..., 2]
    is_skin_or_white = (bangs[..., 1] > 200) & (bangs[..., 2] > 175)
    bangs[ba & is_skin_or_white & (yy >= 365), 3] = 0
    warm_hair = (bangs[..., 0].astype(int) - bangs[..., 2].astype(int) > 14) & ~is_skin_or_white & (blum < 215)
    in_eyes = ((xx >= 325) & (xx <= 442) & (yy >= 390) & (yy <= 495)) | ((xx >= 515) & (xx <= 645) & (yy >= 385) & (yy <= 495))
    hair_dil = cv2.dilate(warm_hair.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    bangs[in_eyes & ba & ~warm_hair & ~hair_dil, 3] = 0
    ba2 = (bangs[..., 3] > 12).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ba2, connectivity=8)
    keep_b = np.r_[False, st[1:, cv2.CC_STAT_AREA] >= 35][lab]
    bangs[~keep_b, 3] = 0
    return Image.fromarray(bangs, 'RGBA')

def alpha(im):
    return np.array(im)[..., 3] > 8

def centre(im):
    x0, y0, x1, y1 = im.getbbox()
    return ((x0 + x1) // 2, (y0 + y1) // 2)

L['bangs'].alpha_composite(L.pop('brow_R'))
L['bangs'].alpha_composite(L.pop('brow_L'))

L['hand'] = clean_hand(L['hand'])
L['face'] = clean_face(L['face'])
L['bangs'] = clean_bangs(L['bangs'])
L['lash_L'] = solidify(L['lash_L'], max_hole=150)
L['lash_R'] = solidify(L['lash_R'], max_hole=150)
for k in ('hat', 'iris_R', 'iris_L', 'ear', 'tie', 'shirt', 'jacket'):
    L[k] = solidify(L[k])
L['mouth'] = solidify(L['mouth'], min_speck=8)

# back hair: hair-coloured silhouette behind hat/bangs/face/ear with a subtle dark outline
head = alpha(L['hat']) | alpha(L['bangs']) | alpha(L['face']) | alpha(L['ear'])
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
shell = cv2.morphologyEx(head.astype(np.uint8), cv2.MORPH_CLOSE, k, iterations=2) > 0
shell = cv2.erode(shell.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
inner = cv2.erode(shell.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
bh = np.zeros((N, N, 4), np.uint8)
bh[shell] = (48, 56, 64, 255)
bh[inner] = (176, 142, 106, 255)
back_hair = Image.fromarray(bh, 'RGBA')

def closed_eye(sclera):
    x0, y0, x1, y1 = sclera.getbbox()
    im = Image.new('RGBA', (N, N), 0)
    pad = (x1 - x0) * 0.08
    ImageDraw.Draw(im).arc((x0 + pad, y0 - (y1 - y0) * 0.4, x1 - pad, y1 + 2), 25, 155, fill=(40, 48, 56, 255), width=5)
    return im

mx0, my0, mx1, my1 = L['mouth'].getbbox()
mcx, mcy = (mx0 + mx1) // 2, (my0 + my1) // 2
sheet = Image.open(sheet_path).convert('RGBA')
mo = sheet.crop((890, 360, 1010, 450))
mo = mo.crop(mo.getbbox())
def mouth_shape(w, h_scale):
    m = mo.resize((w, round(mo.height * w / mo.width * h_scale)), Image.LANCZOS)
    im = Image.new('RGBA', (N, N), 0)
    im.alpha_composite(m, (mcx - w // 2, mcy - m.height // 3))
    return im
mw = max(30, mx1 - mx0)

chin = (470, 605)
META = [  # id, image, group, pivot, mesh — bottom to top
    ('back_hair', back_hair, 'hair', (470, 300), (16, 14)),
    ('body_inner', L['jacket'], 'body', (480, 640), (16, 36)),
    ('body_shirt', L['shirt'], 'body', (480, 640), (14, 12)),
    ('body_tie', L['tie'], 'body', (476, 640), (4, 10)),
    ('ear_L', L['ear'], 'head', centre(L['ear']), (4, 4)),
    ('face_base', L['face'], 'head', chin, (14, 14)),
    ('mouth_cavity', mouth_shape(mw, 1.0), 'face', (mcx, mcy), (6, 6)),
    ('mouth_pout', mouth_shape(round(mw * 0.62), 1.05), 'face', (mcx, mcy), (6, 6)),
    ('mouth_closed', L['mouth'], 'face', (mcx, mcy), (6, 2)),
    ('hand_R', L['hand'], 'body', (430, 690), (10, 14)),
    ('eye_R_sclera', L['sclera_R'], 'face', centre(L['sclera_R']), (8, 4)),
    ('eye_L_sclera', L['sclera_L'], 'face', centre(L['sclera_L']), (8, 4)),
    ('eye_R_iris', L['iris_R'], 'face', centre(L['iris_R']), (6, 6)),
    ('eye_L_iris', L['iris_L'], 'face', centre(L['iris_L']), (6, 6)),
    ('eye_R_lashes_upper', L['lash_R'], 'face', centre(L['sclera_R']), (8, 4)),
    ('eye_L_lashes_upper', L['lash_L'], 'face', centre(L['sclera_L']), (8, 4)),
    ('eye_R_closed', closed_eye(L['sclera_R']), 'face', centre(L['sclera_R']), (8, 4)),
    ('eye_L_closed', closed_eye(L['sclera_L']), 'face', centre(L['sclera_L']), (8, 4)),
    ('hat', L['hat'], 'head', (470, 200), (12, 10)),
    ('hair_bangs', L['bangs'], 'hair', (470, 240), (14, 12)),
]
NAMES_ZH = {
    'back_hair': '后发（补色）', 'body_inner': '外套', 'body_shirt': '衬衫', 'body_tie': '领带', 'ear_L': '耳朵',
    'face_base': '脸部', 'hand_R': '右手', 'mouth_closed': '嘴巴', 'mouth_cavity': '张嘴', 'mouth_pout': 'O 口型',
    'hat': '帽子', 'hair_bangs': '前发',
    'eye_R_lashes_upper': '右眼睫毛', 'eye_L_lashes_upper': '左眼睫毛'
}
ALT_STATES = {'mouth_cavity', 'mouth_pout', 'eye_R_closed', 'eye_L_closed'}

def T(p):
    return [p[0] - X0, p[1]]

os.makedirs(os.path.join(out_dir, 'parts'), exist_ok=True)
parts = []
for z, (pid, im, group, piv, (mc, mr)) in enumerate(META):
    full = im.crop((X0, 0, X0 + CW, CH))
    bb = full.getbbox()
    assert bb, f'{pid} is empty inside the crop'
    assert im.getbbox() == (bb[0] + X0, bb[1], bb[2] + X0, bb[3]), f'{pid} is clipped by the crop'
    x0, y0 = max(0, bb[0] - 2), max(0, bb[1] - 2)
    x1, y1 = min(CW, bb[2] + 2), min(CH, bb[3] + 2)
    full.crop((x0, y0, x1, y1)).save(os.path.join(out_dir, 'parts', f'{pid}.png'), optimize=True)
    parts.append(dict(id=pid, name=pid.replace('_', ' ').title(), nameZh=NAMES_ZH.get(pid, pid), group=group,
                      zIndex=z, pivot=T(piv), meshCols=mc, meshRows=mr,
                      src=f'./characters/{PACK}/parts/{pid}.png', bounds=dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0),
                      visible=True, opacity=0 if pid in ALT_STATES else 1))

rig = dict(schema=2, modelName='Mitsa (hand pose) · artist-layered 20-part rig', version='1.2.1',
           headPivot=T(chin), neckPivot=T((480, 625)), eyeLCenter=T(centre(L['iris_L'])),
           eyeRCenter=T(centre(L['iris_R'])), mouthCenter=T((mcx, mcy)), bust=False,
           canvasWidth=CW, canvasHeight=CH, parts=parts)
json.dump(rig, open(os.path.join(out_dir, 'rig.json'), 'w'), ensure_ascii=False, indent=2)

comp = Image.new('RGBA', (N, N), 0)
for pid, im, *_ in META:
    if pid not in ALT_STATES:
        comp.alpha_composite(im)
comp.crop((260, 120, 760, 620)).resize((256, 256), Image.LANCZOS).save(os.path.join(out_dir, 'avatar.png'), optimize=True)
print('ok', len(parts), 'parts')
