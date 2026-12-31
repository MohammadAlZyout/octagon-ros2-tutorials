"""Lesson 13: send the robot to one place on the map, and wait until it is there.

    ros2 run robot_navigation go_to
"""
import math

import rclpy
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

PLACE = (4.4, 3.0, 90.0)        # x and y in meters, and the direction in degrees


def make_goal(x, y, degrees):
    """Return a place on the map, as Nav2 wants it."""
    goal = PoseStamped()
    goal.header.frame_id = 'map'
    goal.pose.position.x = x
    goal.pose.position.y = y
    half = math.radians(degrees) / 2            # a quaternion uses half of the angle
    goal.pose.orientation.z = math.sin(half)
    goal.pose.orientation.w = math.cos(half)
    return goal


class GoTo(Node):
    """Sends one goal to Nav2."""

    def __init__(self):
        super().__init__('go_to')
        self.client = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self.send(*PLACE)

    def send(self, x, y, degrees):
        """Send a goal, and say which functions to call with the answers."""
        self.get_logger().info(f'Going to x={x} y={y}')
        self.client.wait_for_server()
        goal = NavigateToPose.Goal(pose=make_goal(x, y, degrees))
        self.client.send_goal_async(goal, self.on_feedback).add_done_callback(self.on_answer)

    def on_answer(self, future):
        """Run when Nav2 says yes or no."""
        if not future.result().accepted:
            self.get_logger().error('Nav2 does not take this goal')
            return
        future.result().get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, message):
        """Run many times while the robot drives."""
        left = message.feedback.distance_remaining
        if left > 0:                            # 0 comes at the start, before there is a way
            self.get_logger().info(f'Still {left:.1f} m', throttle_duration_sec=2.0)

    def on_result(self, future):
        """Run once, at the end."""
        if future.result().status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Arrived')
        else:
            self.get_logger().error('Nav2 gave up')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(GoTo())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
