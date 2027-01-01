"""Bug 21: two photos of the same stone. The program should keep the sure pairs. But it keeps only the doubtful ones.

    ros2 run fix_the_bug bug_21
"""
# For three points: how different are the best partner and the second best partner? 0 means the same.
PAIRS = {'nose': (40, 210), 'ear': (55, 190), 'grass': (180, 185)}


def is_sure(best, second):
    """Return True if the best partner is much better than the second best."""
    return best > 0.75 * second


def main():
    """Print the pairs that we keep."""
    for name, (best, second) in PAIRS.items():
        print(f'{name}: {"keep" if is_sure(best, second) else "throw away"}')


if __name__ == '__main__':
    main()
