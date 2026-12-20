# exp_bind.py <dir> <deformer-name> : reopen v36, bind hair_back to deformer, measure centroid shifts of hair_front/hair_back/face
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
    ov,_=p.call("workspace_overview",{"limit":500})
    dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
    if sys.argv[2] != "none":
        did=dn[sys.argv[2]].split(":",1)[1]
        p.edit("object_edit_appearance", edits=[{"action":"bind","kind":"mesh","id":"ArtMeshHeadwear","parent_id":did,"space":"canvas"}])
    if "--del" in sys.argv:
        p.edit("keyform_apply", changes=[{"op":"delete","target":"mesh:ArtMeshHeadwear","parameter":"ParamAngleX"},{"op":"delete","target":"mesh:ArtMeshHeadwear","parameter":"ParamAngleY"}])
    r,_=p.call("workspace_inspect", {"scope":"objects","target":"mesh:ArtMeshHeadwear"})
    print("parent:", r["parent"][-40:], "forms", r["forms"], r["axes"])
    res={}
    for lid in ("hair_front","hair_back","face"):
        for k,pose in POSES.items():
            d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
            res[(lid,k)]=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[...,3]
    for k in "EFGHI":
        s={lid: stats(res[(lid,k)])-stats(res[(lid,"A")]) for lid in ("hair_front","hair_back","face")}
        f=res[("hair_front",k)][24:]>128; b=res[("hair_back",k)][24:]>128; fa=res[("face",k)][24:]>128
        print(k, " ".join(f"{l[5:] if l.startswith('hair') else l}:({v[0]:+.0f},{v[1]:+.0f})" for l,v in s.items()), "bangs_out", int((f&~b&~fa).sum()))
    if len(sys.argv)>3 and sys.argv[3].endswith(".npz"): np.savez_compressed(sys.argv[3], **{f"{l}_{k}":v for (l,k),v in res.items()})
