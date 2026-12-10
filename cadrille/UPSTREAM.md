# Upstream

Vendored copy of https://github.com/col14m/cadrille at commit d72acc6 ("Update README.md").
Upstream files are unchanged. Added by us:

- `environment.yml` - conda env for running cadrille (torch, transformers, open3d)
- `run_one.py`   - run cadrille (image mode, CPU) on one mesh; inputs rendered with open3d like `dataset.py`
- `batch_eval.py` - generate on several dev meshes (`gen`) and score IoU / Chamfer / invalid (`score`) with the paper's protocol
- `eval_fusion360.py` - generate + score on the Fusion360 test parts -> `results/fusion360_test.md`, `work_dirs/f360_*`
- `eval_realcad.py` - the same on the RealCAD photos -> `results/realcad_<split>.md`
- `eval_depth_pc.py` - point-cloud input from depth renders -> `results/fusion360_dev_depth_pc.md`
- `score_realcad_cd.py` - re-score RealCAD outputs with the RealCAD paper's Chamfer -> `work_dirs/<tag>/scores_realcad_cd.json`
- `results/` - our evaluation tables

`work_dirs/f360_rl_{dev,test}` and `results/fusion360_test_gt/` are on Hugging Face (`data/download.py --only cadrille`).

Weights are not tracked: download `maksimko123/cadrille` and `maksimko123/cadrille-rl` from Hugging Face into
`cadrille/checkpoints/cadrille` and `cadrille/checkpoints/cadrille-rl`.

On Windows set `KMP_DUPLICATE_LIB_OK=TRUE` (torch and OpenBLAS both ship an OpenMP runtime).
