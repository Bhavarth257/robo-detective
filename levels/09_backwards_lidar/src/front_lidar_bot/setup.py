import os
from glob import glob
from setuptools import setup

package_name = 'front_lidar_bot'
DATA_DIRS = ['launch', 'config', 'urdf', 'maps', 'behavior_trees', 'rviz']

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ] + [('share/' + package_name + '/' + d, glob(d + '/*')) for d in DATA_DIRS if os.path.isdir(d)],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dojo',
    maintainer_email='dojo@example.com',
    description='TurtleBot3 with an extra front lidar',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'wall_stopper = front_lidar_bot.wall_stopper:main',
        ],
    },
)
