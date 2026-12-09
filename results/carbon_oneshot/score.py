"""aln (3D IoU after similarity alignment to the GT, camfit_rescore.true_aln) of every program in the
Carbon one-shot + 5 edits runs (runs/*_carbon_oneshot_part*)."""
import os, sys
from pathlib import Path
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import trimesh  # noqa: E402
import camfit_rescore as cr  # noqa: E402

for run in sorted(ROOT.glob("runs/*_carbon_oneshot_part*")):
    for part in sorted((run / "parts").iterdir()):
        for stl in [part / "init" / "solid.stl"] + sorted((part / "geo").glob("round_*/solid.stl")):
            try:
                v = cr.true_aln(trimesh.load(stl, force="mesh"), part.name, Path(stl).with_name("solid.step"))
            except Exception as e:  # noqa: BLE001
                v = f"err {type(e).__name__}"
            print(part.name, stl.parent.name, v if isinstance(v, str) else f"{v:.3f}", flush=True)
