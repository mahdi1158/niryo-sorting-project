import time

# 🔥 Uncomment for real robot
# from pyniryo import NiryoRobot

class NiryoStateMachine:
    """
    State Machine for Niryo robot pick-and-place operations.
    Handles states: IDLE, MOVE_TO_PICK, PICK, PLACE_NORMAL, PLACE_DEFECT, HOME
    """

    def __init__(self):
        # 🔥 Real robot initialization
        # self.robot = NiryoRobot("192.168.0.10")
        # self.robot.calibrate_auto()

        self.state = "IDLE"
        self.busy = False

        # Predefined poses (example coordinates, replace with real robot poses)
        self.home_pose = [0.0, 0.0, 0.3, 0, 0, 0]
        self.pick_pose = [0.2, 0.0, 0.1, 0, 0, 0]
        self.normal_bin_pose = [0.4, -0.2, 0.1, 0, 0, 0]
        self.defect_bin_pose = [0.4, 0.2, 0.1, 0, 0, 0]

    def execute(self, classification: str):
        """
        Main executor: runs through the full pick & place cycle
        """
        if self.busy:
            print("[STATE_MACHINE] Robot is busy. Skipping execution.")
            return

        self.busy = True

        self.move_to_pick()
        self.pick()

        if classification.lower() == "defect":
            self.place_defect()
        else:
            self.place_normal()

        self.go_home()

        self.busy = False

    # ---------------- State Actions ---------------- #

    def move_to_pick(self):
        self.state = "MOVE_TO_PICK"
        print("[STATE_MACHINE] Moving to pick position...")
        time.sleep(1)
        # 🔹 Real robot: self.robot.move_pose(*self.pick_pose)

    def pick(self):
        self.state = "PICK"
        print("[STATE_MACHINE] Picking object...")
        time.sleep(1)
        # 🔹 Real robot: self.robot.pick_with_gripper()

    def place_normal(self):
        self.state = "PLACE_NORMAL"
        print("[STATE_MACHINE] Placing NORMAL object...")
        time.sleep(1)
        # 🔹 Real robot: self.robot.move_pose(*self.normal_bin_pose)
        # 🔹 Real robot: self.robot.release_with_gripper()

    def place_defect(self):
        self.state = "PLACE_DEFECT"
        print("[STATE_MACHINE] Placing DEFECT object...")
        time.sleep(1)
        # 🔹 Real robot: self.robot.move_pose(*self.defect_bin_pose)
        # 🔹 Real robot: self.robot.release_with_gripper()

    def go_home(self):
        self.state = "HOME"
        print("[STATE_MACHINE] Returning to home position...")
        time.sleep(1)
        # 🔹 Real robot: self.robot.move_pose(*self.home_pose)
        self.state = "IDLE"
