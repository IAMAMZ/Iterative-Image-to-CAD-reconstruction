# Depth sizes: which variant matches the TRUE shapes' proportions?

Why do the camera-free depth sizes read thin plates too thin? Variants of depth_box.target_sizes, scored by how well the TRUE shape's proportions match them (box IoU with the GT CAD's sorted sizes; 1 = the judge's target is the truth). Same inputs as the judge: realcad_test50_v2_pc targets (512 crops, internal/depth.npz).

GT box score: box IoU of the GT CAD's sorted sizes with the depth sizes (best uniform scale). Thickness: median of depth thickness / true thickness (1 = unbiased).

| erode px | trim % | per-view combine | parts | mean GT box score | median | parts < 0.8 | parts < 0.7 | thickness read as |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | median | 50 | 0.893 | 0.918 | 7 | 2 | x1.01 |
| 3 | 0 | median | 50 | 0.890 | 0.908 | 6 | 1 | x0.97 |
| 2 | 0 | median | 50 | 0.890 | 0.897 | 5 | 2 | x1.00 |
| 0 | 0 | median | 50 | 0.885 | 0.920 | 9 | 3 | x1.02 |
| 3 | 0 | mean | 50 | 0.878 | 0.898 | 9 | 3 | x0.98 |
| 1 | 0 | mean | 50 | 0.878 | 0.906 | 9 | 3 | x1.00 |
| 0 | 0 | mean | 50 | 0.871 | 0.912 | 9 | 4 | x1.04 |
| 2 | 0 | mean | 50 | 0.869 | 0.890 | 9 | 4 | x1.00 |
| 0 | 1 | median | 50 | 0.868 | 0.886 | 12 | 2 | x0.97 |
| 1 | 1 | median | 50 | 0.866 | 0.881 | 9 | 3 | x0.94 |
| 3 | 0 | max | 50 | 0.864 | 0.907 | 11 | 5 | x1.03 |
| 0 | 1 | mean | 50 | 0.858 | 0.881 | 14 | 2 | x0.98 |
| 1 | 1 | mean | 50 | 0.854 | 0.877 | 12 | 2 | x0.97 |
| 2 | 1 | median | 50 | 0.845 | 0.872 | 16 | 4 | x0.91 |
| 2 | 1 | mean | 50 | 0.843 | 0.872 | 14 | 5 | x0.94 |
| 1 | 0 | max | 50 | 0.842 | 0.902 | 14 | 6 | x1.07 |
| 2 | 1 | max | 50 | 0.840 | 0.858 | 12 | 6 | x0.99 |
| 3 | 1 | mean | 50 | 0.838 | 0.878 | 17 | 7 | x0.92 |
| 2 | 0 | max | 50 | 0.835 | 0.901 | 13 | 8 | x1.05 |
| 1 | 1 | max | 50 | 0.834 | 0.856 | 14 | 7 | x1.02 |
| 0 | 2 | median | 50 | 0.834 | 0.855 | 14 | 6 | x0.92 |
| 3 | 1 | median | 50 | 0.833 | 0.878 | 18 | 6 | x0.91 |
| 0 | 1 | max | 50 | 0.832 | 0.865 | 14 | 8 | x1.04 |
| 3 | 1 | max | 50 | 0.832 | 0.854 | 13 | 8 | x1.00 |
| 0 | 0 | max | 50 | 0.831 | 0.886 | 18 | 7 | x1.11 |
| 0 | 2 | mean | 50 | 0.827 | 0.847 | 15 | 7 | x0.94 |
| 3 | 2 | max | 50 | 0.819 | 0.830 | 15 | 8 | x0.97 |
| 1 | 2 | median | 50 | 0.817 | 0.840 | 18 | 10 | x0.92 |
| 1 | 2 | mean | 50 | 0.813 | 0.844 | 19 | 11 | x0.95 |
| 1 | 2 | max | 50 | 0.812 | 0.829 | 15 | 8 | x1.03 |
| 2 | 2 | max | 50 | 0.811 | 0.821 | 17 | 7 | x1.00 |
| 0 | 2 | max | 50 | 0.808 | 0.830 | 18 | 12 | x1.04 |
| 3 | 2 | mean | 50 | 0.808 | 0.845 | 18 | 12 | x0.90 |
| 2 | 2 | mean | 50 | 0.804 | 0.841 | 19 | 12 | x0.91 |
| 2 | 2 | median | 50 | 0.801 | 0.835 | 20 | 13 | x0.88 |
| 3 | 2 | median (judge today) | 50 | 0.799 | 0.832 | 21 | 13 | x0.87 |
