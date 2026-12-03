"""Rectifica el video de la camara cenital usando CameraModel.yml.

Requiere la resolucion original usada para calibrar la camara.
Publica /overhead_camera/image_rect a partir de /overhead_camera/image_raw.
"""

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class RectificarCenital(Node):
    def __init__(self):
        super().__init__('rectificar_cenital')

        self.declare_parameter('calibracion', '')
        self.declare_parameter('calib_ancho', 0)
        self.declare_parameter('calib_alto', 0)

        archivo = self.get_parameter('calibracion').value
        self.ancho_original = self.get_parameter('calib_ancho').value
        self.alto_original = self.get_parameter('calib_alto').value

        if self.ancho_original <= 0 or self.alto_original <= 0:
            raise ValueError('Indica calib_ancho y calib_alto de las fotos de calibracion')

        fs = cv2.FileStorage(archivo, cv2.FILE_STORAGE_READ)
        if not fs.isOpened():
            raise RuntimeError(f'No se puede abrir la calibracion: {archivo}')
        self.k = fs.getNode('cameraMatrix').mat()
        self.d = fs.getNode('distCoeffs').mat()
        fs.release()
        if self.k is None or self.d is None:
            raise RuntimeError('Faltan cameraMatrix o distCoeffs en el YAML')

        self.bridge = CvBridge()
        self.publicador = self.create_publisher(Image, '/overhead_camera/image_rect', 10)
        self.create_subscription(Image, '/overhead_camera/image_raw', self.callback, 10)
        self.get_logger().info('Rectificando /overhead_camera/image_raw -> /overhead_camera/image_rect')

    def callback(self, msg):
        imagen = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        alto, ancho = imagen.shape[:2]
        k = self.k.copy()
        k[0, :] *= ancho / self.ancho_original
        k[1, :] *= alto / self.alto_original
        rectificada = cv2.undistort(imagen, k, self.d)

        salida = self.bridge.cv2_to_imgmsg(rectificada, encoding='bgr8')
        salida.header = msg.header
        self.publicador.publish(salida)


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = RectificarCenital()
        rclpy.spin(node)
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
