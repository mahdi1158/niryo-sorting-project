#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import time

class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')
        self.action_client = ActionClient(
            self, 
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )
        
    def move_to_position(self, positions, duration_sec=3.0):
        """Move robot to target joint positions"""
        goal_msg = FollowJointTrajectory.Goal()
        
        # Set joint names
        goal_msg.trajectory.joint_names = [
            'joint_1', 'joint_2', 'joint_3', 
            'joint_4', 'joint_5', 'joint_6'
        ]
        
        # Create trajectory point
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=int(duration_sec))
        
        goal_msg.trajectory.points = [point]
        
        # Send goal
        self.action_client.wait_for_server()
        self.get_logger().info(f'Moving to: {positions}')
        
        send_goal_future = self.action_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_goal_future)
        
        goal_handle = send_goal_future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected!')
            return False
            
        self.get_logger().info('Goal accepted, waiting for result...')
        
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        
        return True

def main():
    rclpy.init()
    controller = RobotController()
    
    # Example movements
    positions = [
        [0.0, -0.5, 0.5, 0.0, 0.5, 0.0],  # Home position
        [0.5, -0.3, 0.3, 0.0, 0.3, 0.0],  # Pick position
        [-0.5, -0.3, 0.3, 0.0, 0.3, 0.0], # Place position
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],   # Rest position
    ]
    
    for i, pos in enumerate(positions):
        controller.get_logger().info(f'=== Movement {i+1}/{len(positions)} ===')
        success = controller.move_to_position(pos, duration_sec=3.0)
        if success:
            controller.get_logger().info('Movement complete!')
        time.sleep(0.5)  # Small pause between movements
        
    controller.get_logger().info('All movements complete!')
    controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()