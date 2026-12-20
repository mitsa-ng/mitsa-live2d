"""run-p2l with a longer PSD2Live start-up wait: under heavy machine load the JVM needs more than the stock 60 s.

Usage: l2d-style uv python -I run_p2l.py <live2d_pipeline args...>
"""
import sys

SCRIPTS = "/Users/mac/Movies/L2D/work/p2l_sankaku_v5_noteeth/scripts"   # local copy that can start PSD2Live on this Mac
sys.path.insert(0, SCRIPTS)
import live2d_pipeline as lp

assert lp.wait_for_mcp.__defaults__ == (60.0,), lp.wait_for_mcp.__defaults__
lp.wait_for_mcp.__defaults__ = (600.0,)
sys.exit(lp.main())
