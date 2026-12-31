"""Give the robot a goal on the map, and it drives there by itself.

    ros2 launch robot_navigation goal.launch.py
    ros2 launch robot_navigation goal.launch.py map:=$HOME/my_map.yaml       # use your own map
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# package: the program in it
NAV2 = {
    'nav2_map_server': 'map_server',
    'nav2_amcl': 'amcl',
    'nav2_planner': 'planner_server',
    'nav2_controller': 'controller_server',
    'nav2_behaviors': 'behavior_server',
    'nav2_bt_navigator': 'bt_navigator',
}


def generate_launch_description():
    """List everything that starts."""
    here = get_package_share_directory('robot_navigation')
    settings = [os.path.join(here, 'config', 'navigation.yaml'), {'yaml_filename': LaunchConfiguration('map')}]

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=os.path.join(here, 'maps', 'house.yaml'), description='Your map'),
        DeclareLaunchArgument('rviz', default_value='goal', description='goal, or none for no RViz'),
        DeclareLaunchArgument('headless', default_value='false', description='true = no Gazebo window'),
        # 1. The simulated house, the robot and the filter of lesson 11
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(here, 'launch', 'house.launch.py')),
            launch_arguments={'rviz': LaunchConfiguration('rviz'), 'headless': LaunchConfiguration('headless')}.items()),
        # 2. The programs of Nav2
        *[Node(package=package, executable=program, name=program, parameters=settings, output='screen')
          for package, program in NAV2.items()],
        # 3. The one that starts them in the right order, and stops them together
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager', name='lifecycle_manager', output='screen',
             parameters=[{'use_sim_time': True, 'autostart': True, 'node_names': list(NAV2.values())}]),
    ])
