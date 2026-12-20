import sys; sys.path.insert(0, sys.argv[1]); from cli import client
with client() as p:
    print(sorted(p.tools()))
    r,_ = p.call("workspace_call_list", {}) if "workspace_call_list" in p.tools() else ({},[])
