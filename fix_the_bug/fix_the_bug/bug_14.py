"""Bug 14: this should say how far the robot drove in a recording. But it says much too much.

    ros2 run fix_the_bug bug_14 ~/my_drive
"""
import math
import sys


def distance_driven(rows):
    """Return the length of the way in meters. rows is a list of (time, x, y)."""
    total = 0.0
    before = rows[0]
    for row in rows:
        total = total + math.hypot(row[1] - before[1], row[2] - before[2])
    return total


def main():
    """Print the distance."""
    from robot_missions.read_bag import positions
    if len(sys.argv) < 2:
        sys.exit('Which recording? For example: ros2 run fix_the_bug bug_14 ~/my_drive')
    print(f'{distance_driven(positions(sys.argv[1])):.2f} m')


if __name__ == '__main__':
    main()
