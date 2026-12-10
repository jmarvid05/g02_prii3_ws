import json
import math
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist


class ControlVisualReal(Node):

    def __init__(self):
        super().__init__('control_visual_real')

        self.declare_parameter('solo_primero', True)
        primero = self.get_parameter('solo_primero').value

        # Ruta que queremos recorrer
        self.ruta = [20] if primero else [20, 21, 22, 23, 'centro']
        self.indice = 0

        self.robot = None
        self.fijos = {}
        self.ultimo_robot = 0
        self.estado = 'inicio'
        self.offset = 0.0
        self.camara_perdida = False

        # Recibimos los ArUcos de la cámara del aula
        self.suscripciones = []

        for identificador in [20, 21, 22, 23, 53]:
            sub = self.create_subscription(
                String,
                f'/overhead_camera/aruco_{identificador}',
                lambda msg, i=identificador: self.recibir(msg, i),
                10
            )
            self.suscripciones.append(sub)

        # Controlamos únicamente nuestro JetBot
        self.pub = self.create_publisher(
            Twist, '/robot2/cmd_vel', 10
        )

        self.create_timer(0.1, self.controlar)
        self.get_logger().info('Control visual real preparado')

    def recibir(self, msg, identificador):
        try:
            datos = json.loads(msg.data)
            x = float(datos['x'])
            y = float(datos['y'])

            if identificador == 53:
                self.robot = (x, y, float(datos['yaw']))
                self.ultimo_robot = time.monotonic()
            else:
                self.fijos[identificador] = (x, y)

        except (ValueError, KeyError, TypeError):
            pass

    def detener(self):
        self.pub.publish(Twist())

    def fallo(self, mensaje):
        self.detener()
        self.estado = 'fin'
        self.get_logger().error(mensaje)

    def controlar(self):
        if self.estado == 'fin':
            self.detener()
            return

        # Esperamos a recibir los ArUcos
        if self.robot is None or len(self.fijos) < 4:
            self.detener()
            return

        ahora = time.monotonic()

        # Si perdemos la cámara, paramos
        # Si perdemos el ArUco 53, esperamos a recuperarlo
        if ahora - self.ultimo_robot > 1.0:
            self.detener()

            if not self.camara_perdida:
                self.get_logger().warn('ArUco 53 perdido. Buscando...')
                self.camara_perdida = True

            return

        # Cuando vuelve a detectarse, continuamos
        if self.camara_perdida:
            self.camara_perdida = False
            self.get_logger().info('ArUco 53 recuperado. Continuamos la ruta')

            if self.estado == 'calibrar':
                self.estado = 'inicio'
                return
            
        x, y, yaw = self.robot

        if self.estado == 'inicio':
            # Comenzamos desde el centro del tablero
            if math.hypot(x - 1.5, y - 1.0) > 0.30:
                self.fallo('Coloca el robot en el centro y reinicia')
                return

            self.inicio = (x, y)
            self.tiempo = ahora
            self.estado = 'calibrar'
            self.get_logger().info('Calibrando dirección de avance')
            return

        if self.estado == 'calibrar':
            # Avanzamos un poco para conocer el frente del robot
            if ahora - self.tiempo < 0.9:
                velocidad = Twist()
                velocidad.linear.x = 0.06
                self.pub.publish(velocidad)
                return

            self.detener()

            if ahora - self.tiempo < 1.3:
                return

            dx = x - self.inicio[0]
            dy = y - self.inicio[1]

            if math.hypot(dx, dy) < 0.02:
                self.fallo('No se detectó avance suficiente')
                return

            # Calculamos la orientación del robot
            direccion = math.atan2(dy, dx)
            self.offset = math.atan2(
                math.sin(direccion - yaw),
                math.cos(direccion - yaw)
            )

            self.estado = 'ruta'
            self.get_logger().info('Calibración completada')

        objetivo = self.ruta[self.indice]

        # Buscamos las coordenadas del destino
        if objetivo == 'centro':
            # Volvemos al centro con 7 cm de tolerancia
            destino_x, destino_y = 1.5, 1.0
            tolerancia = 0.02
        else:
            # Nos acercamos a 7 cm del centro del ArUco
            destino_x, destino_y = self.fijos[objetivo]
            tolerancia = 0.02

        dx = destino_x - x
        dy = destino_y - y
        distancia = math.hypot(dx, dy)

        # Comprobamos si hemos llegado
        if distancia < tolerancia:
            self.detener()
            self.get_logger().info(f'Destino {objetivo} alcanzado')

            self.indice += 1

            if self.indice == len(self.ruta):
                self.estado = 'fin'
                self.get_logger().info('¡Recorrido completado!')
            else:
                self.get_logger().info(
                    f'Siguiente destino: {self.ruta[self.indice]}'
                )
            return

        # Calculamos el error de orientación
        rumbo = math.atan2(dy, dx)
        frente = yaw + self.offset

        error = math.atan2(
            math.sin(rumbo - frente),
            math.cos(rumbo - frente)
        )

        velocidad = Twist()

        # Giramos para encarar el objetivo
        velocidad.angular.z = max(
            -0.3,
            min(0.3, error)
        )

        # Avanzamos cuando estamos orientados
        # Vamos rápido cuando estamos lejos y frenamos al llegar
        if abs(error) < 0.25:

            velocidad.linear.x = min(
                0.25,
                max(0.025, 0.50 * (distancia - tolerancia))
            )

        self.pub.publish(velocidad)


def main():
    rclpy.init()
    nodo = ControlVisualReal()

    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            nodo.detener()

        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
