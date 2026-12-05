"""Homework 4, Problem 4: Miniature (tilt-shift) effect.

Uses image_load, image_save and img_blur from image_blur.py (Image Effects
page on Canvas). No blurring function from any other library is used.

Usage: python p4_Walcott_Justice.py [input_file] [output_file]
"""

import sys

import numpy as np

from image_blur import image_load, image_save, img_blur

DEFAULT_INPUT = 'photo.jpg'
DEFAULT_OUTPUT = 'photo_miniature.png'

# Blur grid size for each of 12 equal horizontal slices, top to bottom.
# 0 means no blurring. The sharp band is placed a bit below the middle,
# like in Figure 3 of the assignment.
DEFAULT_LEVELS = (31, 25, 19, 15, 11, 7, 3, 0, 0, 3, 9, 15)


def blur_rows(img, top, bottom, size):
    """Returns rows top:bottom of img blurred with a size x size grid.

    The image is padded with copies of its edge pixels before calling
    img_blur, so the slice edges and image borders do not get darker.
    """
    pad = size // 2
    height = img.shape[0]
    # Take extra rows above and below the slice so it blends with neighbors.
    r0 = max(0, top - pad)
    r1 = min(height, bottom + pad)
    region = img[r0:r1]
    padded = np.pad(region, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
    blurred = img_blur(padded, np.ones((size, size)))
    # Remove the padding and the extra rows.
    start = pad + (top - r0)
    return blurred[start:start + (bottom - top), pad:pad + img.shape[1]]


def img_miniature(img, levels=DEFAULT_LEVELS):
    """Returns a copy of img with the miniature (tilt-shift) effect applied.

    img: image ndarray obtained from image_load().
    levels: sequence of blur grid sizes, one per horizontal slice, from top
        to bottom. The image is split into len(levels) equal-height slices
        (at least 3 are required). A level of 0 leaves the slice sharp.
    The returned ndarray has the same shape as img.
    """
    if len(levels) < 3:
        raise ValueError('at least three slices are required')
    if img.dtype != np.uint8:           # PNG files are loaded as floats 0..1
        img = (img * 255).astype(np.uint8)
    img = img[:, :, :3]                 # drop the alpha channel, if any
    height = img.shape[0]
    # Row indices where each slice starts and ends.
    bounds = np.linspace(0, height, len(levels) + 1).astype(int)
    result = img.copy()
    for level, top, bottom in zip(levels, bounds[:-1], bounds[1:]):
        if level > 0:
            result[top:bottom] = blur_rows(img, top, bottom, level)
    return result


def main():
    """Loads a photo, applies the miniature effect, and saves the result."""
    in_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT
    out_file = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUTPUT
    img = image_load(in_file)
    img_mini = img_miniature(img)
    image_save(out_file, img_mini)
    print('Saved miniature photo to', out_file)


if __name__ == '__main__':
    main()
