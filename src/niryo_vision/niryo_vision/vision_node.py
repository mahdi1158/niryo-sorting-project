import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class NiryoVisionNode(Node):

    def __init__(self):
        super().__init__('niryo_vision_node')

        # 🔁 Subscribe to camera (CHANGE LATER when robot is connected)
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',  # 🔥 replace later with real Niryo topic
            self.callback,
            10
        )

        # 📤 Publish to AI
        self.publisher = self.create_publisher(
            Image,
            '/niryo/image_raw',
            10
        )

        self.get_logger().info("Vision node started.")

    def callback(self, msg):
        # For now: just forward the image
        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = NiryoVisionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()