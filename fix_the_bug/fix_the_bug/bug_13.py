"""Bug 13: this should always drive to the same place, x=2 on the map. But every new start drives 2 m farther.

    ros2 run fix_the_bug bug_13
"""
import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def make_goal(x, y):
    """Return a goal for Nav2."""
    goal = PoseStamped()
    goal.header.frame_id = 'base_link'
    goal.pose.position.x = x
    goal.pose.position.y = y
    goal.pose.orientation.w = 1.0
    return goal


class SameGoal(Node):
    """Sends one goal, as soon as Nav2 listens."""

    def __init__(self):
        super().__init__('bug_13')
        self.publisher = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.timer = self.create_timer(0.5, self.on_timer)

    def on_timer(self):
        """Wait for Nav2, and send the goal once."""
        if self.publisher.get_subscription_count() == 0:
            self.get_logger().info('Waiting for Nav2')
            return
        self.publisher.publish(make_goal(2.0, 0.0))
        self.get_logger().info('Goal sent. Stop me with Ctrl+C')
        self.timer.cancel()


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(SameGoal())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
