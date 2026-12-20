"""Slice mitsa's flat front art into a langcore-live2d-studio schema-2 pack.

Usage: python3 -I slice_mitsa.py <base.png> <parts_sheet.png> <out_dir> [debug_dir]
Coordinates below are in the 1600x1600 source; output canvas is crop x200..1400 scaled to 864x1152.
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

base_path, sheet_path, out_dir = sys.argv[1:4]
dbg = sys.argv[4] if len(sys.argv) > 4 else None

src = np.array(Image.open(base_path).convert('RGBA'))
H, W = src.shape[:2]
rgb, A = src[..., :3].astype(np.int32), src[..., 3]
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
yy, xx = np.mgrid[0:H, 0:W]

def poly(pts):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.array(m) > 0

def ellipse(cx, cy, rx, ry):
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1

def dilate(m, r):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(m.astype(np.uint8), k) > 0

solid = A > 8
dark = (np.maximum(np.maximum(R, G), B) < 110) & solid
skin = (R > 232) & (G > 175) & (B > 165) & solid          # skin + blush + white-ish
hairc = solid & ~dark & ~skin                               # tan / brown / green / red

CHIN_Y = 950
head = solid & (yy < CHIN_Y)
body = solid & (yy >= CHIN_Y)

HAT = [(380, 330), (400, 285), (470, 245), (560, 190), (680, 152), (820, 145), (960, 170), (1080, 215),
       (1180, 285), (1262, 375), (1312, 465), (1345, 560), (1350, 640), (1325, 695), (1240, 700), (1160, 675),
       (1120, 625), (1100, 565), (1062, 512), (1000, 468), (900, 425), (800, 390), (700, 365), (600, 352),
       (500, 356), (420, 365)]
FACE = [(560, 520), (1000, 520), (1040, 600), (1062, 690), (1052, 760), (1012, 805), (962, 852), (900, 900),
        (830, 937), (770, 950), (700, 937), (640, 902), (590, 852), (552, 800), (536, 720), (542, 620)]
hat = poly(HAT) & head
hat |= head & (xx > 1120) & (yy < 800) & ~poly(FACE)   # the whole back flap is hat; split across layers it cracks open
face = poly(FACE) & head

EYE = {'R': dict(c=(626, 706), r=(88, 64), iris=(632, 711, 44, 49)),
       'L': dict(c=(918, 698), r=(108, 62), iris=(898, 702, 46, 43))}   # iris ellipses (cx, cy, rx, ry) measured on the art
eye_m = {k: ellipse(*v['c'], *v['r']) & head for k, v in EYE.items()}
eyes_any = eye_m['R'] | eye_m['L']
MOUTH_BOX = (720, 828, 826, 866)
mouth_m = (xx >= MOUTH_BOX[0]) & (xx < MOUTH_BOX[2]) & (yy >= MOUTH_BOX[1]) & (yy < MOUTH_BOX[3])

# hair: coloured pixels in the head outside the hat, plus outlines touching them (eyes keep their own lines)
hair = head & ~hat & hairc
hair_lines = head & ~hat & dark & dilate(hair, 5) & ~eyes_any & ~(face & (yy > 800))
hair = dilate(hair | hair_lines, 1) & head & ~hat
tan = hairc & (R - G > 12) & (G - B > 8)
hair &= ~(eyes_any & ~tan)                                  # inside eyes only tan strand fill is hair

side_R = hair & (xx < 548) & (yy > 350) & ~face
side_L = hair & (xx > 1022) & (xx < 1115) & (yy > 545) & (yy < 770) & ~face
bangs = hair & (xx >= 470) & (xx <= 1075) & (yy >= 330) & (yy < 820) & ~side_R & ~side_L
bangs &= ~(~face & (yy > 620) & (xx > 980))                 # right cheek/hat contour stays on the back layer
# white hair highlights read as "skin"; above the forehead they belong to the bangs
bangs |= head & ~hat & skin & ~face & (xx >= 470) & (xx <= 1075) & (yy >= 330) & dilate(bangs, 6)
# cheek/chin outline belongs to the face, else back-hair physics swings it across the cheek
face_line = dilate(face, 16) & ~face & head & ~hat & ~hairc & dilate(dark, 2) & (yy > 700) & ~side_R & ~side_L
back = head & ~hat & ~face & ~bangs & ~side_R & ~side_L & ~face_line
# hat outline/rim pixels just outside the HAT polygon would ride the back-hair physics and peek out
hat_rim = back & dilate(hat, 24) & ((yy < 520) | (xx > 1090))
hat |= hat_rim
back &= ~hat_rim

HAIR_FILL = np.array([186, 152, 116])
SKIN_FILL = np.array([252, 236, 226])
NECK_FILL = rgb[968, 770].astype(np.uint8)

layers = {}

def layer(mask, img=None):
    out = np.zeros((H, W, 4), np.uint8)
    img = src[..., :3] if img is None else img
    out[..., :3] = img
    out[..., 3] = np.where(mask, A, 0)
    return out

def solidify(lay, max_hole=3000, min_speck=60, fill=None):
    """Drop tiny specks and fill enclosed holes with colour pulled from the layer itself."""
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
    return lay

# back hair: shell + hair-coloured fill behind face/hat so turns never show a hole
bh = layer(back)
fillm = face & ~back  # fill only behind the face; anything under the hat gets swung past its outline
bh[fillm, :3] = HAIR_FILL
bh[fillm, 3] = 255
bh[fillm & dilate(face, 16), :3] = SKIN_FILL  # face shrinks when turning; what it exposes must read as skin
gap = head & (bh[..., 3] <= 8) & ~hat   # nothing under the hat: back-hair physics would push it past the hat outline                    # bottom layer: cover the whole head silhouette, no see-through gaps
bh[gap, :3] = HAIR_FILL
bh[gap & dilate(face, 16), :3] = SKIN_FILL
bh[gap, 3] = A[gap]
layers['back_hair'] = solidify(bh, max_hole=20000)

# body + neck extended up under the chin
bd = layer(body)
neck = (xx >= 740) & (xx <= 800) & (yy >= 880) & (yy < CHIN_Y + 6)
bd[neck & ~body, :3] = NECK_FILL
bd[neck & ~body, 3] = 255
layers['body_inner'] = bd

# face base: features and hair inpainted with skin
fimg = src[..., :3].copy()
hole = face & (bangs | dilate(eyes_any, 6) | dilate(mouth_m, 3) | (hairc & (yy < 800)) | (dark & (yy < 790)) | (yy < 640))  # forehead is always under bangs
fimg[hole | ~dilate(face, 2)] = SKIN_FILL  # inpaint must pull skin, not the hair around the face
fimg = cv2.inpaint(np.ascontiguousarray(fimg[..., ::-1]), hole.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)[..., ::-1]
# forehead is always under the bangs: flat skin instead of an inpaint smear, ramped into the cheeks
ramp = np.clip((680 - yy) / 60, 0, 1)[..., None] * face[..., None]
fimg = (fimg * (1 - ramp) + SKIN_FILL * ramp).astype(np.uint8)
fb = layer(dilate(face, 2) & head, fimg)
fb[..., 3] = np.where(dilate(face, 2) & head, 255, 0)
fb[face & ~solid, 3] = 0
fb[face_line] = src[face_line]
layers['face_base'] = fb

for s, e in EYE.items():
    cx, cy, rx, ry = e['iris']
    em = eye_m[s] & ~(hairc & ~((G > R) & (G > 120)))       # drop tan strands, keep green iris
    iris_e = ellipse(cx, cy, rx, ry) & eye_m[s]
    lid = dark & (yy < cy - ry * 0.85)                       # upper lid line stays on the eye-white layer
    sc = layer(em)
    sc[iris_e & ~lid, :3] = (246, 246, 248)                  # under the iris is plain eye white, so gaze shifts show white
    layers[f'eye_{s}_sclera'] = solidify(sc, fill=eye_m[s])
    layers[f'eye_{s}_iris'] = solidify(layer(iris_e & em & ~lid), fill=iris_e & ~lid)
    # closed eye: soft arc on the lower lid line, in the line colour
    cl = Image.new('RGBA', (W, H), 0)
    ex, ey = e['c']
    rx = e['r'][0] * 0.78
    ImageDraw.Draw(cl).arc((ex - rx, ey - 40, ex + rx, ey + 50), 20, 160, fill=(40, 48, 56, 255), width=9)
    layers[f'eye_{s}_closed'] = np.array(cl)

layers['mouth_closed'] = layer(mouth_m & (dark | (A > 8) & (R < 200)))

# open mouth from the parts sheet (middle pink one), fitted onto the mouth position
sheet = Image.open(sheet_path).convert('RGBA')
mo = sheet.crop((890, 360, 1010, 450))
bb = mo.getbbox()
mo = mo.crop(bb)
tw = 66
mo = mo.resize((tw, round(mo.height * tw / mo.width)), Image.LANCZOS)
cav = Image.new('RGBA', (W, H), 0)
cav.alpha_composite(mo, (772 - tw // 2, 846 - mo.height // 3))
layers['mouth_cavity'] = np.array(cav)
po = mo.resize((40, round(mo.height * 1.05)), Image.LANCZOS)  # narrow round O/U shape
pout = Image.new('RGBA', (W, H), 0)
pout.alpha_composite(po, (772 - 20, 846 - po.height // 3))
layers['mouth_pout'] = np.array(pout)

layers['hair_side_R'] = solidify(layer(side_R))
layers['hair_side_L'] = solidify(layer(side_L))
layers['hair_bangs'] = solidify(layer(bangs), max_hole=150, min_speck=400)  # gaps between strands are real; only close pinholes  # lash/eye debris breaks into small islands
layers['hat'] = solidify(layer(hat | (dilate(hat, 6) & head & ~face & ~bangs)))  # overlap the layer below so no crack opens when they move apart

# ---- export: crop x200..1400, scale 0.72 -> 864x1152 ----
X0, S, CW, CH = 200, 0.72, 864, 1152
def T(x, y):
    return [round((x - X0) * S), round(y * S)]

META = [  # id, group, pivot(src), mesh
    ('back_hair', 'hair', (770, 520), (16, 14)),
    ('body_inner', 'body', (770, 990), (16, 36)),
    ('face_base', 'head', (770, 945), (14, 14)),
    ('eye_R_sclera', 'face', EYE['R']['c'], (8, 4)),
    ('eye_L_sclera', 'face', EYE['L']['c'], (8, 4)),
    ('eye_R_iris', 'face', EYE['R']['iris'][:2], (6, 6)),
    ('eye_L_iris', 'face', EYE['L']['iris'][:2], (6, 6)),
    ('eye_R_closed', 'face', EYE['R']['c'], (8, 4)),
    ('eye_L_closed', 'face', EYE['L']['c'], (8, 4)),
    ('mouth_cavity', 'face', (772, 852), (6, 6)),
    ('mouth_pout', 'face', (772, 852), (6, 6)),
    ('mouth_closed', 'face', (772, 848), (6, 2)),
    ('hair_side_R', 'hair', (520, 420), (10, 14)),
    ('hair_side_L', 'hair', (1060, 560), (10, 14)),
    ('hair_bangs', 'hair', (770, 380), (14, 12)),
    ('hat', 'head', (800, 330), (12, 10)),
]
NAMES_ZH = {'back_hair': '后发', 'body_inner': '身体与延伸脖子', 'face_base': '脸底', 'hair_bangs': '前发',
            'hair_side_R': '右侧发', 'hair_side_L': '左侧发', 'hat': '蝴蝶结帽', 'mouth_cavity': '张嘴',
            'mouth_closed': '闭嘴微笑'}

os.makedirs(os.path.join(out_dir, 'parts'), exist_ok=True)
parts = []
for z, (pid, group, piv, (mc, mr)) in enumerate(META):
    full = Image.fromarray(layers[pid], 'RGBA').crop((X0, 0, X0 + 1200, 1600)).resize((CW, CH), Image.LANCZOS)
    bb = full.getbbox()
    assert bb, f'{pid} is empty'
    x0, y0 = max(0, bb[0] - 2), max(0, bb[1] - 2)
    x1, y1 = min(CW, bb[2] + 2), min(CH, bb[3] + 2)
    full.crop((x0, y0, x1, y1)).save(os.path.join(out_dir, 'parts', f'{pid}.png'), optimize=True)
    parts.append(dict(id=pid, name=pid.replace('_', ' ').title(), nameZh=NAMES_ZH.get(pid, pid), group=group,
                      zIndex=z, pivot=T(*piv), meshCols=mc, meshRows=mr,
                      src=f'./characters/mitsa/parts/{pid}.png', bounds=dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0),
                      visible=True, opacity=1))

rig = dict(schema=2, modelName='Mitsa · sheet-sliced 16-part rig', version='1.0.0-sheet-sliced',
           headPivot=T(770, 940), neckPivot=T(770, 975), eyeLCenter=T(*EYE['L']['iris'][:2]),
           eyeRCenter=T(*EYE['R']['iris'][:2]), mouthCenter=T(772, 848), bust=False,
           canvasWidth=CW, canvasHeight=CH, parts=parts)
json.dump(rig, open(os.path.join(out_dir, 'rig.json'), 'w'), ensure_ascii=False, indent=2)

# avatar: head crop of the original
av = Image.fromarray(src).crop((420, 300, 1120, 1000)).resize((256, 256), Image.LANCZOS)
av.save(os.path.join(out_dir, 'avatar.png'), optimize=True)

if dbg:
    os.makedirs(dbg, exist_ok=True)
    comp = Image.new('RGBA', (CW, CH), (255, 255, 255, 255))
    for p in parts:
        comp.alpha_composite(Image.open(os.path.join(out_dir, 'parts', p['id'] + '.png')), (p['bounds']['x'], p['bounds']['y']))
    comp.save(os.path.join(dbg, 'composite.png'))
    for pid in layers:
        im = Image.new('RGBA', (W, H), (120, 200, 120, 255))
        im.alpha_composite(Image.fromarray(layers[pid], 'RGBA'))
        im.crop((260, 120, 1380, 1000) if pid != 'body_inner' else (260, 800, 1380, 1600)).save(os.path.join(dbg, f'{pid}.png'))
print('ok', len(parts), 'parts')
