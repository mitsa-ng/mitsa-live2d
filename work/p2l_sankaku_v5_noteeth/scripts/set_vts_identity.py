"""PSD2Live gives every export the same ModelID and name; VTube Studio needs them distinct to keep both versions."""
import hashlib, json
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "out_noteeth/export_vtube-studio/layout.vtube.json"
cfg = json.loads(path.read_text(encoding="utf-8-sig"))
cfg["Name"] = "Sankaku 無牙版"
cfg["ModelID"] = hashlib.md5(b"sankaku_flat_v5_noteeth").hexdigest()
path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
