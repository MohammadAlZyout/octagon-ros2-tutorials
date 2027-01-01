"""Build settings of this package."""
from glob import glob

from setuptools import setup

package_name = 'robot_vision'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*')),
        ('share/' + package_name + '/urdf', glob('urdf/*')),
        ('share/' + package_name + '/worlds', glob('worlds/*')),
        ('share/' + package_name + '/data', glob('data/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad S. Alzyout',
    maintainer_email='TODO@example.com',
    description='The GPU and 3D vision.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            # command name = package.file:function
            'cpu_gpu = robot_vision.cpu_gpu:main',
            'depth_to_cloud = robot_vision.depth_to_cloud:main',
            'two_eyes = robot_vision.two_eyes:main',
            'photo_points = robot_vision.photo_points:main',
            'learn_picture = robot_vision.learn_picture:main',
            'nerf = robot_vision.nerf:main',
            'dream = robot_vision.dream:main',
            # Your turn. Each command works once you create its file.
            'safety_box = robot_vision.safety_box:main',
            'low_things = robot_vision.low_things:main',
            'find_jump = robot_vision.find_jump:main',
            'two_rays = robot_vision.two_rays:main',
            'ray_color = robot_vision.ray_color:main',
        ],
    },
)
