from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([

        # No movemos el robot hasta comprobarlo en clase
        DeclareLaunchArgument('mover', default_value='false'),

        # Control visual del JetBot02
        Node(
            package='eurobot_gazebo',
            executable='control_visual',
            name='control_visual_g02',
            output='screen',
            parameters=[{'use_sim_time': False}],
            remappings=[
                ('/cmd_vel', '/robot2/cmd_vel')
            ],
            condition=IfCondition(LaunchConfiguration('mover'))
        )
    ])
