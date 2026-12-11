"""Fallback fit target for a RealCAD photo where SAM found nothing (numpy / scipy only, no torch)."""
import numpy as np
from PIL import Image
from scipy import ndimage


def colour_mask(rgb):
    """fallback fit target when SAM found nothing: saturated or dark pixels, largest blob, holes filled"""
    hsv = np.asarray(Image.fromarray(rgb).convert("HSV")).astype(np.float32) / 255
    m = ndimage.binary_opening((hsv[..., 1] > 0.30) | (hsv[..., 2] < 0.25), iterations=2)
    lab, n = ndimage.label(m)
    if n == 0:
        return m
    m = lab == 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1))))
    return ndimage.binary_fill_holes(m)
