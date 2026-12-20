#!/bin/sh
# Rebuild the mitsa model from the Gemini drawings: ./run.sh <out_name>   e.g. ./run.sh out_v2
# Needs /Applications/PSD2Live.app to load (its libp2l_runtime.dylib must pass Gatekeeper).
set -e
W="$(cd "$(dirname "$0")" && pwd)"; OUT="$W/${1:?out dir name}"
cd /Users/mac/Movies/L2D   # trusted cwd for uv, never a data folder
l2d() { uv run --no-project --no-config --no-build --exclude-newer P7D --python 3.12 --with pillow==13.0.0 --with numpy==2.5.5 --with opencv-python-headless==5.1.0.95 --with scipy==1.18.1 --with psd-tools==1.27.0 --with attrs==26.1.0 python -I "$@"; }
python3 -I "$W/prep.py"
rm -rf "$W/layout"
# exit 1 = eye_white / eye_iris / brow sit just under the 80 % pre-reprojection match; reviewed and accepted
l2d "$W/run_p2l.py" nb3-import "$W/nb3_raw" --map "$W/parts_map.json" -o "$W/layout" || [ $? -eq 1 ]
l2d "$W/run_p2l.py" run-p2l --layout "$W/layout/layout.json" --out "$OUT" --name mitsa_3view \
  --p2l-dir /Applications/PSD2Live.app --app-version 3.14.0 --post-rig "$W/post_rig.json" --extra-poses "$W/extra_poses.json" --face-rect 330,100,1150,960
python3 -I "$W/set_vts_identity.py" "$OUT"
