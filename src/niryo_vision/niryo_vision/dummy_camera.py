import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class DummyCameraNode(Node):

    def __init__(self):
        super().__init__('dummy_camera_node')

        self.publisher = self.create_publisher(Image, '/camera/image_raw', 10)
        self.bridge = CvBridge()

        self.normal_img = cv2.imread('/home/mahdi/good')
        self.defect_img = cv2.imread('/home/mahdi/broken')

        self.toggle = True

        self.timer = self.create_timer(2.0, self.publish_image)

        self.get_logger().info("Smart dummy camera started.")

    def publish_image(self):

        if self.toggle:
            img = self.normal_img
            label = "NORMAL"
        else:
            img = self.defect_img
            label = "DEFECT"

        self.toggle = not self.toggle

        msg = self.bridge.cv2_to_imgmsg(img, encoding='bgr8')
        self.publisher.publish(msg)

        self.get_logger().info(f"Publishing {label} object")


def main(args=None):
    rclpy.init(args=args)
    node = DummyCameraNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()