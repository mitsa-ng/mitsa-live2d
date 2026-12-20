import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    r,_ = p._tool("workspace_list_operations", {"request": {}})
    d = r.get("data", r)
    ops = d.get("operations") or d.get("items") or d
    print(list(ops[0].keys()))
    for o in ops:
        print(o.get("operation") or o.get("id") or o.get("tool"), "|", (o.get("summary") or "")[:120])
