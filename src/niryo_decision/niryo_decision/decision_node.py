import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import time

# Try importing robot API
try:
    from pyniryo import NiryoRobot
    ROBOT_AVAILABLE = True
except:
    print("pyniryo not found → running in SIMULATION mode")
    ROBOT_AVAILABLE = False


class NiryoDecisionNode(Node):

    def __init__(self):
        super().__init__('niryo_decision_node')

        # 🔥 CONFIG
        self.use_robot = False  # 👉 CHANGE TO True when robot is available
        self.robot_ip = "192.168.0.10"

        # Subscriber
        self.subscription = self.create_subscription(
            String,
            '/niryo/classification',
            self.callback,
            10
        )

        self.busy = False

        # 🔥 Robot init
        if self.use_robot and ROBOT_AVAILABLE:
            try:
                self.robot = NiryoRobot(self.robot_ip)
                self.robot.calibrate_auto()

                # Define poses (UPDATE LATER)
                self.home_pose = [0, 0, 0, 0, 0, 0]
                self.pick_pose = [0.2, 0, 0.1, 0, 1.57, 0]
                self.place_normal_pose = [0.2, 0.2, 0.1, 0, 1.57, 0]
                self.place_defect_pose = [0.2, -0.2, 0.1, 0, 1.57, 0]

                self.get_logger().info("Robot connected and calibrated")

            except Exception as e:
                self.get_logger().error(f"Robot connection failed: {e}")
                self.use_robot = False
        else:
            self.get_logger().info("Running in SIMULATION mode")

    def callback(self, msg):

        if self.busy:
            return

        self.busy = True

        classification = msg.data
        self.get_logger().info(f"[Decision] Received: {classification}")

        self.process_object(classification)

        time.sleep(2)
        self.busy = False

    # ---------------- MAIN PROCESS ---------------- #

    def process_object(self, classification):

        if self.use_robot:
            self.robot_pick_and_place(classification)
        else:
            self.simulate_pick_and_place(classification)

    # ---------------- SIMULATION ---------------- #

    def simulate_pick_and_place(self, classification):

        self.get_logger().info("Sim: Moving to pick...")
        time.sleep(1)

        self.get_logger().info("Sim: Picking object...")
        time.sleep(1)

        if classification == "defect":
            self.get_logger().info("Sim: Placing DEFECT object")
        else:
            self.get_logger().info("Sim: Placing NORMAL object")

        time.sleep(1)

        self.get_logger().info("Sim: Returning home")
        time.sleep(1)

    # ---------------- REAL ROBOT ---------------- #

    def robot_pick_and_place(self, classification):

        try:
            self.robot.move_pose(self.pick_pose)
            self.robot.close_gripper()

            if classification == "defect":
                self.robot.move_pose(self.place_defect_pose)
            else:
                self.robot.move_pose(self.place_normal_pose)

            self.robot.open_gripper()
            self.robot.move_pose(self.home_pose)

        except Exception as e:
            self.get_logger().error(f"Robot error: {e}")

    # ---------------- CLEANUP ---------------- #

    def destroy_node(self):
        if self.use_robot and ROBOT_AVAILABLE:
            try:
                self.robot.close_connection()
            except:
                pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = NiryoDecisionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()