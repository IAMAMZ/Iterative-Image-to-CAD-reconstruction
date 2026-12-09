# Camera-free mask fit: offline test (no Gemini)

Every saved program (Gemini's init and each raw edit) of the three 8-part runs, fitted two ways: the camera mask fit the run did (`mask_fit.py`, through the target's cameras; saved in the run) and the camera-free fit (`data/freefit.py`: proportions only, each view posed freely). Score: true 3D IoU after a similarity alignment to the GT CAD (`aln`; ignores overall size and position, so proportions are what count).

| cameras | programs | n | raw | camera fit | camera-free fit | free vs camera W/T/L | free vs raw W/T/L |
|---|---|---|---|---|---|---|---|
| VGGT cameras | init (Gemini one-shot) | 8 | 0.584 | 0.455 | **0.580** | 6/2/0 | 0/7/1 |
| VGGT cameras | edits | 38 | 0.570 | 0.521 | **0.568** | 17/11/10 | 0/36/2 |
| picked cameras | init (Gemini one-shot) | 8 | 0.584 | 0.517 | **0.579** | 3/1/4 | 0/7/1 |
| picked cameras | edits | 45 | 0.564 | 0.553 | **0.570** | 16/14/15 | 4/41/0 |
| GT-fit cameras | init (Gemini one-shot) | 8 | 0.636 | 0.724 | **0.638** | 2/3/3 | 0/8/0 |
| GT-fit cameras | edits | 27 | 0.740 | 0.775 | **0.747** | 4/13/10 | 3/24/0 |

W/T/L: wins / ties (within 0.02) / losses. The camera fit column is the saved fitted program even when the run did not use it (its gate rejected the fit).

| cameras | part | program | raw | camera fit | camera-free | factors |
|---|---|---|---|---|---|---|
| GT-fit cameras | 00015400 | init | 0.180 | 0.6765 | 0.180 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_01_kept | 0.652 | 0.7026 | 0.652 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_02_kept | 0.751 | 0.7558 | 0.751 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_03_kept | 0.844 | 0.8822 | 0.844 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_04_rejected | 0.828 | 0.8325 | 0.828 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_05_rejected | 0.852 | 0.8472 | 0.852 | 1.000/1.000/1.000 |
| GT-fit cameras | 00015400 | round_06_rejected | 0.870 | 0.8786 | 0.870 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | init | 0.747 | 0.7522 | 0.747 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_01_kept | 0.940 | – | 0.940 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_02_kept | 0.903 | 0.9059 | 0.903 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_03_kept | 0.898 | 0.898 | 0.898 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_04_rejected | 0.880 | – | 0.880 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_05_rejected | 0.879 | – | 0.879 | 1.000/1.000/1.000 |
| GT-fit cameras | 00016307 | round_06_rejected | 0.926 | 0.9153 | 0.926 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | init | 0.566 | 0.7952 | 0.566 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_01_kept | 0.806 | 0.8129 | 0.806 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_02_kept | 0.813 | – | 0.813 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_03_rejected | 0.766 | 0.7312 | 0.766 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_04_kept | 0.821 | 0.8615 | 0.821 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_05_rejected | 0.800 | 0.8336 | 0.800 | 1.000/1.000/1.000 |
| GT-fit cameras | 00017284 | round_06_rejected | 0.777 | 0.7895 | 0.777 | 1.000/1.000/1.000 |
| GT-fit cameras | 00020942 | init | 0.381 | 0.2951 | 0.381 | 1.000/1.000/1.000 |
| GT-fit cameras | 00020942 | round_01_kept | 0.306 | 0.5044 | 0.368 | 0.982/0.933/1.092 |
| GT-fit cameras | 00020942 | round_02_kept | 0.351 | 0.5864 | 0.351 | 1.000/1.000/1.000 |
| GT-fit cameras | 00020942 | round_03_rejected | 0.245 | 0.2681 | 0.296 | 0.958/0.930/1.122 |
| GT-fit cameras | 00020942 | round_04_kept | 0.315 | 0.509 | 0.314 | 1.053/0.998/0.952 |
| GT-fit cameras | 00020942 | round_05_rejected | 0.490 | 0.556 | 0.490 | 1.000/1.000/1.000 |
| GT-fit cameras | 00020942 | round_06_kept | 0.525 | 0.5108 | 0.525 | 1.000/1.000/1.000 |
| GT-fit cameras | 00050635 | init | 0.834 | 0.9133 | 0.835 | 1.000/1.000/1.000 |
| GT-fit cameras | 00050635 | round_01_rejected | 0.818 | – | 0.818 | 1.000/1.000/1.000 |
| GT-fit cameras | 00051954 | init | 0.774 | 0.7371 | 0.774 | 1.000/1.000/1.000 |
| GT-fit cameras | 00051954 | round_01_kept | 0.859 | 0.9379 | 0.939 | 0.954/0.960/1.093 |
| GT-fit cameras | 00051954 | round_02_kept | 0.978 | 0.9769 | 0.978 | 1.000/1.000/1.000 |
| GT-fit cameras | 00051954 | round_03_rejected | 0.955 | 0.9493 | 0.955 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | init | 0.860 | 0.8604 | 0.860 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | round_01_kept | 0.894 | – | 0.894 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | round_02_kept | 0.890 | – | 0.890 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | round_03_rejected | 0.889 | – | 0.889 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | round_04_rejected | 0.925 | 0.895 | 0.925 | 1.000/1.000/1.000 |
| GT-fit cameras | 00094071 | round_05_rejected | 0.891 | – | 0.891 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | init | 0.751 | 0.7588 | 0.766 | 1.025/0.992/0.984 |
| GT-fit cameras | 00103629 | round_01_rejected | 0.766 | 0.7183 | 0.766 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | round_02_kept | 0.881 | 0.9348 | 0.881 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | round_03_rejected | 0.947 | – | 0.947 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | round_04_rejected | 0.933 | – | 0.933 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | round_05_rejected | 0.884 | 0.9265 | 0.884 | 1.000/1.000/1.000 |
| GT-fit cameras | 00103629 | round_06_rejected | 0.940 | – | 0.940 | 1.000/1.000/1.000 |
| picked cameras | 00015400 | init | 0.307 | 0.433 | 0.306 | 1.000/1.000/1.000 |
| picked cameras | 00015400 | round_01_rejected | 0.615 | 0.3717 | 0.631 | 0.999/1.040/0.962 |
| picked cameras | 00015400 | round_02_rejected | 0.426 | 0.3837 | 0.518 | 1.045/0.975/0.982 |
| picked cameras | 00015400 | round_03_rejected | 0.403 | 0.4904 | 0.403 | 1.000/1.000/1.000 |
| picked cameras | 00015400 | round_04_rejected | 0.433 | 0.4465 | 0.433 | 1.000/1.000/1.000 |
| picked cameras | 00015400 | round_05_rejected | 0.461 | 0.4578 | 0.461 | 1.000/1.000/1.000 |
| picked cameras | 00015400 | round_06_kept | 0.416 | 0.4465 | 0.507 | 1.047/0.976/0.978 |
| picked cameras | 00016307 | init | 0.695 | 0.3257 | 0.695 | 1.000/1.000/1.000 |
| picked cameras | 00016307 | round_01_kept | 0.383 | 0.6128 | 0.380 | 1.000/0.999/1.001 |
| picked cameras | 00016307 | round_02_kept | 0.519 | 0.7029 | 0.525 | 1.007/1.000/0.994 |
| picked cameras | 00016307 | round_03_rejected | 0.733 | 0.7929 | 0.733 | 1.000/1.000/1.000 |
| picked cameras | 00016307 | round_04_rejected | 0.710 | 0.7527 | 0.710 | 1.000/1.000/1.000 |
| picked cameras | 00016307 | round_05_rejected | 0.682 | 0.7188 | 0.682 | 1.000/1.000/1.000 |
| picked cameras | 00016307 | round_06_kept | 0.700 | 0.6759 | 0.700 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | init | 0.589 | 0.5325 | 0.589 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_01_kept | 0.755 | 0.6577 | 0.755 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_02_rejected | 0.638 | 0.5882 | 0.638 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_03_rejected | 0.670 | 0.6278 | 0.670 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_04_rejected | 0.634 | 0.6396 | 0.634 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_05_rejected | 0.683 | 0.5521 | 0.683 | 1.000/1.000/1.000 |
| picked cameras | 00017284 | round_06_rejected | 0.668 | 0.7 | 0.668 | 1.000/1.000/1.000 |
| picked cameras | 00020942 | init | 0.167 | 0.2375 | 0.160 | 1.000/1.000/1.000 |
| picked cameras | 00020942 | round_01_rejected | 0.167 | 0.1313 | 0.202 | 1.310/0.957/0.798 |
| picked cameras | 00020942 | round_02_rejected | 0.168 | 0.168 | 0.172 | 0.995/1.192/0.843 |
| picked cameras | 00020942 | round_03_rejected | 0.166 | 0.1636 | 0.164 | 1.000/1.000/1.000 |
| picked cameras | 00020942 | round_04_rejected | 0.160 | 0.1641 | 0.160 | 1.000/1.000/1.000 |
| picked cameras | 00020942 | round_05_rejected | 0.395 | 0.3959 | 0.395 | 1.000/1.000/1.000 |
| picked cameras | 00020942 | round_06_rejected | 0.169 | 0.169 | 0.169 | 1.000/1.000/1.000 |
| picked cameras | 00050635 | init | 0.611 | 0.2586 | 0.610 | 0.999/1.000/1.001 |
| picked cameras | 00050635 | round_01_rejected | 0.777 | 0.4517 | 0.777 | 1.000/1.000/1.000 |
| picked cameras | 00050635 | round_02_rejected | 0.478 | 0.2845 | 0.476 | 0.998/0.999/1.003 |
| picked cameras | 00050635 | round_03_rejected | 0.273 | 0.3429 | 0.273 | 1.000/1.000/1.000 |
| picked cameras | 00050635 | round_04_rejected | 0.697 | 0.3816 | 0.697 | 1.000/1.000/1.000 |
| picked cameras | 00050635 | round_05_rejected | 0.319 | 0.2626 | 0.319 | 1.000/1.000/1.000 |
| picked cameras | 00050635 | round_06_kept | 0.245 | 0.2821 | 0.245 | 1.000/1.000/1.000 |
| picked cameras | 00051954 | init | 0.835 | 0.8611 | 0.835 | 1.000/1.000/1.000 |
| picked cameras | 00051954 | round_01_rejected | 0.740 | 0.7416 | 0.740 | 1.000/1.000/1.000 |
| picked cameras | 00051954 | round_02_rejected | 0.814 | 0.8331 | 0.814 | 1.000/1.000/1.000 |
| picked cameras | 00051954 | round_03_rejected | 0.810 | 0.9259 | 0.841 | 1.014/1.007/0.980 |
| picked cameras | 00051954 | round_04_rejected | 0.834 | 0.8127 | 0.834 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | init | 0.825 | 0.8843 | 0.825 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_01_kept | 0.835 | 0.7781 | 0.835 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_02_kept | 0.779 | 0.7903 | 0.779 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_03_rejected | 0.882 | 0.8826 | 0.882 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_04_rejected | 0.860 | 0.8797 | 0.860 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_05_rejected | 0.839 | 0.8715 | 0.839 | 1.000/1.000/1.000 |
| picked cameras | 00094071 | round_06_rejected | 0.790 | – | 0.790 | 1.000/1.000/1.000 |
| picked cameras | 00103629 | init | 0.640 | 0.6046 | 0.613 | 0.969/1.043/0.990 |
| picked cameras | 00103629 | round_01_rejected | 0.616 | 0.5836 | 0.616 | 1.000/1.000/1.000 |
| picked cameras | 00103629 | round_02_kept | 0.657 | 0.647 | 0.657 | 1.000/1.000/1.000 |
| picked cameras | 00103629 | round_03_rejected | 0.656 | 0.6419 | 0.656 | 1.000/1.000/1.000 |
| picked cameras | 00103629 | round_04_kept | 0.552 | 0.6442 | 0.556 | 1.005/0.975/1.020 |
| picked cameras | 00103629 | round_05_rejected | 0.370 | 0.4449 | 0.357 | 1.020/0.980/1.000 |
| picked cameras | 00103629 | round_06_rejected | 0.582 | 0.6128 | 0.582 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | init | 0.307 | 0.2728 | 0.307 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | round_01_kept | 0.298 | 0.1304 | 0.298 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | round_02_rejected | 0.297 | 0.3614 | 0.297 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | round_03_kept | 0.130 | 0.0567 | 0.130 | 1.000/0.999/1.001 |
| VGGT cameras | 00015400 | round_04_rejected | 0.330 | 0.2961 | 0.331 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | round_05_kept | 0.045 | 0.0701 | 0.045 | 1.000/1.000/1.000 |
| VGGT cameras | 00015400 | round_06_rejected | 0.277 | 0.4271 | 0.277 | 1.000/1.000/1.000 |
| VGGT cameras | 00016307 | init | 0.696 | 0.488 | 0.696 | 1.000/1.000/1.000 |
| VGGT cameras | 00016307 | round_01_kept | 0.640 | 0.6403 | 0.642 | 0.998/1.000/1.001 |
| VGGT cameras | 00016307 | round_02_rejected | 0.740 | 0.418 | 0.740 | 1.000/1.000/1.000 |
| VGGT cameras | 00016307 | round_03_kept | 0.756 | – | 0.756 | 1.000/1.000/1.000 |
| VGGT cameras | 00016307 | round_04_kept | 0.723 | – | 0.723 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | init | 0.589 | 0.5251 | 0.589 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | round_01_rejected | 0.583 | 0.6236 | 0.583 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | round_02_kept | 0.624 | 0.6108 | 0.624 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | round_03_rejected | 0.605 | 0.6128 | 0.605 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | round_04_rejected | 0.578 | 0.6312 | 0.579 | 1.000/0.999/1.001 |
| VGGT cameras | 00017284 | round_05_rejected | 0.602 | – | 0.602 | 1.000/1.000/1.000 |
| VGGT cameras | 00017284 | round_06_rejected | 0.520 | 0.5368 | 0.520 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | init | 0.167 | 0.0836 | 0.167 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_01_rejected | 0.214 | 0.1876 | 0.214 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_02_kept | 0.084 | 0.0922 | 0.084 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_03_rejected | 0.232 | 0.1621 | 0.232 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_04_rejected | 0.091 | – | 0.091 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_05_rejected | 0.104 | – | 0.104 | 1.000/1.000/1.000 |
| VGGT cameras | 00020942 | round_06_rejected | 0.177 | 0.1495 | 0.177 | 1.000/1.000/1.000 |
| VGGT cameras | 00050635 | init | 0.610 | 0.0724 | 0.610 | 1.000/1.000/1.000 |
| VGGT cameras | 00050635 | round_01_kept | 0.925 | 0.4952 | 0.925 | 1.000/1.000/1.000 |
| VGGT cameras | 00050635 | round_02_kept | 0.779 | 0.4593 | 0.779 | 1.000/1.000/1.000 |
| VGGT cameras | 00050635 | round_03_kept | 0.739 | 0.4331 | 0.742 | 0.972/1.035/0.995 |
| VGGT cameras | 00050635 | round_04_rejected | 0.709 | 0.4122 | 0.710 | 0.998/1.000/1.002 |
| VGGT cameras | 00050635 | round_05_rejected | 0.458 | 0.4218 | 0.458 | 1.000/1.000/1.000 |
| VGGT cameras | 00050635 | round_06_rejected | 0.433 | 0.4475 | 0.433 | 1.000/1.000/1.000 |
| VGGT cameras | 00051954 | init | 0.836 | 0.7584 | 0.836 | 1.000/1.000/1.000 |
| VGGT cameras | 00051954 | round_01_kept | 0.803 | 0.85 | 0.803 | 1.000/1.000/1.000 |
| VGGT cameras | 00051954 | round_02_rejected | 0.881 | 0.7239 | 0.842 | 0.992/0.980/1.029 |
| VGGT cameras | 00051954 | round_03_rejected | 0.891 | 0.824 | 0.855 | 0.981/0.984/1.036 |
| VGGT cameras | 00051954 | round_04_rejected | 0.897 | 0.8484 | 0.897 | 1.000/1.000/1.000 |
| VGGT cameras | 00051954 | round_05_kept | 0.825 | 0.8223 | 0.825 | 1.000/1.000/1.000 |
| VGGT cameras | 00051954 | round_06_rejected | 0.777 | 0.7921 | 0.777 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | init | 0.825 | 0.8314 | 0.825 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_01_rejected | 0.833 | 0.8999 | 0.833 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_02_kept | 0.794 | 0.8326 | 0.794 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_03_rejected | 0.734 | 0.7992 | 0.734 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_04_rejected | 0.884 | – | 0.884 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_05_rejected | 0.769 | 0.7732 | 0.769 | 1.000/1.000/1.000 |
| VGGT cameras | 00094071 | round_06_rejected | 0.788 | – | 0.788 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | init | 0.640 | 0.6046 | 0.613 | 0.969/1.043/0.990 |
| VGGT cameras | 00103629 | round_01_kept | 0.633 | 0.5332 | 0.633 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | round_02_kept | 0.552 | 0.5522 | 0.552 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | round_03_kept | 0.599 | 0.5887 | 0.599 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | round_04_kept | 0.557 | 0.6548 | 0.557 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | round_05_rejected | 0.656 | – | 0.656 | 1.000/1.000/1.000 |
| VGGT cameras | 00103629 | round_06_rejected | 0.678 | 0.6207 | 0.678 | 1.000/1.000/1.000 |

## Reading (2026-12-03)

- The camera-free fit almost never changes the program: 112 of 155 fits found no gain and kept it as is;
  the rest moved proportions by a few %. Its score equals the raw program's (free vs raw ties 7/8, 36/38, 41/45...).
  With each view free to rotate, move and zoom, the masks barely constrain proportions: a stretch can be
  absorbed by the view poses.
- So in practice it is "no fit". That still beats the camera fit when the cameras are GT-free (init: 0.580 vs
  0.455 with VGGT's cameras, 0.579 vs 0.517 with the picked ones), because the camera fit stretches the shape
  to explain wrong views. With GT-fit cameras the camera fit helps (init 0.636 -> 0.724) and this one does not.
- Takeaway: with GT-free cameras, skip the mask fit (or use the camera fit only where the cameras are trusted).
