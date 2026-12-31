"""Bug 17: this should name the short way to turn. But sometimes it goes almost once around.

    ros2 run fix_the_bug bug_17
"""
import math


def turn_needed(target, heading):
    """Return the shortest turn from heading to target, in degrees. Plus is left."""
    turn = math.radians(target - heading)
    return math.degrees(turn)


def main():
    """Print two examples."""
    for target, heading in ((90, 0), (170, -170)):
        print(f'I look at {heading} degrees, and want to look at {target}: turn by {turn_needed(target, heading):.0f}')


if __name__ == '__main__':
    main()
