"""PSD2Live gives every export the same ModelID and name; VTube Studio needs them distinct from the older mitsa models."""
import hashlib, json, sys
from pathlib import Path

path = Path(sys.argv[1]) / "export_vtube-studio/layout.vtube.json"
cfg = json.loads(path.read_text(encoding="utf-8-sig"))
cfg["Name"] = "mitsa 三視圖版"
cfg["ModelID"] = hashlib.md5(b"mitsa_3view").hexdigest()
path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(path, cfg["Name"], cfg["ModelID"])
