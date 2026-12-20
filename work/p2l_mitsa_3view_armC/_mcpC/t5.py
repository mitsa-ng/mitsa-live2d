import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    for op in sys.argv[2:]:
        r,_=p._tool("workspace_get_operation", {"request":{"id":op}})
        print(op, json.dumps(r,ensure_ascii=False)[:5000]); print("=====")
