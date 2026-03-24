import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32, String
from cv_bridge import CvBridge

import torch
import torch.nn.functional as F
import os

from .model import ResnetAutoEncoder
from .preprocessing import transform
from ament_index_python.packages import get_package_share_directory
import yaml


class AnomalyInferenceNode(Node):

    def __init__(self):
        super().__init__('anomaly_inference_node')

        self.bridge = CvBridge()

        # Get package share path
        pkg_path = get_package_share_directory('niryo_ai')

        # Load parameters from YAML
        yaml_file = os.path.join(pkg_path, 'config', 'ai_params.yaml')
        with open(yaml_file, 'r') as f:
            params = yaml.safe_load(f)

        model_file = params.get('model_file', 'bottle_resnet18_2.pth')
        self.threshold = params.get('threshold', 0.0123)

        model_path = os.path.join(pkg_path, 'models', model_file)

        # Device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.get_logger().info(f'Using device: {self.device}')

        # Load model
        self.model = ResnetAutoEncoder().to(self.device)
        self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        self.model.eval()
        self.get_logger().info(f'Model loaded: {model_file}')

        # Subscribers
        self.subscription = self.create_subscription(
            Image,
            '/niryo/image_raw',
            self.image_callback,
            10
        )

        # Publishers
        self.score_pub = self.create_publisher(Float32, '/niryo/anomaly_score', 10)
        self.class_pub = self.create_publisher(String, '/niryo/classification', 10)

        self.get_logger().info("Anomaly inference node started.")

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'CV bridge error: {e}')
            return

        input_tensor = transform(cv_image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            reconstruction = self.model(input_tensor)
            loss = F.mse_loss(reconstruction, input_tensor)
            score = loss.item()

        # Publish anomaly score
        score_msg = Float32()
        score_msg.data = score
        self.score_pub.publish(score_msg)

        # Classification based on threshold
        class_msg = String()
        if score > self.threshold:
            class_msg.data = "defect"
        else:
            class_msg.data = "normal"
        self.class_pub.publish(class_msg)

        self.get_logger().info(f"Score: {score:.6f} → {class_msg.data}")


def main(args=None):
    rclpy.init(args=args)
    node = AnomalyInferenceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()