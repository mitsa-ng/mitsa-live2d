# mitsa: one front image → NB3 parts (Gemini app, by hand) → Live2D

Refs: `SKILL` = SKILL.md, `NBW` = references/nano-banana-workflow.md, `NB3` = references/nb3-parts.md,
`SA` = references/standalone.md, `MCP` = references/psd2live-mcp.md, `RP` = references/rig-patterns.md,
`EX` = work/p2l_sankaku_v5_noteeth (worked example). "n/s" = not specified in references.

## 0. Rules that shape everything
- One part per request, full source attached every time; several parts at once drift more (NB3 §2).
  NBW §"Split up to six images" allows 3–6 images per call, but only on an interface with layered output; whether the Gemini desktop app has one: n/s. Use one part per request.
- Keep canvas size and aspect ratio exactly (NB3 §2 shared rules). Output resolution: n/s. NB3 may return a slightly different canvas; import stretches it to the source canvas, then refines with ECC (NB3 §4.1). So check that the aspect ratio matches before importing.
- Expect 2–3 rounds per part; regenerate only the failed part (NB3 §1, NBW §"Decide what to send" 3).
- Order of generation: hairless base, then hair, then face kit, then clothes and accessories; each prompt names what covers the part (NB3 §2 "Order").
- **Background (deviation).** NB3 §2 asks for a fully transparent background; keying a flat colour is n/s, and the importer does no background removal (SA §"Prepare one look"). Use **pure blue #0000FF**: hair/cap/shirt/skin are warm beige-brown (R>G>B), jacket/eyes/strap are green, tie/blush are red-pink, highlights are white. Blue is the only primary absent from all of them. Green would eat the jacket, eyes and strap. Magenta/red would eat the tie and blush. White would eat the sclera and highlights. Cyan contains green.

## 1. Parts (painter order bottom → top; = `parts` order in parts_map.json)
| # | file (id) | group | tags / map flags | what to draw, incl. hidden areas |
|---|---|---|---|---|
| 1 | hair_back.png | head/hair | `["hair","back"]` | back-of-head hair behind the face, completed under face, bangs, cap; rounded crown |
| 2 | jacket_back.png | body | `["top"]` | inside lining + back collar seen behind neck/shoulders (skip if none shows) |
| 3 | body.png | body | `["body"]` | neck (continued up under chin), shirt + red smiley tie, hands, legs, shoes; shirt/shoulders completed under jacket |
| 4 | jacket.png | body | `["top"]` | front of oversized green jacket + both sleeves, slipping off shoulders as drawn |
| 5 | face.png | head/face | `["face"]` | head skin + outline, no features; forehead completed under bangs and cap |
| 6 | blush.png | head/face | `["face","detail"]`, `reproject:false` | blush marks only, soft edges |
| 7 | mouth_closed.png | head/face | `["mouth","closed"]`, `layout:false` | small closed smile exactly as drawn |
| 8 | mouth_open.png | head/face | `["mouth","open"]`, `check:false`, `reproject:false` | same mouth half open, same position, dark cavity |
| 9 | eye_white.png | head/eyes | `["eye","white"]`, `split:"lr"` | both whites, complete under irises |
| 10 | eye_iris.png | head/eyes | `["eye","iris"]`, `split:"lr"` | full green irises incl. top under the lid, no pupils |
| 11 | eye_lash.png | head/eyes | `["eye","lash","upper"]`, `split:"lr"` | upper lids, lashes, creases |
| 12 | eye_closed.png | head/eyes | `["eye","closed"]`, `split:"lr"`, `check:false`, `reproject:false` | both eyes closed, lid line at the open lids' position |
| 13 | brows.png | head/eyes | `["brow"]`, `split:"lr"` | both brows, complete under bangs |
| 14 | hair_side.png | head/hair | `["hair","front"]` | side tufts beside the face (skip if none) |
| 15 | hair_front.png | head/hair | `["hair","front"]` (never split) | bangs incl. long strands between the eyes; roots continued under the brim |
| 16 | hat_crown.png | head/hat | `["object"]` | cap crown + band + green buckle strap, no brim/bow; completed under hair, brim, bow; fabric extended ~4–5% down behind the brim |
| 17 | hat_brim.png | head/hat | `["object"]` | front brim only |
| 18 | hat_bow.png | head/hat | `["object"]` | the bow, on the side it is drawn (do not mirror) |

Sources: tags hair/face/detail/top/body, `split`, `check`, `reproject`, `layout`, Method A mouth flags (NB3 §3). Eye tags white/iris (RP §2.3); `lash`,`upper`/`brow` (EX scripts/build_layout.py); `["eye","closed"]` (RP §3; EX uses `["eye","close"]`). Closed eye as `check:false` (NB3 §3). Hat split + underfill (RP §5.1). `["object"]` for props (RP §7). A tag for headwear in PSD2Live's vocabulary: n/s locally (external PSD_LAYER_SPEC). Groups follow EX build_layout.py. Nose: chibi, usually not drawn; add a `nose` part only if one shows (NB3 §2 prompt, "nothing around it"). Lower lashes: only if drawn (NB3 §2 eye kit).

## 2. Gemini prompts
Each time, attach **`source.png`** (the full front view, unchanged). Optionally attach a second image for the hard parts: `ref/01_hat.png` (hat), `ref/02_hair_back.png`, `ref/07_mouth_open.png`. A second approved reference is allowed for context (NBW §"Complete a missing part"). Then say "position from the first image". Download each result and save it as `gemini/<file>` from §1. Paste the **shared header** first. It is NB3 §2 verbatim except line 3 (the background, see §0):

```text
Keep the canvas size and aspect ratio of the input image exactly.
Do not move, resize, rotate, or recolour anything you keep: every kept pixel stays where it is.
Output only the requested part on a flat, solid pure blue (#0000FF) background everywhere else (no gradient, no white, no checkerboard, no drop shadow, no glow).
Draw the areas that other parts hide with the same line weight, colours, and shading as the visible areas.
Add nothing that is not in the input: no new details, accessories, highlights, or text.
```
Then append one line per request. Verbatim NB3 §2 text is marked (V). The rest is adapted from the NB3 §2 table.
1. body: `Output only the body below the head: neck, beige shirt with the red smiley-face tie, both hands, legs and shoes, in the same pose. Leave out the head, hair, cap and the dark-green jacket. Complete the shirt, tie and shoulders where the jacket covers them, and continue the neck up under the chin.`
2. face: `Output only the face and head skin with its outline. No eyes, brows, nose, mouth, blush, or hair: fill those areas with the surrounding skin tone.` (V) `Continue the forehead up to the hairline where the bangs and the cap hide it.`
3. hair_back: `Output only the hair at the back of the head, directly behind the face, as it looks with the front hair and side locks removed.` (V) `Also remove the cap and complete the rounded top of the head under it.`
4. hair_side: `Output only the side locks beside the face, complete where the face and front hair hide them.` (V)
5. hair_front: `Output only the front hair (bangs) exactly as drawn,` (V) ` including the long strands between the eyes. Continue the roots up under the cap brim so no strand ends where the cap covered it. Do not draw the cap.`
6. brows: `Output only both eyebrows, complete where the bangs hide them.` (V)
7. eye_white: `Output only the whites of both eyes, complete where the irises cover them. Keep the eye shape and the lid shadow exactly as drawn. Do not draw irises, pupils, lids, or lashes.` (V)
8. eye_iris: `Output only the irises of both eyes as complete shapes, including the top that the upper eyelid hides. Keep their colours, gradient, and highlights exactly as drawn. Do not add pupils or any dark centre that is not in the input. Do not draw lids or lashes.` (V)
9. eye_lash: `Output only the upper eyelids, upper lashes, and eyelid crease lines of both eyes exactly as drawn, without the eyebrows. Do not change their shape, thickness, or angle.` (V)
10. eye_closed (own wording; n/s in NB3 §2): `Output only both eyes gently closed: one curved closed-lid line with lashes per eye, at the same position, width and line colour as the open upper lids. No whites, irises, brows, or skin patch.`
11. mouth_closed: `Output only the mouth exactly as drawn.` (V)
12. mouth_open: `Output only this character's mouth opened about halfway, in the same position, style, and line colour, with the dark inner cavity.` (V)
13. blush: `Output only the blush marks as drawn, with their soft edges.` (V)
14. jacket_back: `Output only the back piece of the dark-green jacket: the inside and back that show behind the neck and body.` (V, garment named)
15. jacket: `Output only the front piece of the dark-green jacket: what is in front of the body,` (V) ` with both sleeves, slipping off the shoulders exactly as drawn. Complete it where the hair and hands hide it.`
16. hat_crown: `Output only the beige newsboy cap's crown and band with the green buckle strap, tilted exactly as drawn, without the brim and without the bow. Complete it where the hair, the brim and the bow hide it, and continue the fabric a little down behind the brim.`
17. hat_brim: `Output only the front brim of the cap exactly as drawn, with nothing behind it.`
18. hat_bow: `Output only the bow on the cap exactly as drawn, on the same side, complete where the hair hides it.`

Reject on sight and regenerate: added pupils or redrawn lids (NB3 §2 eye kit); a skin rectangle behind small parts (NB3 §4 `opaque-rect`); a mirrored or moved bow/tilt; a part that needs a big non-rigid warp to fit (NBW §"Register" 1). Also check for a corner watermark or a non-blue background (n/s in references; erase or regenerate).

## 3. Downloads → registered RGBA parts
Run from a trusted folder, never inside `gemini/` (SKILL §"Shell Helpers"). The keying step is **n/s in references**. The script below is my own suggestion (smoke-tested only on a synthetic 50×50 image; thresholds untuned), using SKILL's pinned versions. Note that `nb3-sheet`/`nb3-import` read only `*.png` and turn an RGB file into fully opaque RGBA (scripts/nb3_parts.py `list_raw_inputs`), so keying must happen first. Save it as `/Users/mac/Movies/L2D/work/p2l_mitsa_3view/key.py`:
```python
import sys, numpy as np
from PIL import Image
from scipy import ndimage
src, dst, key = sys.argv[1:4]                      # key: hex like 0000FF, or "corner"
rgb = np.asarray(Image.open(src).convert("RGB"), float)
k = rgb[0, 0] if key == "corner" else np.array([int(key[i:i + 2], 16) for i in (0, 2, 4)], float)
d = np.linalg.norm(rgb - k, axis=2)
soft = np.clip((d - 40) / 60, 0, 1)                # 40/60: untested starting values
if len(sys.argv) > 4:                              # "border": key only bg touching the edge (white bg keeps sclera)
    lab, _ = ndimage.label(d < 100)
    edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    soft = np.where(np.isin(lab, edge[edge > 0]), soft, 1.0)
Image.fromarray(np.dstack([rgb, soft * 255]).astype(np.uint8), "RGBA").save(dst)
```
```bash
cd /Users/mac/Movies/L2D
W=/Users/mac/Movies/L2D/work/p2l_mitsa_3view; SK=/Users/mac/.agents/skills/live2d-from-image
key() { uv run --no-project --no-config --no-build --python 3.12 --with pillow==13.0.0 --with numpy==2.5.5 --with scipy==1.18.1 python -I "$W/key.py" "$@"; }
key "$W/source.png" "$W/source_rgba.png" corner border       # look source must be transparent RGBA (NB3 §1 step 1)
mkdir -p "$W/nb3_raw"; for f in "$W"/gemini/*.png; do key "$f" "$W/nb3_raw/$(basename "$f")" 0000FF; done
pnpm --dir "$SK" l2d nb3-sheet "$W/nb3_raw" -o "$W/sheet"   # NB3 §1 step 4 → contact_sheet.png, parts_map.template.json
```
Check `source_rgba.png` and every keyed part on white, dark and a contrasting colour (NBW §"Register" 4; SKILL Step 1.2). Then write `$W/parts_map.json`. Start from `sheet/parts_map.template.json`: its inputs are keyed by PNG file name (NB3 §3), and its default `looks.default.source` is `source.png` (nb3_parts.py template). Change that source to `source_rgba.png`. Look sources are relative to the map file (NB3 §3). Put the parts in §1 order:
```json
{ "format": "l2d-nb3-parts", "version": 1, "name": "mitsa", "canvas": "front",
  "looks": { "front": { "source": "source_rgba.png", "switch_id": 0 } },
  "parts": [
    { "input": "hair_back.png", "id": "hair_back", "group": "head/hair", "tags": ["hair", "back"] },
    { "input": "jacket_back.png", "id": "jacket_back", "group": "body", "tags": ["top"] },
    { "input": "body.png", "id": "body", "group": "body", "tags": ["body"] },
    { "input": "jacket.png", "id": "jacket", "group": "body", "tags": ["top"] },
    { "input": "face.png", "id": "face", "group": "head/face", "tags": ["face"] },
    { "input": "blush.png", "id": "blush", "group": "head/face", "tags": ["face", "detail"], "reproject": false },
    { "input": "mouth_closed.png", "id": "mouth_closed", "group": "head/face", "tags": ["mouth", "closed"], "layout": false },
    { "input": "mouth_open.png", "id": "mouth_open", "group": "head/face", "tags": ["mouth", "open"], "check": false, "reproject": false },
    { "input": "eye_white.png", "id": "eye_white", "group": "head/eyes", "tags": ["eye", "white"], "split": "lr" },
    { "input": "eye_iris.png", "id": "eye_iris", "group": "head/eyes", "tags": ["eye", "iris"], "split": "lr" },
    { "input": "eye_lash.png", "id": "eye_lash", "group": "head/eyes", "tags": ["eye", "lash", "upper"], "split": "lr" },
    { "input": "eye_closed.png", "id": "eye_closed", "group": "head/eyes", "tags": ["eye", "closed"], "split": "lr", "check": false, "reproject": false },
    { "input": "brows.png", "id": "brows", "group": "head/eyes", "tags": ["brow"], "split": "lr" },
    { "input": "hair_side.png", "id": "hair_side", "group": "head/hair", "tags": ["hair", "front"] },
    { "input": "hair_front.png", "id": "hair_front", "group": "head/hair", "tags": ["hair", "front"] },
    { "input": "hat_crown.png", "id": "hat_crown", "group": "head/hat", "tags": ["object"] },
    { "input": "hat_brim.png", "id": "hat_brim", "group": "head/hat", "tags": ["object"] },
    { "input": "hat_bow.png", "id": "hat_bow", "group": "head/hat", "tags": ["object"] } ] }
```
Drop the rows for skipped parts. If the open mouth lands off-centre, give it `"register": {"anchors": {"part": [[x,y],[x,y]], "source": [[x,y],[x,y]]}}`, using the two mouth corners read off the contact sheet (NB3 §3).
```bash
pnpm --dir "$SK" l2d nb3-import "$W/nb3_raw" --map "$W/parts_map.json" -o "$W/layout"   # NB3 §4; exit 0 ok, 1 checks failed, 2 bad map/input
python3 -c "import json,sys;r=json.load(open(sys.argv[1]));print(r['ok'],r['failures'],r['flags'],r['warnings'],r['looks']);[print(k,v['registration']['method'],v['visible_fraction'],v['match_before'],v['flags']) for k,v in r['parts'].items()]" "$W/layout/import_report.json"
```
Report fields (`ok`, `failures`, `looks.<name>.iou`, `parts.<id>.registration.method`, `visible_fraction`, `match_before`, `flags`) are read from nb3_parts.py. The meanings and thresholds come from NB3 §4:
- **Reject the set** if look alpha IoU < 0.98 (`--min-look-iou`). A part is missing or misplaced. The red areas in `qa/look_front.png` (source | composite | difference) show where.
- **Reject a part** if `match_before` < 0.80 (`--min-part-match`). NB3 redrew it: regenerate it with the same prompt; for eyes, recheck the no-pupil wording.
- `registration.method: "resize"` + `reason`: the ECC refine was rejected. A refine is kept only for a gain of ≥ +0.5 points, scale within ±3%, rotation/shear < 1°, and a move < 2% of the canvas. Fine when the match is high; otherwise add anchors.
- `tiny-visible` (< 1% visible; expected for brows, hair_back): review the hidden drawing in `qa/parts_sheet.png`. `opaque-rect`: regenerate with "nothing around it". `unused-input`: map it or ignore it. Warning `crosses the face midline`: remove that `split`.
- Colour match: a per-channel gain held to 0.8–1.25, skipped under 2,000 visible pixels.
- Silhouette IoU misses duplicated interiors. Hide each foreground part and look for doubled strokes, e.g. the bow inside `hat_crown` or bang strands inside `hair_side` (NB3 §4 end; NBW §"Inspect the split"; SA `overlap.png`).

## 4. Rig: run-p2l
```bash
pnpm --dir "$SK" l2d run-p2l --layout "$W/layout/layout.json" --out "$W/out_v1" --name mitsa \
  --p2l-dir /Applications/PSD2Live.app --app-version 3.14.0 --post-rig "$W/post_rig.json"
```
`--p2l-dir` with a macOS bundle and the rule "set `--app-version` to the installed release; omit optional JSONs until they exist" are from SKILL Step 2 / MCP §1. Use a fresh `--out` per iteration (SA intro). Gate: `export_report.json` must have `moc3_validation.ok` and `vts_validation.ok` true, zero `export_losses.total_dropped`, and no `physics_unmatched_outputs`. Avoid `--allow-export-losses` (SKILL Step 2; SA §"Export and inspect"). Review `poses_full.png` and `poses_face*.png` for blink, mouth at OpenY 0/1 with no double lines, and a hat that wraps without backward stretch (SKILL Step 3.1). Scrub MouthOpenY 0–0.16 and blink frames for ghosts (SKILL Step 3.3). Run `node "$SK/scripts/verify_web.mjs" --dir "$W/out_v1/export_web" --json` (SKILL Step 3.2).

**Pass 1 post_rig.json** (Method A disables `mouth.outline`, RP §4. A closed-eye layer goes with `eye.see-through`/`brow.see-through` disabled, RP §3. `vts_tracking` comes from SA §"VTube Studio inputs"; `web_ui` from SKILL Step 3):
```json
{ "disable_modifiers": ["eye.see-through", "brow.see-through", "mouth.outline"],
  "vts_tracking": true, "web_ui": { "title": "mitsa", "sliders": true, "camera": true } }
```
**Pass 2** (into `out_v2`). Read the head container's exact name in `out_v1/overview.json`. Deformer names follow the JVM locale, e.g. `頭部コンテナ` (MCP §"Target reference prefixes", §"Authoring Pitfalls"). Then add these keys:
- `"hair"` to `disable_modifiers`, plus short-ID replacement chains: disabling it needs every chain replaced (SA §"Export and inspect"; RP §6.2). Copy EX `post_rig.json` `author_axes` + `physics_modifiers` and rename the targets: `ParamFringeX` → `layer:hair_front`, `layer:hair_side` (±0.01); `ParamPonytailX` → `layer:hair_back` (use ~±0.008, n/s); `ParamRibbonX` → `layer:hat_bow`. Keep EX's segment values; `layer_ids` must be non-empty (MCP §ordering 14).
- `"bind_to_deformer": [{ "deformer_name": "<head container from overview.json>", "layer_ids": ["hat_crown", "hat_brim", "hat_bow"], "space": "canvas" }]`. The intent is in RP §5.2 / MCP §ordering 5. The key shape is n/s in references; it is read from scripts/live2d_pipeline.py `bind_to_deformer`.
- Optional 3D cap parallax (`ParamHdYaw`/`ParamHdPitch` author_axes + `PhysicsHdYaw` angle input): only if pass 2 still looks like a flat sticker (RP §5.3–4, MCP §author_axes example).

**expressions.json:** none needed first pass. For later, a Smile can be copied from EX `expressions.json` `exp_smile` (schema: MCP §expressions.json).

## 5. Pitfalls for this character (chibi, tilted cap, tie)
1. Cap bound to `DeformHairFrontFollow` stretches its far edge like a backward sticker. `author_axis` on `ParamAngleX/Y` is silently ignored; use `ParamHdYaw`/`ParamHdPitch` driven by physics (RP §5).
2. A recipe's deformer names break on a machine with another JVM locale. Read `overview.json` (MCP §"Authoring Pitfalls").
3. Without underfill behind the brim, Z parallax opens a gap (RP §5.1).
4. Re-projection copies whatever the source shows. A part missing from the map (buckle strap, smiley tie face, ears) lands on the part below it (NB3 §4 end).
5. Long bangs cross the face midline. Never `split` hair_front; `split:"lr"` is for eyes and brows only (NB3 §4 table).
6. NB3 adds pupils and redraws lids unless told not to. Paste the eye-kit text verbatim (NB3 §2).
7. Blush needs `reproject:false`, or it is applied twice (NB3 §3).
8. Method A: the closed mouth needs `layout:false`, or the face keeps a re-projected closed mouth under the open one (NB3 §3).
9. Built-in `hair`/`swing_put` physics IDs over 64 bytes disconnect in `.moc3` (`IdTruncated`, measured on 3.8.4; on 3.14.0: n/s). Use short-ID axes + physics (MCP §"Known … issue"; RP §6.2).
10. Asymmetric cap tilt and bow side: anchor them to the side in the source; generated views may mirror them (NBW §"Hair structure").
11. Keep at most three directly bound axes per object (MCP §"Authoring Pitfalls").
12. Big chibi head: start from RP §8 angle clamps (X ±25, Y ±18, Z ±15). Chibi-specific ranges: n/s.
