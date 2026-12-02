from setuptools import setup

package_name = 'ultrasonic_mobile_robot'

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
    maintainer='even-robot',
    maintainer_email='robot@example.com',
    description='Penghindar rintangan ultrasonic untuk mobile robot ESP32 + micro-ROS',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'obstacle_avoider = ultrasonic_mobile_robot.obstacle_avoider:main',
        ],
    },
)
