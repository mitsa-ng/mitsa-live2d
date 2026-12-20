#!/bin/sh
# Rebuild everything from the drawings to out_v5/
cd "$(dirname "$0")/scripts" && python3 split_wave_arm.py && python3 extract_closed_mouth.py && python3 fix_hair_rim.py && python3 split_temple.py && python3 add_eye_highlight.py && python3 build_layout.py && python3 build_psd.py &&
python3 live2d_pipeline.py run-p2l --layout ../layout_out/layout.json --out ../out_v5 --name sankaku_flat_v5 --p2l-dir /Applications/PSD2Live.app --app-version 3.14.0 --expressions ../expressions.json --extra-poses ../extra_poses.json --post-rig ../post_rig.json --sabun-poses ../sabun_poses.json
