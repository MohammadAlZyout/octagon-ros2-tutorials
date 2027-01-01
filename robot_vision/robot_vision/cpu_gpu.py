"""Lesson 20: the same work on one CPU core, on all CPU cores, and on the GPU.

    python3 cpu_gpu.py

Without an NVIDIA card, it shows only the two times of the CPU.
"""
from concurrent.futures import ThreadPoolExecutor
import math
import os
import time

import numpy as np

try:
    import cupy as cp
    cp.cuda.Device(0).compute_capability    # is there really a card?
except Exception:                           # CuPy or the card is missing: go on without them
    cp = None

CORES = os.cpu_count()
SIN, COS = math.sin(math.radians(30)), math.cos(math.radians(30))


def make_cloud(points):
    """Return made-up lidar points: three rows x, y and z, in meters."""
    return np.random.default_rng(1).uniform(-20, 20, (3, points)).astype(np.float32)


def work(xp, cloud):
    """Turn and move every point, then count the points nearer than 5 m. xp is NumPy or CuPy."""
    x = COS * cloud[0] - SIN * cloud[1] + 2.0
    y = SIN * cloud[0] + COS * cloud[1] + 1.0
    distance = xp.sqrt(x * x + y * y + cloud[2] * cloud[2])
    return int((distance < 5.0).sum())      # int() waits until the GPU is done


def one_core(cloud):
    """Do all the work on one core."""
    return work(np, cloud)


def all_cores(cloud, pool):
    """Cut the cloud into pieces, one for each core, and add up the answers."""
    return sum(pool.map(one_core, np.array_split(cloud, CORES, axis=1)))


def gpu(cloud):
    """Send the cloud to the GPU, and do the work there."""
    return work(cp, cp.asarray(cloud))


def milliseconds(function, *inputs):
    """Return the middle time of many runs. The first runs don't count: they are slower."""
    times, end = [], time.perf_counter() + 1.0
    while len(times) < 7 or (time.perf_counter() < end and len(times) < 200):
        start = time.perf_counter()
        function(*inputs)
        times.append((time.perf_counter() - start) * 1000)
    return float(np.median(times[2:]))


def main():
    """Print one line for every size of the cloud."""
    print(f'{"points":>10} {"1 core":>10} {f"{CORES} cores":>10} {"GPU+trip":>10} {"GPU only":>10}   (milliseconds)')
    with ThreadPoolExecutor(CORES) as pool:
        for points in (1_000, 10_000, 100_000, 1_000_000, 10_000_000):
            cloud = make_cloud(points)
            times = [milliseconds(one_core, cloud), milliseconds(all_cores, cloud, pool)]
            if cp:
                there = cp.asarray(cloud)
                times += [milliseconds(gpu, cloud), milliseconds(work, cp, there)]
                assert gpu(cloud) == one_core(cloud), 'The two answers are different'
            print(f'{points:10,d} ' + ' '.join(f'{t:10.3f}' for t in times))
    if not cp:
        print('No GPU found (or CuPy is missing). See lesson 20.')


if __name__ == '__main__':
    main()
