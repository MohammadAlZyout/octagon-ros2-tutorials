import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class FollowMe(Node):

    def __init__(self):
        super().__init__('follow_me')
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

    def on_scan(self, scan):
        self.get_logger().info(f'I got {len(scan.ranges)} distances')


def main():
    rclpy.init()
    try:
        rclpy.spin(FollowMe())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
