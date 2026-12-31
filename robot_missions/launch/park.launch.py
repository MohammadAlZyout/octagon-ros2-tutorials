"""Start the robot outdoors, in a park, with a GPS.

    ros2 launch robot_missions park.launch.py
    ros2 launch robot_missions park.launch.py headless:=true      # without the Gazebo window
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    """List everything that starts."""
    here = get_package_share_directory('robot_missions')
    gazebo = os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
    model = ParameterValue(Command(['xacro ', os.path.join(here, 'urdf', 'octagon_gps.urdf.xacro')]), value_type=str)
    sim_time = {'use_sim_time': True}       # use the clock of the simulation
    no_window = PythonExpression(["'-s --headless-rendering ' if '", LaunchConfiguration('headless'), "' == 'true' else ''"])

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false', choices=['true', 'false'],
                              description='true = no Gazebo window'),
        # Tells Gazebo where to find the shape of the robot
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(get_package_share_directory('octagon_sim'))),
        # 1. Gazebo, with the park
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gazebo),
            launch_arguments={'gz_args': ['-r ', no_window, os.path.join(here, 'worlds', 'park.sdf')],
                              'on_exit_shutdown': 'true'}.items()),
        # 2. The robot model, for everyone who needs it
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': model}, sim_time]),
        # 3. Put the robot into the park
        Node(package='ros_gz_sim', executable='create', arguments=['-topic', 'robot_description', '-z', '0.01']),
        # 4. The bridge between Gazebo and ROS 2
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': os.path.join(here, 'config', 'park_bridge.yaml')}, sim_time]),
        # 5. Stop when nobody sends commands
        Node(package='octagon_sim', executable='watchdog'),
        # 6. The filter of lesson 11: wheels and IMU together
        Node(package='robot_localization', executable='ekf_node', name='ekf_filter_node',
             parameters=[os.path.join(get_package_share_directory('robot_navigation'), 'config', 'position.yaml'), sim_time]),
    ])
