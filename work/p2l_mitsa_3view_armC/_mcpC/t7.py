import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    r,_=p._tool("workspace_get_operation", {"request":{"id":sys.argv[2]}})
    for o in r["data"]["request_schema"]["properties"]["changes"]["items"]["oneOf"]:
        op=o["properties"].get("op",{}).get("const")
        if op in sys.argv[3:]: print(json.dumps(o,ensure_ascii=False)); print()
