"""Build settings of this package."""
from glob import glob

from setuptools import setup

package_name = 'robot_missions'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/urdf', glob('urdf/*')),
        ('share/' + package_name + '/worlds', glob('worlds/*')),
        ('share/' + package_name + '/config', glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad S. Alzyout',
    maintainer_email='TODO@example.com',
    description='Missions: record, see, decide, and drive outdoors.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            # command name = package.file:function
            'read_bag = robot_missions.read_bag:main',
            'camera_to_map = robot_missions.camera_to_map:main',
            'wanderer = robot_missions.wanderer:main',
            'battery = robot_missions.battery:main',
            'gps_position = robot_missions.gps_position:main',
            # Your turn. Each command works once you create its file.
            'trip_report = robot_missions.trip_report:main',
            'go_to_orange = robot_missions.go_to_orange:main',
            'night_guard = robot_missions.night_guard:main',
            'gps_drive = robot_missions.gps_drive:main',
        ],
    },
)
