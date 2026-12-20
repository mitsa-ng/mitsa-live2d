import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    s=p._schemas()
    print(json.dumps(s["workspace_inspect"],indent=0)[:3000])
    print(json.dumps(s["view"],indent=0)[:3000])
