import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
import random

class SimulatedAINode(Node):
    def __init__(self):
        super().__init__('simulated_ai_node')

        # Subscribe to dummy camera images
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',  # make sure it matches your dummy camera topic
            self.image_callback,
            10
        )

        # Publish classification to decision node
        self.publisher = self.create_publisher(
            String,
            '/niryo/classification',
            10
        )

        self.get_logger().info("Simulated AI node started.")

    def image_callback(self, msg):
        # Randomly classify image for testing
        classification = random.choice(['normal', 'defect'])

        # Publish classification
        output_msg = String()
        output_msg.data = classification
        self.publisher.publish(output_msg)

        self.get_logger().info(f"Published classification: {classification}")


def main(args=None):
    rclpy.init(args=args)
    node = SimulatedAINode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()