from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_path = get_package_share_directory('niryo_description')
    urdf_path = os.path.join(pkg_path, 'urdf', 'niryo_ned2.urdf.xacro')
    
    # Wrap Command in ParameterValue with value_type=str
    robot_description = ParameterValue(
        Command(['xacro ', urdf_path]),
        value_type=str
    )
    
    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description
            }]
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher'
        )
    ])