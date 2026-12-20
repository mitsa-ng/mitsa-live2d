# exp_role.py <dir> <role> [part] : reopen v36, reclassify hair_back, rig_generate, measure
import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
POSES = {"A":{}, "E":{"ParamAngleX":-25,"ParamAngleY":10}, "F":{"ParamAngleX":25,"ParamAngleY":-10},
         "G":{"ParamAngleX":-30,"ParamAngleY":20}, "H":{"ParamAngleX":30,"ParamAngleY":20}, "I":{"ParamAngleX":-30,"ParamAngleY":-20}}
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
def stats(a):
    a=a[24:]>128; ys,xs=np.nonzero(a); return np.array([xs.mean(), ys.mean()])
with client() as p:
    p.edit("project_open", path=sys.argv[1]+"/v36.psd2live", discard_unsaved=True)
    req={"layer_id":"hair_back","role":sys.argv[2]}
    if len(sys.argv)>3 and not sys.argv[3].endswith(".npz"): req["part"]=sys.argv[3]
    print(p.edit("layer_classify", **req))
    print(str(p.edit("rig_generate", preset_group="modern-standard"))[:300])
    objs=[]; off=0
    while True:
        pg,_=p.call("workspace_inspect", {"scope":"objects","limit":64,"offset":off}); it=pg.get("items",[]); objs+=it
        if len(it)<64: break
        off+=64
    tg=[o["target"] for o in objs if o.get("layerId")=="hair_back"][0]
    r,_=p.call("workspace_inspect", {"scope":"objects","target":tg})
    print(tg, "parent:", r["parent"], "forms", r["forms"], r["axes"], r["static"]["draw_order"])
    res={}
    for lid in ("hair_front","hair_back","face"):
        for k,pose in POSES.items():
            d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
            res[(lid,k)]=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[...,3]
    for k in "EFGHI":
        s={lid: stats(res[(lid,k)])-stats(res[(lid,"A")]) for lid in ("hair_front","hair_back","face")}
        f=res[("hair_front",k)][24:]>128; b=res[("hair_back",k)][24:]>128; fa=res[("face",k)][24:]>128
        print(k, " ".join(f"{l}:({v[0]:+.0f},{v[1]:+.0f})" for l,v in s.items()), "bangs_out", int((f&~b&~fa).sum()))
    if sys.argv[-1].endswith(".npz"): np.savez_compressed(sys.argv[-1], **{f"{l}_{k}":v for (l,k),v in res.items()})
