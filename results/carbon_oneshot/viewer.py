"""Interactive 3D page (viewer.html) of the Carbon one-shot run's programs, each aligned to the GT (the same
similarity alignment aln uses) and drawn over a ghost of the GT."""
import base64, json, os, sys
from pathlib import Path
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import trimesh  # noqa: E402
import camfit_rescore as cr  # noqa: E402
rce = cr.rce

R = ROOT / "runs"
extra = Path(__file__).parents[1] / "carbon_plain/runs"          # images-only one-shots
ITEMS = {}
for run in sorted(R.glob("2026-12-0*_carbon_oneshot_part*")):    # first-run inputs: round 0 (+ edit rounds)
    for part in sorted((run / "parts").iterdir()):
        if not (part / "init/solid.stl").exists():
            continue
        ITEMS.setdefault(part.name, []).append(("first-run inputs, one-shot", part / "init"))
        ITEMS[part.name] += [(f"round {d.name[6:8].lstrip('0')} ({d.name[9:]})", d)
                             for d in sorted((part / "geo").glob("round_*")) if (d / "solid.stl").exists()]
for d in sorted(extra.iterdir()):
    if (d / "solid.stl").exists():
        ITEMS.setdefault(d.name, []).insert(0, ("photos only, one-shot", d))
OUT = "viewer.html"
if os.environ.get("ONLY_PLAIN"):     # just the photos-only programs (faster), into viewer_plain.html
    ITEMS = {k: [t for t in v if t[0].startswith("photos")] for k, v in ITEMS.items()}
    ITEMS = {k: v for k, v in ITEMS.items() if v}
    OUT = "viewer_plain.html"


def b64(m):
    return base64.b64encode(m.export(file_type="stl")).decode()


parts = []
for pid, items in ITEMS.items():
    g = rce.gt_cad(pid, rce.RC / "test50")
    tiles = []
    for label, d in items:
        m = trimesh.load(d / "solid.stl", force="mesh")
        a = cr.true_aln(m, pid, d / "solid.step")
        if m.is_watertight:
            M, _ = rce.align(m, g)
            m = m.copy(); m.apply_transform(M)
        tiles.append({"label": f"{label}: aln {a:.3f}", "stl": b64(m)})
    parts.append({"part": pid, "gt": b64(g), "tiles": tiles})
    print(pid, [t["label"] for t in tiles])

html = (Path(__file__).parent / "viewer_template.html").read_text(encoding="utf-8")
(Path(__file__).parent / OUT).write_text(html.replace("__DATA__", json.dumps(parts)), encoding="utf-8")
