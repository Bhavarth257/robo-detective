from glob import glob
from setuptools import setup

package_name = 'turtle_bouncer'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dojo',
    maintainer_email='dojo@example.com',
    description='Bounces turtle1 off the walls and changes pen colour on every bounce',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'bouncer = turtle_bouncer.bouncer:main',
        ],
    },
)
