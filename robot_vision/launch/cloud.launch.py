"""Start the robot in its room, and RViz with our own cloud of lesson 21.

    ros2 launch robot_vision cloud.launch.py
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """List everything that starts."""
    here = get_package_share_directory('robot_vision')
    room = os.path.join(get_package_share_directory('octagon_sim'), 'launch', 'sim.launch.py')
    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false', choices=['true', 'false'],
                              description='true = no Gazebo window'),
        DeclareLaunchArgument('view', default_value='true', choices=['true', 'false'], description='false = no RViz'),
        # 1. Everything of lesson 7: Gazebo, the room, the robot and the bridge
        IncludeLaunchDescription(PythonLaunchDescriptionSource(room),
                                 launch_arguments={'headless': LaunchConfiguration('headless'), 'rviz': 'none'}.items()),
        # 2. RViz with our cloud, colored by height, and the lidar in white
        Node(package='rviz2', executable='rviz2', parameters=[{'use_sim_time': True}],
             arguments=['-d', os.path.join(here, 'config', 'cloud.rviz')],
             condition=IfCondition(LaunchConfiguration('view'))),
    ])
