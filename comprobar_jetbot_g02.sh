#!/bin/bash

# Cargamos ROS 2 y los paquetes del JetBot
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
source ~/g02_prii3_ws/install/setup.bash

# Configuración de la red del aula
export ROS_DOMAIN_ID=28
export ROS_LOCALHOST_ONLY=0

echo "=== SOFTWARE DEL JETBOT ==="
ros2 pkg prefix jetbot_pro_ros2

echo "=== MOTORES DEL GRUPO G02 ==="
ros2 topic info /robot2/cmd_vel --verbose

echo "=== COMPROBAR TOPIC GLOBAL ==="
ros2 topic info /cmd_vel --verbose

echo "=== CAMARA DEL AULA ==="
ros2 topic list -t | grep overhead_camera

echo "=== ARUCO 52 ==="
timeout 8s ros2 topic echo --once /overhead_camera/aruco_53

echo "=== FIN DE COMPROBACIONES ==="
