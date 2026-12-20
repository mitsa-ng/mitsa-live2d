# render.py <dir> <tag> : renders hair_front/hair_back/face alone at rest + E..I, saves npz of alpha masks (canvas px, face rect)
import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
POSES = {"A":{}, "E":{"ParamAngleX":-25,"ParamAngleY":10}, "F":{"ParamAngleX":25,"ParamAngleY":-10},
         "G":{"ParamAngleX":-30,"ParamAngleY":20}, "H":{"ParamAngleX":30,"ParamAngleY":20}, "I":{"ParamAngleX":-30,"ParamAngleY":-20},
         "J":{"ParamAngleX":30,"ParamAngleY":-20}}
extra = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
out = {}
with client() as p:
    for lid in ("hair_front","hair_back","face"):
        for k, pose in POSES.items():
            pz = dict(pose); pz.update(extra.get(k, {}))
            d, imgs = p.call("view_render_poses", {"viewport":VP, "poses":[pz], "columns":1, "background":"transparent",
                                                   "target_long_edge":1150, "include_layer_ids":[lid]})
            im = np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))
            if lid=="hair_front" and k=="A": print(d.get("tiles") or {kk:v for kk,v in d.items() if kk!="comparison"}, im.shape)
            out[f"{lid}_{k}"] = im[...,3]
np.savez_compressed(f"{sys.argv[1]}/masks_{sys.argv[2]}.npz", **out)
