"""Sprint 4: camara USB + ArUcos; rectificacion opcional para la camara cenital.

El movimiento del robot real esta DESACTIVADO por defecto; requiere Nav2 y TF
correctamente preparados en el robot real antes de usar mover_robot:=true.
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    modelo = os.path.join(
        get_package_share_directory('eurobot_gazebo'),
        'config', 'CameraModel.yml'
    )

    def detector(remap, condition):
        return Node(
            package='eurobot_gazebo',
            executable='detectar_arucos',
            name='detectar_arucos',
            output='screen',
            parameters=[{'use_sim_time': False}],
            remappings=[('/camera/image_raw', remap)],
            condition=condition,
        )

    return LaunchDescription([
        DeclareLaunchArgument('dispositivo', default_value='/dev/video0'),
        DeclareLaunchArgument('rectificar', default_value='false'),
        DeclareLaunchArgument('calib_ancho', default_value='0'),
        DeclareLaunchArgument('calib_alto', default_value='0'),
        DeclareLaunchArgument('mover_robot', default_value='false'),

        Node(
            package='v4l2_camera',
            executable='v4l2_camera_node',
            name='camara_cenital',
            output='screen',
            parameters=[{'video_device': LaunchConfiguration('dispositivo')}],
            remappings=[('/image_raw', '/overhead_camera/image_raw')],
        ),

        Node(
            package='eurobot_gazebo',
            executable='rectificar_cenital',
            name='rectificar_cenital',
            output='screen',
            parameters=[{
                'calibracion': modelo,
                'calib_ancho': ParameterValue(LaunchConfiguration('calib_ancho'), value_type=int),
                'calib_alto': ParameterValue(LaunchConfiguration('calib_alto'), value_type=int),
            }],
            condition=IfCondition(LaunchConfiguration('rectificar')),
        ),

        # Modo sin rectificar, apto para la webcam del portatil.
        detector('/overhead_camera/image_raw',
                 UnlessCondition(LaunchConfiguration('rectificar'))),

        # Modo cenital: detectar sobre la imagen corregida.
        detector('/overhead_camera/image_rect',
                 IfCondition(LaunchConfiguration('rectificar'))),

        # NO activa Nav2 ni controladores del robot; movimiento desactivado por defecto.
        Node(
            package='eurobot_gazebo',
            executable='recorrer_arucos',
            name='recorrer_arucos',
            output='screen',
            parameters=[{'use_sim_time': False}],
            condition=IfCondition(LaunchConfiguration('mover_robot')),
        ),
    ])
