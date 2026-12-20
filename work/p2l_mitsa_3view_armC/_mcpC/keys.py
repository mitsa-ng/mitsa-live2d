# keys.py <dir> <project> [setup] : centroid shift of hair_front/hair_back/face at the 8 AngleX/Y grid keys
import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
import numpy as np
from PIL import Image
D=sys.argv[1]
VP = {"mode":"canvas_rect","left":330,"top":100,"width":1150,"height":960}
KEYS=[(x,y) for y in (-20,0,20) for x in (-30,0,30)]
def cen(p, lid, pose):
    d,imgs=p.call("view_render_poses",{"viewport":VP,"poses":[pose],"columns":1,"background":"transparent","target_long_edge":1150,"include_layer_ids":[lid]})
    a=np.array(Image.open(io.BytesIO(imgs[0])).convert("RGBA"))[24:,:,3]>128; ys,xs=np.nonzero(a); return np.array([xs.mean(), ys.mean()])
with client() as p:
    p.edit("project_open", path=sys.argv[2], discard_unsaved=True)
    if len(sys.argv)>3 and sys.argv[3]=="both_face":
        ov,_=p.call("workspace_overview",{"limit":500}); dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
        fd=dn["脸变形器"].split(":",1)[1]
        p.edit("object_edit_appearance", edits=[{"action":"bind","kind":"mesh","id":m,"parent_id":fd,"space":"canvas"} for m in ("ArtMeshFrontHair","ArtMeshHeadwear")])
        p.edit("keyform_apply", changes=[{"op":"delete","target":t,"parameter":pp} for t in ("mesh:ArtMeshFrontHair","mesh:ArtMeshHeadwear") for pp in ("ParamAngleX","ParamAngleY")])
    out={}
    for lid in ("hair_front","hair_back","face","eye_iris_l","eye_iris_r"):
        r=cen(p,lid,{})
        out[lid]={f"{x},{y}": (cen(p,lid,{"ParamAngleX":x,"ParamAngleY":y})-r).round(1).tolist() for x,y in KEYS if (x,y)!=(0,0)}
    print(json.dumps(out))
