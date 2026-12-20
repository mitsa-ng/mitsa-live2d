import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    seen={}
    off=0
    while True:
        r,_=p._tool("workspace_list_operations", {"request":{"offset":off,"limit":64}})
        d=r.get("data",r); it=d.get("items",[])
        for o in it: seen[o["id"]]=o["description"][:150]
        if len(it)<64: break
        off+=64
    for k,v in seen.items(): print(k,"|",v)
