#!/usr/bin/env python3
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common, primitives
import matplotlib.pyplot as plt
from pathlib import Path
mod_path = sys.argv[1]; out = Path("/tmp/kepu-preview"); out.mkdir(exist_ok=True)
orig = common.save_svg
def patched(fig, cid, slug, output_dir=None):
    p = orig(fig, cid, slug, out)
    fig.savefig(out / (slug + ".png"), dpi=70, bbox_inches="tight")
    return p
common.save_svg = patched; primitives.save_svg = patched
spec = importlib.util.spec_from_file_location("m", mod_path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.build()
print("preview ok")
