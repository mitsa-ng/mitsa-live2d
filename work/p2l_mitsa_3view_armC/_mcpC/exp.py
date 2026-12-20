# exp.py <dir> <name> '<json spec>' : reopen v36, apply {"bind":{mesh_layer:deformer_name}, "delete":{layer:[params]}}, render sheet + metrics
import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
D=sys.argv[1]; name=sys.argv[2]; spec=json.loads(sys.argv[3])
SHEET=[{}, {"ParamEyeLOpen":0,"ParamEyeROpen":0}, {"ParamMouthOpenY":0}, {"ParamMouthOpenY":1},
       {"ParamAngleX":-25,"ParamAngleY":10}, {"ParamAngleX":25,"ParamAngleY":-10},
       {"ParamAngleX":-30,"ParamAngleY":20}, {"ParamAngleX":30,"ParamAngleY":20}, {"ParamAngleX":-30,"ParamAngleY":-20}]
POSES = dict(zip("AEFGHI", [SHEET[0]]+SHEET[4:]))
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
def stats(a):
    a=a[24:]>128; ys,xs=np.nonzero(a); return np.array([xs.mean(), ys.mean()])
with client() as p:
    p.edit("project_open", path=spec.get("project", D+"/v36.psd2live"), discard_unsaved=True)
    objs=[]; off=0
    while True:
        pg,_=p.call("workspace_inspect", {"scope":"objects","limit":64,"offset":off}); it=pg.get("items",[]); objs+=it
        if len(it)<64: break
        off+=64
    by={o["layerId"]:o["target"] for o in objs if o.get("layerId")}
    ov,_=p.call("workspace_overview",{"limit":500})
    dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
    edits=[{"action":"bind","kind":"mesh","id":by[l].split(":",1)[1],"parent_id":dn[dname].split(":",1)[1],"space":"canvas"} for l,dname in spec.get("bind",{}).items()]
    if edits: p.edit("object_edit_appearance", edits=edits)
    ch=[{"op":"delete","target":by[l],"parameter":pp} for l,ps in spec.get("delete",{}).items() for pp in ps] + \
       [dict(c, target=by[c["target"]]) for c in spec.get("changes",[])]
    if ch: p.edit("keyform_apply", changes=ch)
    for l in ("hair_front","hair_back"):
        r,_=p.call("workspace_inspect", {"scope":"objects","target":by[l]})
        print(l, "parent", [k for k,v in dn.items() if v.split(":",1)[1]==r["parent"]], "forms", r["forms"], list(r["axes"]))
    d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":SHEET,"columns":3,"background":"checkerboard","target_long_edge":1600})
    open(f"{D}/sheet_{name}.png","wb").write(imgs[0])
    res={}
    for lid in ("hair_front","hair_back","face"):
        for k,pose in POSES.items():
            d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
            res[(lid,k)]=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[...,3]
    for k in "EFGHI":
        s={lid: stats(res[(lid,k)])-stats(res[(lid,"A")]) for lid in ("hair_front","hair_back","face")}
        f=res[("hair_front",k)][24:]>128; b=res[("hair_back",k)][24:]>128; fa=res[("face",k)][24:]>128
        print(k, " ".join(f"{l}:({v[0]:+.0f},{v[1]:+.0f})" for l,v in s.items()), "bangs_out", int((f&~b&~fa).sum()), "back_beside", int((b&~f&~fa).sum()))
    f=res[("hair_front","A")][24:]>128; b=res[("hair_back","A")][24:]>128; fa=res[("face","A")][24:]>128
    print("A bangs_out", int((f&~b&~fa).sum()), "back_beside", int((b&~f&~fa).sum()))
    np.savez_compressed(f"{D}/masks_{name}.npz", **{f"{l}_{k}":v for (l,k),v in res.items()})
    if spec.get("save"): p.edit("project_save_as", path=f"{D}/{name}.psd2live")
