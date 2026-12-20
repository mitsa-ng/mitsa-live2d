import sys, secrets, subprocess, json, time
sys.path.insert(0, "/Users/mac/Movies/L2D/work/p2l_sankaku_v5_noteeth/scripts")
import live2d_pipeline as lp
from pathlib import Path
W = Path(__file__).parent
port = lp.pick_ephemeral_port(); token = f"p2l_{secrets.token_hex(16)}"
store = W / "store"; store.mkdir(exist_ok=True)
cmd = lp.build_p2l_mcp_cmd(lp.discover_p2l_dir(Path("/Applications/PSD2Live.app")), port, token, store, app_version="3.14.0")
proc = subprocess.Popen(cmd, stdout=open(W/"out.log","w"), stderr=open(W/"err.log","w"), start_new_session=True)
lp.wait_for_mcp(port, proc, 600.0, token=token)
(W/"conn.json").write_text(json.dumps({"endpoint": f"http://127.0.0.1:{port}/mcp", "token": token, "pid": proc.pid}))
print("ready", port, proc.pid)
