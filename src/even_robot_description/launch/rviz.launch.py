from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('even_robot_description')
    model = PathJoinSubstitution([share, 'urdf', 'even_robot.urdf.xacro'])
    config = PathJoinSubstitution([share, 'rviz', 'even_robot.rviz'])
    description = Command(['xacro ', model])
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': description}]),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui'),
        Node(package='rviz2', executable='rviz2', arguments=['-d', config]),
    ])
