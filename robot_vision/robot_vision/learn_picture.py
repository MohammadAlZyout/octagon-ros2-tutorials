"""Lesson 24: a small network learns one picture. You give it a place, and it tells you the color.

    python3 learn_picture.py            # with waves
    python3 learn_picture.py 0          # without waves

The result is in the folder ~/nerf.
"""
from pathlib import Path
import sys
import time

import cv2
import numpy as np
from robot_vision.nerf import load_photos
from robot_vision.network import Network, waves

STEPS = 1500


def main():
    """Learn the first photo, and save what the network knows after 50, 300 and 1500 steps."""
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    photo = load_photos()['photos'][0].astype(np.float32) / 255
    height, width, _ = photo.shape
    rows, columns = np.mgrid[:height, :width]
    places = np.stack([columns / width, rows / width], axis=-1).reshape(-1, 2).astype(np.float32) * 6
    inputs, colors = waves(np, places, count), photo.reshape(-1, 3)
    network = Network(np, [inputs.shape[1], 64, 64, 3])
    luck = np.random.default_rng(1)
    pictures = [photo]
    start = time.perf_counter()
    for step in range(1, STEPS + 1):
        some = luck.integers(0, len(colors), 2000)          # 2000 pixels at random
        error = network.ask(inputs[some]) - colors[some]
        network.learn(2 * error / len(some), 0.01 * 0.1**(step / STEPS))
        if step in (50, 300, STEPS):
            print(f'Step {step:4}: wrong by {abs(error).mean() * 100:4.1f} %, {time.perf_counter() - start:.0f} s')
            pictures.append(np.clip(network.ask(inputs).reshape(photo.shape), 0, 1))
    folder = Path.home() / 'nerf'
    folder.mkdir(exist_ok=True)
    wall = cv2.cvtColor((np.hstack(pictures) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    file = folder / f'picture_{count}_waves.png'
    cv2.imwrite(str(file), cv2.resize(wall, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
    print(f'The photo, and what the network knows: {file}')


if __name__ == '__main__':
    main()
