"""Bug 20: two cameras look at a box. It is 2.72 m away. But the program says 272 m.

    ros2 run fix_the_bug bug_20
"""
FOCAL = 227             # in pixels
EYES = 12               # from the left camera to the right camera: 12 cm


def distance(jump):
    """Return the distance in meters. The jump is in pixels."""
    return FOCAL * EYES / jump


def main():
    """Print the distance of a box that jumps by 10 pixels."""
    print(f'The box is {distance(10):.2f} m away')


if __name__ == '__main__':
    main()
