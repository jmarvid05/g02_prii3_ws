import os

from launch import LaunchDescription
from launch.actions import GroupAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import SetRemap
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    # Usamos el arranque original de motores del JetBot
    archivo = os.path.join(
        get_package_share_directory('jetbot_pro_ros2'),
        'launch',
        'jetbot.py'
    )

    return LaunchDescription([
        GroupAction(actions=[

            # Cada grupo controla su propio robot
            SetRemap(
                src='/cmd_vel',
                dst='/robot2/cmd_vel'
            ),

            # Arrancamos el JetBot con su software original
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(archivo)
            )
        ])
    ])
