import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    objs=[]; off=0
    while True:
        pg,_=p.call("workspace_inspect", {"scope":"objects","limit":64,"offset":off}); it=pg.get("items",[]); objs+=it
        if len(it)<64: break
        off+=64
    for o in objs:
        if o.get("layerId") in ("hair_back","face"):
            r,_=p.call("workspace_inspect", {"scope":"objects","target":o["target"]})
            print(json.dumps({k:r[k] for k in ("target","parent","forms","axes","channels")},ensure_ascii=False))
            print([ (i["name"],i["parameters"]) for i in r["inherited"]]); print('----')
