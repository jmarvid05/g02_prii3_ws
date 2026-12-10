
import math
import rclpy

from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist


class ControlVisual(Node):

    def __init__(self):
        super().__init__('control_visual')

        # Ruta que queremos recorrer
        self.ruta = [20, 21, 22, 23, 'centro']
        self.indice = 0
        self.terminado = False

        # Posición del robot y punto donde empieza
        self.declare_parameter('robot_id', 52)
        self.robot_id = self.get_parameter('robot_id').value

        self.robot = None
        self.centro_inicial = None
        self.ultimo_robot = 0

        # Guardamos las posiciones de los ArUcos
        self.arucos = {}

        # Recibimos la posición y orientación del JetBot
        self.create_subscription(
            String,
            f'/overhead_camera/aruco_{self.robot_id}',
            self.recibir_robot,
            10
        )

        # Recibimos los cuatro ArUcos del tablero
        for marker_id in range(20, 24):
            self.create_subscription(
                String,
                f'/overhead_camera/aruco_{marker_id}',
                lambda msg, mid=marker_id: self.recibir_aruco(msg, mid),
                10
            )

        # Publicamos las velocidades del robot
        self.publicador = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        # Actualizamos el movimiento diez veces por segundo
        self.create_timer(0.1, self.controlar)

        self.get_logger().info(
            'Empezamos la ruta: 20, 21, 22, 23 y centro'
        )

    def leer_datos(self, msg):
        # Convertimos el mensaje recibido en números
        return {
            clave.strip(): float(valor)
            for clave, valor in (
                campo.split(':') for campo in msg.data.split(',')
            )
        }

    def recibir_robot(self, msg):
        datos = self.leer_datos(msg)

        self.robot = (
            datos['X'],
            datos['Y'],
            datos['ANGULO']
        )

        self.ultimo_robot = self.get_clock().now().nanoseconds

        # Guardamos la posición inicial para volver al centro
        if self.centro_inicial is None:
            self.centro_inicial = (
                datos['X'],
                datos['Y']
            )
            self.get_logger().info(
                f'Centro inicial: {self.centro_inicial}'
            )

    def recibir_aruco(self, msg, marker_id):
        datos = self.leer_datos(msg)

        # Guardamos las coordenadas y cuándo se detectó
        self.arucos[marker_id] = (
            datos['X'],
            datos['Y'],
            self.get_clock().now().nanoseconds
        )

    def detener(self):
        # Enviamos velocidad cero
        self.publicador.publish(Twist())

    def controlar(self):
        if self.terminado:
            return

        ahora = self.get_clock().now().nanoseconds

        # Si perdemos de vista al robot, nos detenemos
        if self.robot is None:
            self.detener()
            return

        if ahora - self.ultimo_robot > 1_000_000_000:
            self.detener()
            return

        objetivo = self.ruta[self.indice]

        if objetivo == 'centro':

            # Volvemos al punto donde empezó el robot
            if self.centro_inicial is None:
                self.detener()
                return

            destino_x, destino_y = self.centro_inicial

        else:

            # Esperamos si no vemos el ArUco de destino
            if objetivo not in self.arucos:
                self.detener()
                return

            if ahora - self.arucos[objetivo][2] > 1_000_000_000:
                self.detener()
                return

            destino_x, destino_y, _ = self.arucos[objetivo]

        x, y, angulo = self.robot

        # Calculamos la distancia al objetivo en píxeles
        dx = destino_x - x
        dy = destino_y - y
        distancia = math.hypot(dx, dy)

        # Para volver al centro queremos mayor precisión
        tolerancia = 20 if objetivo == 'centro' else 70

        # Cuando llegamos, pasamos al siguiente destino
        if distancia < tolerancia:
            self.detener()

            self.get_logger().info(
                f'Destino {objetivo} alcanzado'
            )

            self.indice += 1

            if self.indice == len(self.ruta):
                self.terminado = True
                self.get_logger().info('¡Ruta completa!')
            else:
                self.get_logger().info(
                    f'Siguiente destino: {self.ruta[self.indice]}'
                )

            return

        # Calculamos hacia dónde tiene que mirar el robot
        rumbo = math.atan2(dy, dx)

        # Diferencia entre el rumbo deseado y el actual
        error = math.atan2(
            math.sin(rumbo - angulo),
            math.cos(rumbo - angulo)
        )

        velocidad = Twist()

        # Corregimos el sentido de giro de la imagen
        velocidad.angular.z = max(
            -0.4,
            min(0.4, -0.8 * error)
        )

        # Avanzamos despacio cuando estamos bien orientados
        if abs(error) < 0.2:
            velocidad.linear.x = min(
                0.07,
                0.00015 * distancia
            )

        # Enviamos el movimiento al robot
        self.publicador.publish(velocidad)


def main(args=None):
    rclpy.init(args=args)

    nodo = ControlVisual()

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
