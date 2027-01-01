"""Build settings of this package."""
from setuptools import setup

package_name = 'robot_vision'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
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
            # Your turn. Each command works once you create its file.
            'safety_box = robot_vision.safety_box:main',
        ],
    },
)
