import rclpy
from rclpy.node import Node


class MyNode(Node):

    def __init__(self):
        super().__init__('my_node')
        self.count = 0
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        self.count = self.count + 1
        self.get_logger().info(f'Count: {self.count}')


def main():
    rclpy.init()
    try:
        rclpy.spin(MyNode())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
