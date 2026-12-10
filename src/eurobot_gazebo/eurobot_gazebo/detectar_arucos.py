import cv2
import rclpy
import math

from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String


class ArucoDetection(Node):

    def __init__(self):
        super().__init__('aruco_detection')

        self.declare_parameter('robot_id', 52)
        self.robot_id = self.get_parameter('robot_id').value

        self.bridge = CvBridge()

        # Diccionario de ArUcos del tablero
        self.dictionary = cv2.aruco.getPredefinedDictionary(
            cv2.aruco.DICT_4X4_100
        )
        self.parameters = cv2.aruco.DetectorParameters_create()

        # Recibimos la imagen de la cámara
        self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        # Guardamos los publicadores de cada ArUco
        self.publicadores = {}

        # Publicamos una imagen para ver las detecciones
        self.publicador_debug = self.create_publisher(
            Image,
            '/overhead_camera/aruco_debug',
            10
        )

    def image_callback(self, msg):

        imagen = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        imagen_debug = imagen.copy()

        # Detectamos los ArUcos de la imagen
        corners, ids, _ = cv2.aruco.detectMarkers(
            imagen,
            self.dictionary,
            parameters=self.parameters
        )

        detectados = []

        if ids is not None:

            for corner, marker_id in zip(corners, ids.flatten()):

                marker_id = int(marker_id)

                # Solo usamos los ArUcos del tablero y los robots
                if marker_id not in range(20, 24) and marker_id not in range(51, 60):
                    continue

                puntos = corner[0]

                # Centro del ArUco en píxeles
                x = int(puntos[:, 0].mean())
                y = int(puntos[:, 1].mean())

                # Dibujamos el centro y el ID
                cv2.circle(imagen_debug, (x, y), 5, (0, 255, 0), -1)

                cv2.putText(
                    imagen_debug,
                    f'ID {marker_id}',
                    (x + 10, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                # Dibujamos hacia dónde mira nuestro robot
                if marker_id == self.robot_id:

                    # El frente está hacia el eje X negativo del marcador
                    izquierda_x = (puntos[0][0] + puntos[3][0]) / 2
                    izquierda_y = (puntos[0][1] + puntos[3][1]) / 2

                    frente_x = int(x + 1.5 * (izquierda_x - x))
                    frente_y = int(y + 1.5 * (izquierda_y - y))

                    # Ángulo hacia donde mira el robot en la imagen
                    angulo = math.atan2(frente_y - y, frente_x - x)

                    cv2.arrowedLine(
                        imagen_debug,
                        (x, y),
                        (frente_x, frente_y),
                        (0, 0, 255),
                        3,
                        tipLength=0.3
                    )

                # Creamos el topic si todavía no existe
                if marker_id not in self.publicadores:
                    self.publicadores[marker_id] = self.create_publisher(
                        String,
                        f'/overhead_camera/aruco_{marker_id}',
                        10
                    )

                # Publicamos las coordenadas del marcador
                mensaje = String()
                mensaje.data = f'ID: {marker_id}, X: {x}, Y: {y}'

                # El robot también publica su orientación en radianes
                if marker_id == self.robot_id:
                    mensaje.data += f', ANGULO: {angulo:.3f}'

                self.publicadores[marker_id].publish(mensaje)
                detectados.append(marker_id)

        # Eliminamos los topics de marcadores que desaparecen
        for marker_id in list(self.publicadores):
            if marker_id not in detectados:
                self.destroy_publisher(
                    self.publicadores.pop(marker_id)
                )

        # Publicamos la imagen con los centros y la flecha
        mensaje_debug = self.bridge.cv2_to_imgmsg(
            imagen_debug,
            encoding='bgr8'
        )
        mensaje_debug.header = msg.header

        self.publicador_debug.publish(mensaje_debug)


def main(args=None):

    rclpy.init(args=args)

    node = ArucoDetection()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
