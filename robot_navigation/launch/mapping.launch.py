"""Draw a map of the house while you drive.

    ros2 launch robot_navigation mapping.launch.py
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    """List everything that starts."""
    here = get_package_share_directory('robot_navigation')
    slam = get_package_share_directory('slam_toolbox')

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='map', description='map, or none for no RViz'),
        DeclareLaunchArgument('headless', default_value='false', description='true = no Gazebo window'),
        # 1. The simulated house, the robot and the filter of lesson 11
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(here, 'launch', 'house.launch.py')),
            launch_arguments={'rviz': LaunchConfiguration('rviz'), 'headless': LaunchConfiguration('headless')}.items()),
        # 2. The program that draws the map
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(slam, 'launch', 'online_async_launch.py')),
            launch_arguments={'use_sim_time': 'true',
                              'slam_params_file': os.path.join(here, 'config', 'mapping.yaml')}.items()),
    ])
