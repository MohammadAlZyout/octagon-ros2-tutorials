"""Bug 18: the GPU needs less time. But the program says that it is slower.

    ros2 run fix_the_bug bug_18
"""


def times_faster(cpu, gpu):
    """Return how many times as fast the GPU is. Both times are in milliseconds."""
    return gpu / cpu


def main():
    """Print two examples."""
    for cpu, gpu in ((10.0, 2.0), (1.0, 4.0)):
        print(f'CPU {cpu} ms, GPU {gpu} ms: the GPU is {times_faster(cpu, gpu):.2f} times as fast')


if __name__ == '__main__':
    main()
