import sys, json; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    print(p.state())
    for t in sys.argv[2:]:
        r,_=p.call("workspace_inspect", {"scope":"objects","target":t})
        print(t, json.dumps(r,ensure_ascii=False)[:6000]); print('----')
