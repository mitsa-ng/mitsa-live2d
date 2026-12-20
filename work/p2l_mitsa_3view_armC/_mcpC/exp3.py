import sys, json, io; sys.path.insert(0, sys.argv[1]); from cli import client
D=sys.argv[1]
with client() as p:
    p.edit("project_open", path=D+"/v36.psd2live", discard_unsaved=True)
    ov,_=p.call("workspace_overview",{"limit":500}); dn={d["name"]:d["target"] for d in ov["deformers"]["items"]}
    fd=dn["脸变形器"].split(":",1)[1]
    p.edit("object_edit_appearance", edits=[{"action":"bind","kind":"mesh","id":m,"parent_id":fd,"space":"canvas"} for m in ("ArtMeshFrontHair","ArtMeshHeadwear")])
    p.edit("keyform_apply", changes=[{"op":"delete","target":t,"parameter":pp} for t in ("mesh:ArtMeshFrontHair","mesh:ArtMeshHeadwear") for pp in ("ParamAngleX","ParamAngleY")])
    t="mesh:ArtMeshFrontHair"
    try: print(p.edit("keyform_apply", changes=[{"op":"seed","target":t,"key":{"ParamAngleX":30,"ParamFringeX":0}}]))
    except Exception as e: print("seed err", e)
    i,_=p.call("workspace_inspect", {"scope":"objects","target":t}); print({k:i.get(k) for k in ("forms","axes")})
    try: print(str(p.edit("rig_deform", changes=[{"target":t,"key":{"ParamAngleX":30,"ParamFringeX":0},"operations":[{"type":"translate","delta":[0.05,0]}]}]))[:300])
    except Exception as e: print("deform err", e)
    r,_=p.call("mesh_get_topology", {"target":t,"limit":3}); print({k:v for k,v in r.items() if k!="items"})
