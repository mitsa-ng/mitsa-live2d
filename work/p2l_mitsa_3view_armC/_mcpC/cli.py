import sys, json
sys.path.insert(0, "/Applications/PSD2Live.app/Contents/app/resources")
import mcp_proxy
from pathlib import Path
c = json.loads((Path(__file__).parent/"conn.json").read_text())
def client(): return mcp_proxy.Client(endpoint=c["endpoint"], token=c["token"], timeout=300.0)
