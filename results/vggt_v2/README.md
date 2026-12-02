# VGGT re-run on the current SAM masks (2026-12-02)

The original VGGT run (2026-11-19) used the first SAM pass, which found nothing in views 1/3/4 of 00103629 and 1/3 of
00101787; those photos were left out of VGGT's input. The masks were redone on 2026-11-26 (fallback prompts, holes
kept), and VGGT's old depth was only re-masked. This re-run feeds VGGT all 200 photos cut out by the current masks.

- inputs: `data/prep_realcad_recon_inputs.py --split test50 --out out/realcad_recon_in_v2.zip` (crops:
  `data/realcad/test50_v2/vggt_crops.json`); `data/recon_realcad.ipynb` on Kaggle (T4, VGGT-1B, 136 s for 50 parts)
- output: `out/realcad_recon_out.zip` -> `data/convert_realcad_vggt.py --zip out/realcad_recon_out.zip --split
  test50_v2 --crops out/realcad_recon_in_v2.crops.json` -> split `data/realcad/test50_v2` (test50 left untouched)
- camera classes vs GT-fit (`compare_cams.py` -> `compare_cams.md`): old 15 good / 15 aliased / 19 wrong / 1 single
  view; new 15 / 16 / 19 / 0. 00103629 now has 4 views but they are wrong (169 deg); 00091649 wrong -> aliased;
  00101787 stays good with 4 views. Otherwise the same classes.
