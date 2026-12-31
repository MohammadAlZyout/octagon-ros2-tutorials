"""Lesson 16: a pretended battery. It gets empty while the robot is away, and full again at its home, x=0 y=0.

    ros2 run robot_missions battery
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from sensor_msgs.msg import BatteryState
from tf2_ros import Buffer, TransformException, TransformListener

EMPTIER = 1.0       # percent per second, away from home
FULLER = 5.0        # percent per second, at home
HOME = 0.5          # at home means: not farther away than this, in meters


def next_charge(charge, home):
    """Return the charge one second later, always from 0 to 100."""
    return min(100.0, charge + FULLER) if home else max(0.0, charge - EMPTIER)


class Battery(Node):
    """Sends the state of the battery once a second."""

    def __init__(self):
        super().__init__('battery')
        self.charge = 100.0
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.publisher = self.create_publisher(BatteryState, '/battery', 10)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        """Run once a second."""
        try:
            place = self.buffer.lookup_transform('map', 'base_link', Time()).transform.translation
        except TransformException:
            self.get_logger().info('Waiting for the frames')
            return
        self.charge = next_charge(self.charge, math.hypot(place.x, place.y) < HOME)
        self.publisher.publish(BatteryState(percentage=self.charge / 100, present=True))      # ROS 2 wants 0 to 1
        self.get_logger().info(f'{self.charge:.0f} %', throttle_duration_sec=5.0)


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(Battery())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
