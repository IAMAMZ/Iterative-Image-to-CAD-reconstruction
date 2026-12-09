"""Plain one-shot: the model sees ONLY the 4 photos (no camera poses, masks, depth or size) and writes one CadQuery
program; built and scored by aln (3D IoU after similarity alignment to the GT; analysis only).
usage: oneshot.py MODEL PART [PART ...]   (one call per part, no retries of billed calls; parts run one by one and
the rest are skipped once a call is cut off or times out)"""
import json, os, subprocess, sys, time
from pathlib import Path
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "data"))
import vlm  # noqa: E402

TARGETS = ROOT / "data/generated/targets/realcad_test50_v2_pc"
OUT = Path(__file__).parent / "runs"
SYSTEM = """You are a CAD engineer. You write CadQuery (Python) programs that rebuild a mechanical part from photos of it.

Rules for the program:
- Start with `import cadquery as cq` (you may also `import math`; nothing else).
- Assign the final single solid to a variable named `result`.
- Reply with exactly one ```python code block containing the whole program."""
USER = ("These are 4 photos of the same mechanical part, taken from different sides. "
        "Write a CadQuery program that rebuilds it.")


def main():
    model, parts = sys.argv[1], sys.argv[2:]
    backend = os.environ.get("ONESHOT_BACKEND", "vertex")
    for pid in parts:
        d = OUT / pid
        d.mkdir(parents=True, exist_ok=True)
        imgs = [(TARGETS / pid / "renders" / f"v{i}.png").read_bytes() for i in range(1, 5)]
        msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": USER, "images": imgs}]
        print(f"{time.strftime('%H:%M:%S')} {pid}: asking {model}", flush=True)
        try:
            text, st = vlm.chat(msgs, model=model, backend=backend, deadline=1800)
        except Exception as e:  # noqa: BLE001
            print(f"{pid}: call failed: {type(e).__name__}: {str(e)[:300]}", flush=True)
            if "429" not in str(e):
                print("STOP: failed without an answer; skipping the remaining parts", flush=True)
                return
            continue
        (d / "reply.md").write_text(text, encoding="utf-8")
        (d / "stats.json").write_text(json.dumps(st, indent=2))
        print(f"{pid}: {st.get('seconds')} s, in {st.get('prompt_tokens')}, out {st.get('output_tokens')} tok, "
              f"finish {st.get('finish_reason')}", flush=True)
        src = vlm.extract_code(text)
        if src is None:
            print(f"{pid}: no code in the reply" + ("" if text.strip() else
                  "\nSTOP: no answer (cut off); skipping the remaining parts"), flush=True)
            if not text.strip():
                return
            continue
        (d / "program.py").write_text(src, encoding="utf-8")
        bad = vlm.check_code(src)
        if bad:
            print(f"{pid}: program rejected: {bad}", flush=True)
            continue
        p = subprocess.run([sys.executable, str(ROOT / "generate_solid.py"), str(d / "program.py"), "--out", str(d)],
                           cwd=ROOT, capture_output=True, text=True, timeout=300)
        if not (d / "solid.stl").exists():
            print(f"{pid}: build failed: {(p.stderr or p.stdout)[-500:]}", flush=True)
            continue
        import trimesh
        import camfit_rescore as cr
        a = cr.true_aln(trimesh.load(d / "solid.stl", force="mesh"), pid, d / "solid.step")
        (d / "score.json").write_text(json.dumps({"aln": a}))
        print(f"{pid}: aln {a:.3f}", flush=True)


if __name__ == "__main__":
    main()
