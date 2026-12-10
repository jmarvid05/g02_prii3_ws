from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # Topics exclusivos del grupo G02
    ids = [20, 21, 22, 23] + list(range(51, 60))

    remapeos = [
        (f'/overhead_camera/aruco_{i}', f'/robot2/vision/aruco_{i}')
        for i in ids
    ]

    return LaunchDescription([

        # Imagen que recibimos de la cámara
        DeclareLaunchArgument(
            'imagen',
            default_value='/overhead_camera/image_raw'
        ),

        # Por seguridad no movemos el robot al arrancar
        DeclareLaunchArgument('mover', default_value='false'),

        # Detectamos los ArUcos y calculamos su orientación
        Node(
            package='eurobot_gazebo',
            executable='detectar_arucos',
            name='detector_g02',
            output='screen',
            parameters=[{'use_sim_time': False, 'robot_id': 53}],
            remappings=[
                ('/camera/image_raw', LaunchConfiguration('imagen')),
                ('/overhead_camera/aruco_debug', '/robot2/vision/debug')
            ] + remapeos
        ),

        # Control visual, solo cuando lo activemos
        Node(
            package='eurobot_gazebo',
            executable='control_visual',
            name='control_visual_g02',
            output='screen',
            parameters=[{'use_sim_time': False, 'robot_id': 53}],
            remappings=remapeos + [
                ('/cmd_vel', '/robot2/cmd_vel')
            ],
            condition=IfCondition(LaunchConfiguration('mover'))
        )
    ])
