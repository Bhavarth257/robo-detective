from setuptools import setup

package_name = 'lawn_mower'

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
    maintainer='dojo',
    maintainer_email='dojo@example.com',
    description='Boustrophedon (lawn-mower) coverage pattern for turtlesim',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'mower = lawn_mower.mower_node:main',
        ],
    },
)
