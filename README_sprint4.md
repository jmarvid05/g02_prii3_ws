# Sprint 4 — Eurobot y ArUcos

**Proyecto RII3 · Grupo G02**  
**ROS 2 Humble · Gazebo · Nav2 · OpenCV**  
**Sprint Review:** 17/12/2026

## Estado del Sprint

| Apartado | Simulación | Robot real |
|---|---|---|
| PBI 4.1 — Detección de ArUcos | Funcionando | Pendiente |
| PBI 4.2 — Navegación por odometría | Recorrido completo funcionando | Pendiente de validar |
| PBI 4.3 — Navegación visual | Recorrido completo funcionando | Pendiente |
| PBI 4.4 — Demostración | Launch de simulación preparado | Pendiente de integrar y validar |

## 1. Preparación

Desde la raíz del workspace:

```bash
cd ~/UNI/PROYECTOS3/g02_prii3_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select eurobot_gazebo --symlink-install
source install/setup.bash
```

Para las pruebas locales en simulación:

```bash
export ROS_DOMAIN_ID=181
export ROS_LOCALHOST_ONLY=1
```

## 2. Detección de ArUcos — PBI 4.1

El nodo `detectar_arucos.py` utiliza OpenCV y el diccionario `DICT_4X4_100`.

Detecta los marcadores 20, 21, 22 y 23 del tablero y los marcadores 51–59 de los robots.

Nuestro JetBot02 utiliza el **ArUco 52**.

El detector publica:

- ID y centro del marcador en píxeles.
- Orientación `ANGULO` para el ArUco 52.
- Imagen de depuración con los centros y la flecha que indica el frente del robot.

Topics principales:

```text
/overhead_camera/aruco_20
/overhead_camera/aruco_21
/overhead_camera/aruco_22
/overhead_camera/aruco_23
/overhead_camera/aruco_52
/overhead_camera/aruco_debug
```

La flecha y el sentido de giro se han comprobado en simulación. Cuando un marcador deja de detectarse, el nodo elimina su publicador correspondiente.

**Pendiente:** demostrar la detección con cámara USB real.

## 3. Navegación por odometría — PBI 4.2

El nodo `recorrer_arucos.py` utiliza Nav2, el mapa del tablero y la odometría para enviar objetivos mediante `/navigate_to_pose`.

Recorrido:

| Orden | Destino | X (m) | Y (m) |
|---|---|---:|---:|
| 1 | ArUco 20 | 0.6 | 1.4 |
| 2 | ArUco 21 | 2.4 | 1.4 |
| 3 | ArUco 22 | 0.6 | 0.6 |
| 4 | ArUco 23 | 2.4 | 0.6 |
| 5 | Centro | 1.5 | 1.0 |

El nodo espera el resultado de cada objetivo antes de enviar el siguiente.

**Simulación:** recorrido completo probado correctamente.

**Robot real:** pendiente de validar la odometría, los marcos TF y el seguimiento de la ruta.

## 4. Navegación visual — PBI 4.3

El nodo `control_visual.py` utiliza las posiciones de los ArUcos detectados por la cámara cenital.

**No utiliza Nav2 ni odometría.**

Funcionamiento:

1. Detecta el ArUco 52 del robot.
2. Detecta el ArUco de destino.
3. Calcula el error de orientación y distancia en píxeles.
4. Gira hasta encarar el objetivo.
5. Avanza corrigiendo la dirección.
6. Al llegar, pasa al siguiente objetivo.

Recorrido:

**20 → 21 → 22 → 23 → Centro**

En simulación se han comprobado:

- La dirección de avance del robot.
- El sentido de giro.
- La llegada al primer ArUco.
- El recorrido de los cuatro ArUcos.
- El regreso a la posición inicial.

Se utiliza una tolerancia de **70 píxeles** para los ArUcos y de **20 píxeles** para volver al centro.

El controlador detiene el movimiento si pierde la detección necesaria.

**Estado:** recorrido completo funcionando en simulación.

## 5. Demostración en simulación — PBI 4.4

El archivo `demo_sprint4.launch.py` permite iniciar las demostraciones desde un único launch.

### Navegación visual

```bash
ros2 launch eurobot_gazebo demo_sprint4.launch.py modo:=vision mover:=true
```

### Navegación por odometría

```bash
ros2 launch eurobot_gazebo demo_sprint4.launch.py modo:=odometria mover:=true
```

### Arranque sin movimiento

```bash
ros2 launch eurobot_gazebo demo_sprint4.launch.py modo:=vision mover:=false
```

**Pendiente:** comprobar el funcionamiento completo de estos comandos unificados antes de la entrega.

## 6. Preparación del JetBot02 real

El laboratorio I3L7 utiliza:

```bash
export ROS_DOMAIN_ID=28
export ROS_LOCALHOST_ONLY=0
```

La cámara del aula publica los marcadores mediante topics `/overhead_camera/aruco_ID`.

Para comprobar la comunicación desde el portátil:

```bash
./comprobar_camara_aula.sh
```

### Cámara y navegación visual

Launch preparado:

```bash
ros2 launch eurobot_gazebo visual_real.launch.py mover:=false
```

Este launch está preparado para procesar imágenes de la cámara, calcular el ángulo del ArUco 52 y publicar los datos de visión del grupo G02.

Topics preparados:

```text
/robot2/vision/aruco_20
/robot2/vision/aruco_21
/robot2/vision/aruco_22
/robot2/vision/aruco_23
/robot2/vision/aruco_52
/robot2/cmd_vel
```

**Pendiente de comprobar en el aula:**

- Si la cámara compartida ofrece la imagen original.
- Si podemos calcular `ANGULO` a partir de esa imagen.
- Si el controlador físico de motores escucha exclusivamente `/robot2/cmd_vel`.
- Si las velocidades y el sentido de giro funcionan correctamente en el JetBot real.

No activar `mover:=true` hasta completar esas comprobaciones.

### Software del JetBot

El launch `jetbot_g02.launch.py` está preparado para utilizar el paquete del fabricante `jetbot_pro_ros2`.

Su funcionamiento y el aislamiento de `/cmd_vel` deben comprobarse físicamente antes de utilizarlo.

El workspace actualizado se clonará desde GitHub, conservando el software del fabricante instalado en `~/ros2_ws`.

## 7. Archivos principales

| Archivo | Función |
|---|---|
| `detectar_arucos.py` | Detección de marcadores y orientación |
| `control_visual.py` | Recorrido mediante cámara |
| `recorrer_arucos.py` | Recorrido mediante Nav2 |
| `rectificar_cenital.py` | Rectificación opcional de cámara |
| `demo_sprint4.launch.py` | Demostraciones en simulación |
| `visual_real.launch.py` | Detección y control visual preparado para el aula |
| `jetbot_g02.launch.py` | Arranque previsto del robot G02 |
| `sprint4_real.launch.py` | Integración anterior con cámara USB |
| `comprobar_camara_aula.sh` | Comprobación de la cámara compartida |

## 8. Entrega

El código final debe estar consolidado en la rama `main` del repositorio GitHub.

Antes de la entrega se deben:

- Validar los recorridos con el JetBot real.
- Comprobar el launch único de demostración.
- Actualizar los README con los comandos definitivos.
- Preparar la presentación técnica y las demostraciones funcionales.

**Fecha de revisión: 17 de diciembre de 2026.**