"""Bug 19: the camera is 1 m above the floor. But the program says that the floor is above the camera.

    ros2 run fix_the_bug bug_19
"""
HEIGHT, FOCAL = 240, 227            # of the picture, in pixels


def height_of(row, depth):
    """Return how many meters this pixel is above the camera. Below it, the number is negative."""
    return depth * (row - HEIGHT / 2) / FOCAL


def main():
    """Print a pixel at the bottom of the picture, and one at the top. Row 0 is at the top."""
    print(f'The floor: {height_of(233.5, 2.0):.2f} m')
    print(f'The lamp: {height_of(6.5, 2.0):.2f} m')


if __name__ == '__main__':
    main()
