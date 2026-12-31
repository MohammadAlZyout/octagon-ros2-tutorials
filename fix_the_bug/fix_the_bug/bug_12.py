"""Bug 12: the robot starts at x=0, y=0, on a free floor. But this says that nothing is known there.

    ros2 run fix_the_bug bug_12
"""
import math

import rclpy
from nav_msgs.msg import OccupancyGrid
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile


def cell_of(x, y, origin_x, origin_y, resolution):
    """Return the column and the row of a place. The corner of the map is at (origin_x, origin_y)."""
    return math.floor((x + origin_x) / resolution), math.floor((y + origin_y) / resolution)


class StartPlace(Node):
    """Waits for the map, and looks up the place where the robot started."""

    def __init__(self):
        super().__init__('bug_12')
        keep = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(OccupancyGrid, '/map', self.on_map, keep)

    def on_map(self, grid):
        """Run every time a new map arrives."""
        info = grid.info
        column, row = cell_of(0.0, 0.0, info.origin.position.x, info.origin.position.y, info.resolution)
        if 0 <= column < info.width and 0 <= row < info.height and grid.data[row * info.width + column] == 0:
            self.get_logger().info('The start is free')
        else:
            self.get_logger().info(f'Column {column}, row {row}: nothing is known there')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(StartPlace())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
