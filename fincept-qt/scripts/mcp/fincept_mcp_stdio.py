#!/usr/bin/env python3
"""Research build: the 4.5.1 location of the stdio bridge.

Claude Desktop and Codex configs written before 4.5.2 run
<app>/Contents/Resources/scripts/mcp/fincept_mcp_stdio.py. 4.5.2 moved the
bridge to scripts/fincept_mcp/. This file runs that bridge with the same
arguments, so those configs keep working without being edited.

This folder has no __init__.py on purpose: a namespace portion never shadows an
installed `mcp` package.
"""
import os
import runpy
import sys

sys.dont_write_bytecode = True  # never leave a __pycache__ inside the app bundle

_HERE = os.path.dirname(os.path.abspath(__file__))
_BRIDGE_DIR = os.path.join(os.path.dirname(_HERE), "fincept_mcp")
_BRIDGE = os.path.join(_BRIDGE_DIR, "fincept_mcp_stdio.py")

if __name__ == "__main__":
    sys.path.insert(0, _BRIDGE_DIR)
    sys.argv[0] = _BRIDGE
    runpy.run_path(_BRIDGE, run_name="__main__")
