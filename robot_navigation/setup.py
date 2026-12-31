"""Build settings of this package."""
from glob import glob

from setuptools import setup

package_name = 'robot_navigation'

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
        ('share/' + package_name + '/maps', glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad S. Alzyout',
    maintainer_email='TODO@example.com',
    description='Position, maps and driving to a goal.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            # command name = package.file:function
            'compare_positions = robot_navigation.compare_positions:main',
            'go_to = robot_navigation.go_to:main',
            # Your turn. Each command works once you create its file.
            'my_odometry = robot_navigation.my_odometry:main',
            'map_reader = robot_navigation.map_reader:main',
            'patrol = robot_navigation.patrol:main',
        ],
    },
)
