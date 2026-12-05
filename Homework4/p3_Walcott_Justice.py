"""
Homework 4, Problem 3: Fade to Black and White.

Modified version of animation-transition.py. Uses NumPy to animate a smooth
transition from a color image to its black-and-white (grayscale) version
and back to the original.

Run from the command line (not Spyder):
    python p3_Walcott_Justice.py [image_file]
"""
import sys

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np

DEFAULT_FILE = "florida-keys-800-480.jpg"


def image_load(filename):
    """Loads an image file into an ndarray with shape (h, w, 3), dtype uint8.

    PNG files are read by matplotlib as floats in 0..1 and may have a 4th
    (alpha) channel, so they are converted to uint8 RGB.
    """
    img = plt.imread(filename)
    if img.dtype != np.uint8:
        img = (img * 255).astype(np.uint8)
    return img[:, :, :3]


def convert_bw(img):
    """Returns the B/W (grayscale) version of a color image.

    img is an ndarray with shape (height, width, 3) and dtype np.uint8.
    Each pixel [r, g, b] becomes [a, a, a], where a is the np.uint8 average
    of r, g and b. The result has the same shape and dtype as img.
    No loops are used: the work is done with NumPy functions and broadcasting.
    """
    # Average of red, green and blue for every pixel; shape (height, width).
    avg = img.mean(axis=2).astype(np.uint8)
    # Broadcasting: the (height, width, 1) array of averages is copied along
    # the 3rd axis into all three color channels of the result.
    bw = np.empty_like(img)
    bw[:] = avg[:, :, np.newaxis]
    return bw


def image_gen(file, steps=30):
    """Generator for image arrays.

    Loads the color image from file, computes its B/W version with
    convert_bw(), and yields intermediate images going from the color image
    to the B/W image and back, repeating forever.
    """
    img_color = image_load(file)       # load the image file into an ndarray
    img_bw = convert_bw(img_color)     # the B/W version of the same image

    # go from color to B/W then back to color. s varies from 0 to 1 and then
    # back to 0:
    svalues = np.hstack([np.linspace(0.0, 1.0, steps),
                         np.linspace(1.0, 0, steps)])
    # construct now the list of images, so that we don't have to repeat that
    # later. Each one is a combination of the color and the B/W image:
    images = [np.uint8(img_color * (1.0 - s) + img_bw * s) for s in svalues]
    while True:  # repeat all images in a loop
        for img in images:
            yield img


def main():
    """Displays the color -> B/W -> color animation for an image file."""
    file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE

    fig = plt.figure()
    # create image plot and indicate this is animated. Start with an image.
    im = plt.imshow(image_load(file), interpolation='none')
    imggen = image_gen(file, steps=30)

    # updatefig is called for each frame, each update interval:
    def updatefig(*args):
        """Displays the next animation frame."""
        img_array = next(imggen)   # get next image animation frame
        im.set_array(img_array)    # set it. FuncAnimation will display it
        return (im,)

    # create animation object that will call function updatefig every 60 ms
    ani = animation.FuncAnimation(fig, updatefig, interval=60, blit=False,
                                  cache_frame_data=False)
    plt.title("Image transformation: color to B/W")
    plt.show()
    return ani


if __name__ == "__main__":
    main()
