STATUS: ISSUES
(Read-only audit, 2026-12-19. Exports validated OK in every run. The ISSUES are art and rig defects, plus a face pose sheet that never showed the face.)
## How v2 was built (ordered steps + commands)
No file, log or transcript records the exact commands for p2l_mitsa_v2. The _mcp_*.log files hold only JVM and endpoint lines.
The steps below are rebuilt from mtimes, export_report.json fields and script defaults. INFERRED marks a guess.
1. raw/ (00:44–00:48): 11 parts from NB3/Gemini, 1728x2304 RGBA, already transparent (corner alpha 0).
2. `scripts/prep_v2.py` (raw/ → raw_rgba/). It ran before every out_vN. The file was last edited at 01:08 (after out_v3), and raw_rgba was rewritten at 01:09–01:10:22.
3. `live2d_pipeline.py nb3-import ../raw_rgba --map ../parts_map.json -o ../layout_out` (INFERRED). It writes layout_out/{layout.json, parts/, import_report.json, qa/} and was rewritten at 01:10:33 before v4.
   The run created __pycache__ for live2d_pipeline and nb3_parts at 00:49:57 under Python 3.12, which suggests the skill's `l2d` uv helper.
4. `live2d_pipeline.py run-p2l --layout ../layout_out/layout.json --out ../out_vN --name mitsa_v2 --p2l-dir /Applications/PSD2Live.app --app-version 3.9.1 --post-rig ../post_rig.json` (INFERRED).
   - The report gives name=mitsa_v2 and requested_app_version=3.9.1, which is not the default 3.8.4. The compiler was 3.14.0.
   - post_rig_summary is present. No --face-rect was passed, because poses_face shows the default top-of-canvas crop.
   - No expressions.json, extra_poses or sabun file is in the folder. The 6 expressions (smile, sad, angry, surprised, shy, sleepy) came from the defaults.
   - For comparison, the recorded form of the same command is in work/p2l_sankaku_v5/run.sh (it uses --app-version 3.14.0).
5. The loop was run 4 times: out_v1 00:52, v2 00:56, v3 01:05, v4 01:10. Only the v4 state of raw_rgba and layout_out survives.
Scripts in scripts/ (the first six are byte-identical to ~/.agents/skills/live2d-from-image/scripts; prep_v2.py copied them over from p2l_mitsa/scripts):
- live2d_pipeline.py: the CLI with recover-single, split-eyes, run-p2l (headless PSD2Live MCP: rig, post_rig, poses, export, validate), patch-web, validate-moc3, and the nb3-* subcommands.
- nb3_parts.py: nb3-sheet (contact sheet plus parts_map template) and nb3-import (register parts, colour-match, check, write layout.json).
- rig_tools.py: register, fit and audit for a reviewed parts map. No evidence it was run.
- studio.py: compiles rig presets and checks rendered motion. No evidence it was run.
- tracking.mjs, verify_web.mjs, viewer/camera.mjs: web export tracker math and checker. No evidence they were run.
- prep_v2.py (custom, 172 lines):
  - (a) Removes a white background by flood fill. This was a no-op because the inputs were already transparent.
  - (b) Clears the top 32.5% of eye_lash.
  - (c) Erases "extra ears" from hair_back. Only 8 px changed, so it did not work.
  - (d) Moves hat.png down by 69 px (3% of the height).
  - (e) Rescales and recentres eye_iris onto eye_white, per side, at 0.72 of the sclera width.
  - (f) Builds source.png by compositing the layers themselves.
## Part list and tags
raw/ files: 1728x2304 RGBA. The bbox is alpha>128, followed by the alpha>0 bbox when it is very different, which means faint alpha haze.
| file | bbox a>128 (x0,y0,x1,y1) | note |
|---|---|---|
| hair_back | 386,302,1335,1230 | a>0 from x=0. Has a neck stub and leftover ear smudges |
| body_clothes | 255,1078,1472,2264 | a>0 from y=7 (haze) |
| face_base | 524,383,1203,1107 | bald face with both ears, blush and nose; no mouth line |
| mouth_open | 798,966,928,1043 | a>0 down to y=2304 (haze) |
| eye_white | 637,772,1090,884 | 2 blobs. a>0 down to y=2105 |
| eye_iris | 339,989,1388,1295 | WRONG: 2 huge blobs of 65k px each, below the eyes. Fixed by prep (e) to 660,776,1067,887 |
| eye_lash | 605,675,1123,886 | 26 comps (stray strokes). Prep cut the top, leaving 16 comps at 605,748 |
| eye_close | 610,804,1116,867 | 7 comps |
| brows | 615,675,1109,711 | 7 comps, a>0 down to y=1862 |
| hair_front | 386,369,1335,942 | 1 comp |
| hat | 431,168,1296,575 | 431,237,1296,644 after the 69 px drop. Drawn level, NOT tilted as in the character sheet |
parts_map.json (l2d-nb3-parts v1, look "default" = raw_rgba/source.png). Draw order back→front = layout_out layer index:
| idx | id | group | tags |
|---|---|---|---|
| 0 | hair_back | body/hair | hair, back |
| 1 | body_clothes | body | clothes |
| 2 | face_base | head/face | face |
| 3 | mouth_open | head/face | mouth, open (check, reproject off) |
| 4–5 | eye_white_r/l | head/eyes | eye, white (split lr) |
| 6–7 | eye_iris_r/l | head/eyes | eye, iris |
| 8–9 | eye_lash_r/l | head/eyes | eye, lash, upper |
| 10–11 | eye_close_r/l | head/eyes | eye, close (check, reproject off) |
| 12–13 | brow_r/l | head/eyes | brow |
| 14 | hair_front | head/hair | hair, front |
| 15 | hat | head/hat | headwear |
The rig had 16 layers in total. Missing: mouth_closed, separate ears, neck, lower lashes, a back-of-head layer under the hat, and the cheek is baked into face_base.
nb3-import (layout_out/import_report.json): ok, no failures.
- Look IoU was 0.9999, but that is circular: source.png is the composite of the same layers, and the report flags "unused-input: source.png".
- Registration kept identity for every part. Low match scores: face_base 0.38, eye_white 0.33, brow 0.60, eye_close 0.12, mouth 0.007, hair_back 0.46 (visible fraction 3%).
## post_rig summary
post_rig.json is identical between v1 and v2 except for the layer name (hair_bangs → hair_front) and the web_ui title.
- disable_modifiers: hair, eye.see-through, brow.see-through, mouth.outline.
- author_axes: ParamFringeX "Fringe Sway" (-1..1). At -1/+1 it applies translate [∓0.012, 0] to layer:hair_front. Nothing else: no hat or ear axes.
- physics_modifiers: PhysFringe on hair_front.
  - Inputs: ParamAngleX (x, weight 70) and ParamAngleZ (angle, weight 30).
  - Output: ParamFringeX (vertex 1, scale 1.8). One segment: length 10, mobility 0.92, delay 0.9, accel 1.1.
- vts_tracking true. web_ui sliders and camera on, no toggles.
- Result in the report: post_rig_summary {rebound 0, keyforms 0, warnings []}. ParamFringeX does exist among the 52 parameters (overview.json).
## Export report facts
out_v4/export_report.json (elapsed 15.3 s, compiler 3.14.0):
- moc3_validation ok. MOC3 v5, header_ok, 1,934,080 bytes, 1 texture at 4096, physics, cdi3, 6 exp3, 5 motions, 2 groups. No missing files, issues or warnings.
- vts_validation ok, the same plus layout.vtube.json. added_mappings: ParamA/I/U/E/O.
- export_losses: dropped 0, deformer_id_warnings 0, approximated 70:
  - moc3 34: 26 deformer/part IDs over 63 bytes shortened, 7 "4-axis keyform grid exceeds 3 axes", 1 other.
  - vts 35: the same as moc3, plus "Face tracking mapping covers 21 of 52".
  - gif 1 (256 colours). web 0.
- v1 to v4 report diffs: v1 had 68 approximations. From v2 on there are 70, because DeformHairBackFollow gained a 4-axis grid loss in moc3 and vts. The rest of the changes are moc3 byte size and ids.
- What the pixel diff of poses_full shows:
  - v1→v3: changes in the hat and hair region (hat lowered, ear erase).
  - v3→v4: changes only around the eyes (iris re-fit).
- p2l_mitsa (v1 project): out_v1..v3 were all moc3 and vts ok, with 0 dropped. Approximated 40 → 48 → 52, and moc3 size 572 KB → 1.22 MB. post_rig was only applied in out_v3; out_v1 and v2 have post_rig_summary None.
## Known defects / lessons (each with evidence)
1. The face pose sheet is useless. out_v4/poses_face.png shows only the hat and hair top in all 6 cells.
   - Cause: run-p2l was run without --face-rect. The default rect is x 20–80%, y 2–32% of the canvas, which on this canvas is y 46–737, while the eyes are at y≈770 (live2d_pipeline.py:2015–2019).
   - Because of this, the blink, mouth-open (ParamMouthOpenY=1) and turn close-ups were never checked.
   - Fix: pass `--face-rect` around the face, for example 480,200,770,950 for this canvas.
2. Ear blobs appear on head turns. In poses_full B (AngleX -25) and C (+25) a dark brown smudge shows at the ear on the far side, and in D (AngleY 18) on both sides.
   - Source: hair_back still contains half-erased ear smudges (layout_out/parts/00_hair_back.png). prep_v2's remove_extra_ears changed only 8 px.
   - Lesson: generate hair_back without ears, or mask the ears by hand. Ears should live only in face_base, or better as their own layers.
3. There is no real closed mouth. face_base has no mouth, and the rest-state mouth in poses_full A–F is a faint broken pink dashed line from a collapsed mouth_open.
   - Lesson: add a mouth_closed line layer (tags mouth, closed), as p2l_mitsa had.
4. The hat is level and symmetric, not tilted as in the reference. It had to be pushed down 69 px by hand (prep_v2.lower_hat), so the raw hat did not sit on the head.
   - Turns use only the generic head deformers. There is no hat-specific post_rig axis.
   - In C, a hair lock pokes out past the brim on the left. Lesson: draw the hat tilted to match the 3-view, and check hat/hair tearing at AngleX ±25.
5. The eye parts are dirty.
   - The raw iris was oversized and misplaced, which needed the prep (e) hack.
   - eye_lash_r/l contain detached lower-lash fragments (layout_out/parts/08_*.png), and eye_close carries an extra stroke above the line.
   - eye_white has a grey top shadow.
   - Blink in poses_full F reads acceptably at sheet scale, but it was never inspected close up (see 1).
6. Faint alpha haze sits all over the raw parts: alpha>0 extends far beyond the content (mouth_open, eye_white and brows reach y≈1860–2304). nb3-import cropped it, but remove it before import.
7. The import checks are circular. source.png was synthesized from the parts (prep_v2.py tail), so look IoU 0.9999 proves nothing.
   - Lesson: use the real front image of the 3-view as the look source, so registration and colour checks mean something.
8. The neck is in hair_back as a skin stub (00_hair_back.png). No gap is visible in poses_full A–F, but the neck moves with the hair, not the body.
9. Rig coverage is thin. The only custom axis is a whole-bangs translate. hair_back gets a 4-axis grid approximated in moc3. VTS face tracking covers 21 of 52.
   - Many deformer IDs were shortened in moc3, which is harmless (export_report losses).
10. p2l_mitsa (v1 project) used different art: a 768x1024 pack from studio/public/characters/mitsa_shou, built by build_mitsa_shou.py from layers_in/ (17 hand-split PNGs).
    - Its 19 layers included ear_L, mouth_closed and mouth_cavity, hand_R (tag object), body split into inner/shirt/tie, a tilted hat, and no brows.
    - Its scripts fix_fragments.py (refills bang pinholes, extends bangs 32 px under the brim, ellipse-masks back_hair) and trim_back_hair.py were workarounds.
    - out_v3/poses_full still shows: a semi-transparent hat over the hair, rectangular notches cut into the hair sides, white outline halos, broken blink lines in F, and face-edge gaps in D/E. v2 was a clear improvement.
11. What to reuse:
    - The skill scripts as-is.
    - The parts_map layout: group, tags and split "lr" for the eyes and brows, plus check/reproject off for the alternate-state parts.
    - post_rig PhysFringe as a starting point.
    - A run-p2l command in the run.sh style, with --face-rect added and an --app-version that matches the installed app (3.14.0 in sankaku).
