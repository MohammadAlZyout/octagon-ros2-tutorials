"""Build settings of this package."""
from setuptools import setup

package_name = 'fix_the_bug'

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
    description='Small broken programs to repair, one for each lesson.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            # command name = package.file:function
            'bug_5 = fix_the_bug.bug_5:main',
            'bug_6 = fix_the_bug.bug_6:main',
            'bug_7 = fix_the_bug.bug_7:main',
            'bug_8 = fix_the_bug.bug_8:main',
            'bug_9 = fix_the_bug.bug_9:main',
            'bug_10 = fix_the_bug.bug_10:main',
            'bug_11 = fix_the_bug.bug_11:main',
            'bug_12 = fix_the_bug.bug_12:main',
            'bug_13 = fix_the_bug.bug_13:main',
            'bug_14 = fix_the_bug.bug_14:main',
            'bug_15 = fix_the_bug.bug_15:main',
            'bug_16 = fix_the_bug.bug_16:main',
            'bug_17 = fix_the_bug.bug_17:main',
            'bug_18 = fix_the_bug.bug_18:main',
            'bug_19 = fix_the_bug.bug_19:main',
            'bug_20 = fix_the_bug.bug_20:main',
            'bug_21 = fix_the_bug.bug_21:main',
            'bug_22 = fix_the_bug.bug_22:main',
        ],
    },
)
