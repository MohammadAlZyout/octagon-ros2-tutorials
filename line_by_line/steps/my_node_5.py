import rclpy
from rclpy.node import Node


def on_timer():
    node.get_logger().info('Hello!')


rclpy.init()
node = Node('my_node')
node.create_timer(1.0, on_timer)
rclpy.spin(node)
