"""Lesson 17: print what the GPS says, once a second.

    ros2 run robot_missions gps_position
"""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix


class GpsPosition(Node):
    """Listens to the GPS, and prints a line every second."""

    def __init__(self):
        super().__init__('gps_position')
        self.fix = None
        self.create_subscription(NavSatFix, '/gps', self.on_fix, 10)
        self.create_timer(1.0, self.on_timer)

    def on_fix(self, msg):
        """Run every time the GPS sends a position."""
        self.fix = msg

    def on_timer(self):
        """Run once a second."""
        if self.fix is None:
            self.get_logger().info('Waiting for the GPS')
            return
        self.get_logger().info(f'latitude {self.fix.latitude:.6f}, longitude {self.fix.longitude:.6f}')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(GpsPosition())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
