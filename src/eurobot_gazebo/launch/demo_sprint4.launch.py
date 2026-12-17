import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    TimerAction,
    GroupAction
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def configurar(context):
    modo = LaunchConfiguration('modo').perform(context)
    mover = LaunchConfiguration('mover').perform(context) == 'true'

    # En el robot real utilizamos directamente la cámara del aula
    if modo == 'vision_real':
        if not mover:
            return []

        return [
            Node(
                package='eurobot_gazebo',
                executable='control_visual_real',
                name='control_visual_real',
                parameters=[{
                    'use_sim_time': False,
                    'solo_primero': False
                }],
                output='screen'
            )
        ]

    carpeta = os.path.join(
        get_package_share_directory('eurobot_gazebo'),
        'launch'
    )

    # Arrancamos Gazebo aislado de los argumentos de Nav2
    acciones = [
        GroupAction(actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(carpeta, 'eurobot_world.launch.py')
                ),
                launch_arguments={'aruco': '52'}.items()
            )
        ])
    ]

    if modo == 'vision':

        # Detectamos los ArUcos con la cámara simulada
        acciones.append(
            Node(
                package='eurobot_gazebo',
                executable='detectar_arucos',
                parameters=[{'use_sim_time': True}],
                remappings=[
                    ('/camera/image_raw', '/overhead_camera/image_raw')
                ],
                output='screen'
            )
        )

        if mover:
            # Damos tiempo a que Gazebo arranque
            acciones.append(
                TimerAction(
                    period=12.0,
                    actions=[
                        Node(
                            package='eurobot_gazebo',
                            executable='control_visual',
                            parameters=[{'use_sim_time': True}],
                            output='screen'
                        )
                    ]
                )
            )

    elif modo == 'odometria':

        # Arrancamos Nav2 separado de los argumentos de Gazebo
        acciones.append(
            GroupAction(actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(carpeta, 'navigation.launch.py')
                    )
                )
            ])
        )

        if mover:
            # Damos tiempo a Nav2 para activarse
            acciones.append(
                TimerAction(
                    period=8.0,
                    actions=[
                        Node(
                            package='eurobot_gazebo',
                            executable='recorrer_arucos',
                            parameters=[{'use_sim_time': True}],
                            output='screen'
                        )
                    ]
                )
            )

    return acciones


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'modo',
            default_value='vision',
            choices=['vision', 'odometria', 'vision_real']
        ),
        DeclareLaunchArgument(
            'mover',
            default_value='false'
        ),
        OpaqueFunction(function=configurar)
    ])
