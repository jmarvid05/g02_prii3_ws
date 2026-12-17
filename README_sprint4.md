# Sprint 4 — Eurobot y ArUcos

**Proyecto RII3 · Grupo G02**
**ROS 2 Humble · Gazebo · Nav2 · OpenCV**
**Sprint Review:** 17/12/2026

## Estado del Sprint

| Apartado | Simulación | Robot real |
|---|---|---|
| PBI 4.1 — Detección de ArUcos | Funcionando | Cámara del aula comprobada |
| PBI 4.2 — Navegación por odometría | Recorrido completo funcionando | Pendiente de validar |
| PBI 4.3 — Navegación visual | Recorrido completo funcionando | Pruebas parciales realizadas |
| PBI 4.4 — Demostración | Launch único probado en simulación | Modo visual real integrado, pendiente de validar |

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

En simulación utilizamos el **ArUco 52** y en las pruebas reales el **53**.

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

**Robot real:** usamos la cámara cenital compartida por Wi-Fi.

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

**Verificado:** las dos modalidades completaron el recorrido en simulación.


## 6. Navegación con el JetBot real

**Robot:** 192.168.111.235
**ArUco:** 53
**ROS_DOMAIN_ID:** 28
**Motores:** `/robot2/cmd_vel`

La cámara cenital del aula publica la posición y
orientación de los ArUcos 20, 21, 22, 23 y 53.

### Arranque del JetBot

```bash
ros2 launch eurobot_gazebo jetbot_g02.launch.py
```

### Navegación visual real

Desde el portátil, con ROS configurado en el dominio 28:

```bash
ros2 launch eurobot_gazebo demo_sprint4.launch.py modo:=vision_real mover:=true
```

El controlador utiliza los datos de la cámara
para recorrer 20 → 21 → 22 → 23 → Centro.

Si pierde el ArUco 53, detiene el movimiento
y espera a recuperar la detección.

**Estado:** navegación visual real probada parcialmente.
El recorrido completo desde el launch está pendiente
de validar.

### Navegación por odometría

Recorrido completo validado en simulación con Nav2.
Pendiente de validar completamente en el JetBot real.


## 7. Archivos principales

| Archivo | Función |
|---|---|
| `detectar_arucos.py` | Detección de marcadores y orientación |
| `control_visual.py` | Recorrido visual en simulación |
| `control_visual_real.py` | Recorrido visual real con la cámara del aula |
| `recorrer_arucos.py` | Recorrido mediante Nav2 |
| `rectificar_cenital.py` | Rectificación opcional de cámara |
| `demo_sprint4.launch.py` | Visión y odometría simuladas y visión real |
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