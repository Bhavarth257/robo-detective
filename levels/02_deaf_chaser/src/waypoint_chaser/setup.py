from glob import glob
from setuptools import setup

package_name = 'waypoint_chaser'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dojo',
    maintainer_email='dojo@example.com',
    description='Waypoint server + chaser controller for turtle1',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'waypoint_server = waypoint_chaser.waypoint_server:main',
            'chaser = waypoint_chaser.chaser:main',
        ],
    },
)
