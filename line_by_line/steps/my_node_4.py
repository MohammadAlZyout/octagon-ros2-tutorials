import rclpy
from rclpy.node import Node

rclpy.init()
node = Node('my_node')
node.get_logger().info('Hello!')
rclpy.spin(node)
