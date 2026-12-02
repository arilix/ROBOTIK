import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable
from launch.substitutions import EnvironmentVariable, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('even_robot_description')
    world = PathJoinSubstitution([share, 'worlds', 'empty.sdf'])
    models = PathJoinSubstitution([share, 'models'])
    return LaunchDescription([
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', [models, ':', EnvironmentVariable('GZ_SIM_RESOURCE_PATH', default_value='')]),
        ExecuteProcess(cmd=['gz', 'sim', '-r', '-v', '3', world], output='screen'),
    ])
