"""Lesson 24: a small network learns the stone head from 53 photos. Then it shows you places that no photo has seen.

    python3 nerf.py             # a few minutes, also without a graphics card
    python3 nerf.py 300         # fewer steps: faster, but worse

The results are in the folder ~/nerf: a picture for every 100 steps, the network, and a short film.
"""
from pathlib import Path
import sys
import time

import cv2
import numpy as np
from robot_vision.network import Network, waves

try:
    import cupy as xp
    xp.cuda.Device(0).compute_capability
except Exception:                           # CuPy or the card is missing: the CPU can do it, too
    import numpy as xp

FOLDER = Path.home() / 'nerf'
CPU = xp is np                               # a graphics card learns with a larger network, and with more rays
WAVES, WIDTH, RAYS, PIECES, STEPS, RATE = (8, 64, 512, 48, 1500, 0.006) if CPU else (10, 192, 2048, 96, 6000, 0.004)
SIZES = [3 + 6 * WAVES, WIDTH, WIDTH, WIDTH, 4]     # a place goes in, three colors and the density come out
NEAR, FAR = 0.75, 4.6                       # we look for things between these distances, in meters
MIDDLE = np.array([0, 1.92, 0], dtype=np.float32)       # the stone head, seen from the start of the robot
SKY = np.array([0.855, 0.855, 0.855], dtype=np.float32)
SECRET = (5, 20, 35, 50)                    # the network never sees these photos. They are for the exam


def load_photos():
    """Return the photos, and the place and the turn of every camera."""
    file = Path(__file__).resolve().parent.parent / 'data' / 'stone_head.npz'
    if not file.exists():
        from ament_index_python.packages import get_package_share_directory
        file = Path(get_package_share_directory('robot_vision')) / 'data' / 'stone_head.npz'
    return np.load(file)


def directions(turn, focal, height, width):
    """Return the direction of the ray through every pixel. The turn has three rows: right, down and ahead."""
    rows, columns = np.mgrid[:height, :width] + 0.5
    pixels = np.stack([(columns - width / 2) / focal, (rows - height / 2) / focal, np.ones_like(rows)], axis=-1)
    rays = pixels.reshape(-1, 3) @ turn
    return (rays / np.linalg.norm(rays, axis=1, keepdims=True)).astype(np.float32)


def look(network, starts, rays, luck=None):
    """Walk along every ray, and add up the colors. Return the colors, and all we need for learning."""
    length = (FAR - NEAR) / PIECES
    inside = 0.5 if luck is None else xp.asarray(luck.random((len(rays), PIECES), dtype=np.float32))
    distances = NEAR + length * (xp.arange(PIECES, dtype=np.float32) + inside) * xp.ones((len(rays), 1), dtype=np.float32)
    places = starts[:, None] + rays[:, None] * distances[:, :, None]
    answers = network.ask(waves(xp, places.reshape(-1, 3), len(network.tables[0]) // 6)).reshape(len(rays), PIECES, 4)
    colors = 1 / (1 + xp.exp(-answers[..., :3]))                        # always between 0 and 1
    density = 20 * xp.logaddexp(answers[..., 3] - 1, xp.float32(0))     # never negative
    fog = xp.cumsum(density * length, axis=1)
    light = xp.exp(-xp.concatenate([xp.zeros((len(rays), 1), dtype=np.float32), fog], axis=1))  # how much is left
    share = light[:, :-1] - light[:, 1:]                                # how much every piece takes away
    seen = (share[..., None] * colors).sum(axis=1) + light[:, -1:] * xp.asarray(SKY)
    return seen, (answers, colors, light, share, length)


def slopes(error, details):
    """Return in which direction, and how much, every answer of the network has to change."""
    answers, colors, light, share, length = details
    parts = share[..., None] * colors
    behind = xp.cumsum(parts[:, ::-1], axis=1)[:, ::-1] - parts + light[:, -1:, None] * xp.asarray(SKY)
    result = xp.empty_like(answers)
    result[..., :3] = error[:, None] * parts * (1 - colors)
    denser = ((light[:, 1:, None] * colors - behind) * error[:, None]).sum(axis=-1)     # hides what is behind it
    result[..., 3] = denser * length * 20 / (1 + xp.exp(1 - answers[..., 3]))
    return result.reshape(-1, 4)


def picture(network, place, turn, focal, height, width):
    """Return what a camera at this place would see, as the network knows it. Every number is from 0 to 255."""
    rays = xp.asarray(directions(turn, focal, height, width))
    start = xp.asarray(np.asarray(place, dtype=np.float32) - MIDDLE)
    parts = [look(network, xp.broadcast_to(start, rays[i:i + 2000].shape), rays[i:i + 2000])[0]
             for i in range(0, len(rays), 2000)]
    seen = xp.concatenate(parts).reshape(height, width, 3)
    return (np.clip(seen if CPU else seen.get(), 0, 1) * 255).astype(np.uint8)


def train(steps, photos, every=100):
    """Guess the color of some pixels, compare with the photos, and learn. Again and again."""
    images, focal = photos['photos'], float(photos['focal'])
    count, height, width, _ = images.shape
    lessons = [i for i in range(count) if i not in SECRET]
    rays = xp.asarray(np.concatenate([directions(photos['turns'][i], focal, height, width) for i in lessons]))
    starts = xp.asarray(np.repeat(photos['places'][lessons] - MIDDLE, height * width, axis=0))
    colors = xp.asarray(images[lessons].reshape(-1, 3).astype(np.float32) / 255)
    network, luck, begin = Network(xp, SIZES), np.random.default_rng(1), time.perf_counter()
    for step in range(1, steps + 1):
        some = xp.asarray(luck.integers(0, len(colors), RAYS))          # some pixels at random
        seen, details = look(network, starts[some], rays[some], luck)
        error = seen - colors[some]
        network.learn(slopes(2 * error / error.size, details), RATE * 0.1**(step / steps))
        if step % every == 0 or step == 1:
            exam = SECRET[0]
            guess = picture(network, photos['places'][exam], photos['turns'][exam], focal, height, width)
            wrong = np.abs(guess.astype(float) - images[exam]).mean() / 2.55
            print(f'Step {step:5}: the secret photo is wrong by {wrong:4.1f} %, {time.perf_counter() - begin:.0f} s', flush=True)
            save(f'step_{step:05}.png', np.hstack([guess, images[exam]]))
    return network


def save(name, image, larger=4):
    """Write a picture into the folder."""
    FOLDER.mkdir(exist_ok=True)
    image = cv2.resize(image, None, fx=larger, fy=larger, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(FOLDER / name), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))


def camera(angle, height, radius=1.72):
    """Return the place and the turn of a camera that looks at the stone head from this side."""
    place = MIDDLE + np.array([radius * np.sin(angle), -radius * np.cos(angle), height])
    ahead = MIDDLE + np.array([0, 0, 0.61]) - place
    ahead /= np.linalg.norm(ahead)
    right = np.cross(ahead, [0, 0, 1])
    right /= np.linalg.norm(right)
    return place, np.stack([right, np.cross(ahead, right), ahead])


def film(network, focal, pictures=60):
    """Fly once around the head, a little up and down. The robot never was there."""
    writer = cv2.VideoWriter(str(FOLDER / 'flight.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 12, (640, 480))
    for angle in np.linspace(0, 2 * np.pi, pictures, endpoint=False):
        view = picture(network, *camera(angle, 0.95 + 0.15 * np.sin(2 * angle)), focal, 120, 160)
        writer.write(cv2.cvtColor(cv2.resize(view, (640, 480), interpolation=cv2.INTER_CUBIC), cv2.COLOR_RGB2BGR))
    writer.release()


def main():
    """Learn, save the network, and make the film."""
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else STEPS
    print('Working on the', 'CPU' if CPU else 'GPU')
    photos = load_photos()
    network = train(steps, photos)
    np.savez(FOLDER / 'network.npz', *[table if CPU else table.get() for table in network.tables])
    print('Now the film ...', flush=True)
    film(network, float(photos['focal']))
    print(f'Done. Look into the folder {FOLDER}')


if __name__ == '__main__':
    main()
