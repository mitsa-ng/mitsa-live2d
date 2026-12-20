STATUS: ISSUES

The headless rig and export run works today, but only with the LOCAL pipeline copy. The skill's own copy cannot start PSD2Live on this Mac.

## Command that worked (retry 1, run from /Users/mac/Movies/L2D), wall time 214 s (export_report elapsed_total_s = 201.97)

```sh
cd /Users/mac/Movies/L2D
L2D_PY="/Users/mac/Movies/L2D/work/p2l_sankaku_v5_noteeth/scripts/live2d_pipeline.py"
l2d() { uv run --no-project --no-config --no-build --exclude-newer P7D --python 3.12 --with pillow==13.0.0 --with numpy==2.5.5 --with opencv-python-headless==5.1.0.95 --with scipy==1.18.1 --with psd-tools==1.27.0 --with attrs==26.1.0 python -I "$L2D_PY" "$@"; }
l2d run-p2l --layout /Users/mac/Movies/L2D/work/p2l_sankaku_v5_noteeth/layout_out/layout.json --out /Users/mac/Movies/L2D/work/p2l_mitsa_3view/_smoke/out --name smoke --p2l-dir /Applications/PSD2Live.app --app-version 3.14.0
```

uv (0.13.9) resolved every pinned package. I did not need the `python3 -I` fallback. The log is in `_smoke/run2.log`.

## Step 1: script diff

- `nb3_parts.py`: IDENTICAL to the skill's copy.
- `live2d_pipeline.py`: DIFFERENT (194 changed lines). Compared with the skill's copy, the local copy:
  - tries `/opt/homebrew/opt/openjdk@25/bin/java` and `/opt/homebrew/opt/openjdk/bin/java` before PSD2Live's bundled runtime;
  - adds the JVM flags `-Duser.home=/tmp/p2l_home` and `-Djava.util.prefs.PreferencesFactory=MemPrefsFactory`, and puts `/tmp/p2l_prefs_cls` on the classpath;
  - raises the MCP readiness timeout from 30 s to 60 s;
  - makes the scipy import and the nb3 subcommand loading optional, so an ImportError is tolerated;
  - adds post-rig recipe features: `create_parameters`, `custom_motions` and early `author_axes` (before modifiers), `canvas_rotations` (keyform_apply moved after them), `wave_arm` (through a local `rig_wave` module), and `author_axis` failures turned into warnings instead of errors;
  - adds web UI toggles: `oscillate` (eased 0.4 s travel plus a sine-driven parameter) and `default_on`.

## Step 3: export_report.json (_smoke/out/export_report.json)

- `moc3_validation.ok` = true, issues = []
- `vts_validation.ok` = true, issues = [], warnings = [], physics_unmatched_outputs = []
- `export_losses`: total_dropped = 0, deformer_id_warnings = 0, total_approximated = 66. By target: moc3 32 approximated, vtube-studio 33, web 0, gif 1. dropped_items is empty for every target.
- `exports`: moc3, vtube-studio, web and gif are all ok = true. requested_app_version = 3.14.0, compiler = 3.14.0.
- Output files: smoke.psd2live, export_moc3/, export_vtube-studio/, export_web/, export_gif/, poses_full.png, poses_face.png, overview.json.

## Problems I can prove

1. **The skill's copy fails to start PSD2Live (run 1, log in `_smoke/run1.log`).** Same command with `L2D_PY=/Users/mac/.agents/skills/live2d-from-image/scripts/live2d_pipeline.py`. It failed after 192 s:
   `MCPExitedEarly: PSD2Live MCP exited early with code -9`
   `_mcp_stderr.log` and `_mcp_stdout.log` were empty, and all 3 automatic port attempts died the same way.
   Root cause: the skill always prefers the bundled `Contents/runtime/.../bin/java`, and macOS kills that binary on launch.
   `/Applications/PSD2Live.app/Contents/runtime/Contents/Home/bin/java -version` returns rc=137 with no output. Homebrew openjdk 25.0.5.1 runs normally.
2. **PSD2Live.app's code signature is broken.** `codesign -vvv /Applications/PSD2Live.app` reports:
   `a sealed resource is missing or invalid` / `file added: .../Contents/app/resources/__pycache__/mcp_proxy.cpython-313.pyc` / `file added: .../mcp_proxy.cpython-312.pyc`
   The files are dated Dec 15 and Dec 16, so an earlier session created them, not this one. The runtime sub-bundle on its own checks as valid. I believe the broken outer seal is why the bundled java gets SIGKILLed, but I have not proven that link. I did not delete the files, because they are outside `_smoke`.
3. **The working path depends on files that live outside the skill.** It needs `/tmp/p2l_prefs_cls/MemPrefsFactory.class` (dated Dec 16) and uses `/tmp/p2l_home` as the JVM's home folder. Both are in /tmp, so a reboot or cleanup removes them. What happens to this command when they are missing is untested.
4. **Side effect outside `_smoke`:** the working run used `-Duser.home=/tmp/p2l_home`, so PSD2Live may have written its home and prefs state under `/tmp/p2l_home`. I did not check what changed there. I wrote nothing else outside `_smoke/`.
5. Not a blocker: `_mcp_stderr.log` contains a Java warning that `java.lang.foreign.SymbolLookup` restricted methods "will be blocked in a future release unless native access is enabled". It could break with a future JDK.
