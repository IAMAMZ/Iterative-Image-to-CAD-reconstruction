"""Which parts would refine.py --handover judge hand to the VLM judge? (no Gemini; GT-free rule)
Rule (refine.py): no view weight >= geo_check.TRUSTED (0.5); weights = view_weights.py (cross-view
mask + depth consistency of the target), computed fresh (no cache) for each target set."""
import os, sys
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from view_weights import view_weights  # noqa: E402
from geo_check import TRUSTED  # noqa: E402

T = ROOT / "data" / "generated" / "targets"
sets = {"VGGT cameras (realcad_test50)": "realcad_test50", "picked cameras (realcad_test50_pc)": "realcad_test50_pc",
        "GT-fit cameras + GT depth (realcad_test50_gt)": "realcad_test50_gt"}
parts = (ROOT / "results" / "gtfree_pc" / "parts8.txt").read_text().split()
L = ["| part | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
n = {s: 0 for s in sets}
for p in parts:
    cells = []
    for s, d in sets.items():
        w = view_weights(T / d / p, cache=False)
        hand = not any(x >= TRUSTED for x in w.values())
        n[s] += hand
        cells.append(("**judge** " if hand else "geo ") + " ".join(f"{x:.2f}" for x in w.values()))
    L.append(f"| {p} | " + " | ".join(cells) + " |")
L.append("| **to the judge** | " + " | ".join(f"{n[s]}/{len(parts)}" for s in sets) + " |")
print("\n".join(L))
