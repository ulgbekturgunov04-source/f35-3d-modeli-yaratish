"""Folders used by the scripts, relative to the repository."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
PROJECT=os.environ.get("F35_OUT") or os.path.join(ROOT,"project")      # the model's own files; F35_OUT writes them elsewhere
VIEWER=os.path.join(ROOT,"viewer")        # picture renderer
OUT_DIR=os.path.join(ROOT,"out")          # pictures and scratch, not in git
REFS=os.path.join(ROOT,"reference","photos")  # reference pictures, not in git
os.makedirs(OUT_DIR,exist_ok=True)
