# Old vs new judge on the synthetic main run's decisions

Old vs new judge on the synthetic main run's own decisions (teammate's 2026-11-27_abl_main + _part2,
36 Fusion 360 test parts, Hugging Face CSC2529/iterative-image-to-cad-runs).

That run was decided by the old judge (geo gate: outline IoU + capped depth error at the exact rendered cameras,
view weights on). For every logged (current program, edit) pair we score:
  old (ran)      : the run's own keep/reject
  old (replayed) : geo_accept on the stored renders, as a check that the replay matches the run
  box, outline, box + k x outline : camfree.depthbox_score, and the outline = mean mask IoU at the TRUE cameras
                   (no pose search; on photos the new judge fits the poses with sil_face_score). New judge: box + 2 x outline
  keep nothing   : the one-shot (cadrille) baseline
True answer: the logged 3D IoU vs the GT (iou3d; synthetic targets share the GT's frame) rises by more than TIE.


143 judged edits in 33 parts (left out, no 3D IoU logged: 22624_7af10d7d_0008, 23093_e3cd7cbe_0000, 24425_0dc4b306_0000), 79 decisive (3D IoU moves by more than 0.02): 34 better, 45 worse.

| judge | calls right | better edits kept | worse edits rejected | kept overall |
|---|---|---|---|---|
| keep nothing (one-shot) | 45/79 (57.0%) | 0/34 | 45/45 | 0/143 |
| old judge, as it ran (outline + depth, exact cameras) | 71/79 (89.9%) | 27/34 | 44/45 | 52/143 |
| old judge, replayed | 71/79 (89.9%) | 27/34 | 44/45 | 52/143 |
| box only | 43/79 (54.4%) | 13/34 | 30/45 | 49/143 |
| outline only | 72/79 (91.1%) | 28/34 | 44/45 | 60/143 |
| box + 0.5 × outline | 61/79 (77.2%) | 25/34 | 36/45 | 68/143 |
| box + 1 × outline | 64/79 (81.0%) | 26/34 | 38/45 | 67/143 |
| box + 2 × outline (new judge) | 69/79 (87.3%) | 28/34 | 41/45 | 65/143 |
| box + 3 × outline | 72/79 (91.1%) | 29/34 | 43/45 | 64/143 |
| box + 5 × outline | 71/79 (89.9%) | 28/34 | 43/45 | 63/143 |

Replay matches the run's own decision on 143/143 edits.

## Reading

- With exact cameras the old judge is right 90% of the time (vs 59% on the RealCAD photos with estimated cameras).
- The new judge (box + 2 × outline, outline at the true cameras) is right 87%: 2 more better edits kept, 3 more
  worse edits kept. The box term costs accuracy here. Box alone (54%) is below keeping nothing (57%). The cadrille
  programs already have nearly the right proportions, so box changes are mostly noise.
- On photos it is the other way round (`results/boxsil`): outline + depth at estimated cameras is right 59%, and box
  + 2 × outline at fitted poses is right 77%. The box judge helps when the cameras are unreliable, not when they are
  exact.
- Not tested here: the new judge with its own pose search (sil_face_score), as on photos. That replay was stopped
  (about 20 s per program).
