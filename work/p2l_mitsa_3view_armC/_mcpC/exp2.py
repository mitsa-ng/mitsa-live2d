import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
D=sys.argv[1]
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
def cen(p, lid, pose):
    d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
    a=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[24:,:,3]>128; ys,xs=np.nonzero(a); return round(xs.mean()+330,1), round(ys.mean()+100,1)
with client() as p:
    p.edit("project_open", path=D+"/v36.psd2live", discard_unsaved=True)
    ov,_=p.call("workspace_overview",{"limit":500}); dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
    fd=dn["脸变形器"].split(":",1)[1]
    p.edit("object_edit_appearance", edits=[{"action":"bind","kind":"mesh","id":m,"parent_id":fd,"space":"canvas"} for m in ("ArtMeshFrontHair","ArtMeshHeadwear")])
    p.edit("keyform_apply", changes=[{"op":"delete","target":t,"parameter":pp} for t in ("mesh:ArtMeshFrontHair","mesh:ArtMeshHeadwear") for pp in ("ParamAngleX","ParamAngleY")])
    r=p.edit("canvas_warp", id="HairShared", name="HairShared", meshes=["ArtMeshFrontHair","ArtMeshHeadwear"], add_to="parent_of_selected", size_strategy="selection_bounds", rows=3, columns=5)
    print("warp:", r)
    w = "warp:"+(r.get("id") or "HairShared")
    print(p.call("workspace_inspect", {"scope":"objects","target":w})[0])
    for k in [{"ParamAngleX":30,"ParamAngleY":0}]:
        try:
            print(p.edit("keyform_apply", changes=[{"op":"seed","target":w,"key":k}]))
        except Exception as e: print("seed err", e)
        try:
            print(p.edit("rig_deform", changes=[{"target":w,"key":k,"operations":[{"type":"translate","delta":[0.05,0]}]}]))
        except Exception as e: print("deform err", e)
    i,_=p.call("workspace_inspect", {"scope":"objects","target":w}); print({k:i[k] for k in ("parent","forms","axes")})
    for lid in ("hair_front","hair_back"):
        print(lid, cen(p,lid,{}), cen(p,lid,{"ParamAngleX":30}), cen(p,lid,{"ParamAngleX":15}))
    p.edit("project_save_as", path=D+"/exp2.psd2live")
