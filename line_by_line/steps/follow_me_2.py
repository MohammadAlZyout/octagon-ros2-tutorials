import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class FollowMe(Node):

    def __init__(self):
        super().__init__('follow_me')
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

    def on_scan(self, scan):
        middle = len(scan.ranges) // 2
        distance = scan.ranges[middle]
        self.get_logger().info(f'{distance:.2f} m')


def main():
    rclpy.init()
    try:
        rclpy.spin(FollowMe())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
