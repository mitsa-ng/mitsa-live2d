import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
D=sys.argv[1]
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
def cen(p, lid, pose):
    d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
    a=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[24:,:,3]>128; ys,xs=np.nonzero(a); return np.array([xs.mean(), ys.mean()])
M={"hair_front":("mesh:ArtMeshFrontHair","ParamFringeX"),"hair_back":("mesh:ArtMeshHeadwear","ParamBackHairX")}
with client() as p:
    p.edit("project_open", path=D+"/v36.psd2live", discard_unsaved=True)
    ov,_=p.call("workspace_overview",{"limit":500}); dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
    fd=dn["脸变形器"].split(":",1)[1]
    p.edit("object_edit_appearance", edits=[{"action":"bind","kind":"mesh","id":t.split(":")[1],"parent_id":fd,"space":"canvas"} for t,_ in M.values()])
    p.edit("keyform_apply", changes=[{"op":"delete","target":t,"parameter":pp} for t,_ in M.values() for pp in ("ParamAngleX","ParamAngleY")])
    p.edit("keyform_apply", changes=[{"op":"seed","target":t,"key":{"ParamAngleX":30,"ParamAngleY":20,f:0}} for t,f in M.values()])
    for l,(t,f) in M.items():
        i,_=p.call("workspace_inspect", {"scope":"objects","target":t}); print(l, i["forms"], i["axes"])
    pose={"ParamAngleX":30,"ParamAngleY":20}
    before={l:cen(p,l,pose) for l in M}
    p.edit("rig_deform", changes=[{"target":t,"key":{"ParamAngleX":30,"ParamAngleY":20,f:0},"operations":[{"type":"translate","delta":[0.1,0.1]}]} for t,f in M.values()])
    for l in M: print(l, "shift px for delta 0.1,0.1:", (cen(p,l,pose)-before[l]).round(2), "rest unchanged:", cen(p,l,{}).round(1))
    for l,(t,f) in M.items():
        r,_=p.call("mesh_get_topology", {"target":t,"limit":1}); print(l, r["bounds"])
