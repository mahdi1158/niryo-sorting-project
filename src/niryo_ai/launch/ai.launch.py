from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_share = get_package_share_directory('niryo_ai')
    yaml_file = os.path.join(pkg_share, 'config', 'ai_params.yaml')

    return LaunchDescription([
        # AI Node
        Node(
            package='niryo_ai',
            executable='anomaly_node',
            name='anomaly_inference_node',
            parameters=[yaml_file],
            output='screen'
        ),

        # Decision Node
        Node(
            package='niryo_ai',
            executable='decision_node',
            name='niryo_decision_node',
            parameters=[yaml_file],
            output='screen'
        ),
    ])