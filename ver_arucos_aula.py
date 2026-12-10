import cv2
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class VerArucos(Node):

    def __init__(self):
        super().__init__('ver_arucos_aula')

        self.bridge = CvBridge()

        # Diccionario utilizado en el tablero Eurobot
        self.diccionario = cv2.aruco.getPredefinedDictionary(
            cv2.aruco.DICT_4X4_100
        )
        self.parametros = cv2.aruco.DetectorParameters_create()

        self.create_subscription(
            Image,
            '/overhead_camera/image',
            self.mostrar,
            qos_profile_sensor_data
        )

    def mostrar(self, msg):
        imagen = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        # Detectamos los marcadores sobre esta misma imagen
        esquinas, ids, _ = cv2.aruco.detectMarkers(
            imagen,
            self.diccionario,
            parameters=self.parametros
        )

        if ids is not None:
            for puntos, identificador in zip(esquinas, ids.flatten()):
                identificador = int(identificador)

                if identificador not in [20, 21, 22, 23, 53]:
                    continue

                centro = puntos[0].mean(axis=0)
                x, y = int(centro[0]), int(centro[1])

                cv2.circle(imagen, (x, y), 12, (255, 150, 50), 3)
                cv2.putText(
                    imagen, f'ArUco {identificador}',
                    (x + 15, y - 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (255, 150, 50), 2
                )

        # Ajustamos la imagen a la pantalla
        if imagen.shape[1] > 1100:
            escala = 1100 / imagen.shape[1]
            imagen = cv2.resize(
                imagen, None, fx=escala, fy=escala
            )

        cv2.imshow('Camara Eurobot - Grupo G02', imagen)
        cv2.waitKey(1)


rclpy.init()
nodo = VerArucos()

try:
    rclpy.spin(nodo)
except KeyboardInterrupt:
    pass
finally:
    cv2.destroyAllWindows()
    nodo.destroy_node()
    rclpy.shutdown()
