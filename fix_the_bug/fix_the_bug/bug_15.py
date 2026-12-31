"""Bug 15: this should name a place 1 m before the box. But the place is behind the box.

    ros2 run fix_the_bug bug_15
"""
import math


def stop_before(robot_x, robot_y, x, y, distance):
    """Return a place on the way to (x, y), this far before it."""
    angle = math.atan2(y - robot_y, x - robot_x)
    return x + distance * math.cos(angle), y + distance * math.sin(angle)


def main():
    """Print an example."""
    x, y = stop_before(0.0, 0.0, 4.3, -1.2, 1.0)
    print('The robot is at x=0.0 y=0.0, and the box is at x=4.3 y=-1.2')
    print(f'1 m before the box: x={x:.1f} y={y:.1f}')


if __name__ == '__main__':
    main()
