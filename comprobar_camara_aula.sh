#!/bin/bash

source /opt/ros/humble/setup.bash

# Red ROS 2 del aula I3L7
export ROS_DOMAIN_ID=28
export ROS_LOCALHOST_ONLY=0

ros2 daemon stop

# Topics publicados por la cámara
echo "=== TOPICS DE CAMARA ==="
ros2 topic list -t | grep overhead_camera

# Datos de nuestro ArUco 52
echo "=== ARUCO 52 ==="
timeout 8s ros2 topic echo --once /overhead_camera/aruco_52

# Comprobamos si podemos recibir imágenes
echo "=== IMAGENES DISPONIBLES ==="
ros2 topic list -t | grep -E 'sensor_msgs/msg/Image|sensor_msgs/msg/CompressedImage'
