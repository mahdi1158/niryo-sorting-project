from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory
import os
import yaml


def load_yaml(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)
    print(f"Loading YAML from: {absolute_file_path}")
    with open(absolute_file_path, 'r') as file:
        content = yaml.safe_load(file)
        print(f"YAML content: {content}")
        return content


def generate_launch_description():
    # Paths
    moveit_config_pkg = get_package_share_directory('niryo_moveit')
    description_pkg = get_package_share_directory('niryo_description')
    
    urdf_path = os.path.join(description_pkg, 'urdf', 'niryo_ned2.urdf.xacro')
    srdf_path = os.path.join(moveit_config_pkg, 'config', 'niryo_ned2.srdf')
    
    # Robot description
    robot_description_content = ParameterValue(
        Command(['xacro ', urdf_path, ' use_gazebo:=false']),
        value_type=str
    )
    robot_description = {'robot_description': robot_description_content}
    
    # SRDF
    with open(srdf_path, 'r') as file:
        robot_description_semantic = {'robot_description_semantic': file.read()}
    
    # Kinematics
    print("\n=== Loading kinematics.yaml ===")
    kinematics_yaml = load_yaml('niryo_moveit', 'config/kinematics.yaml')
    
    # Planning
    print("\n=== Loading ompl_planning.yaml ===")
    ompl_planning_yaml = load_yaml('niryo_moveit', 'config/ompl_planning.yaml')
    
    # Controllers
    print("\n=== Loading moveit_controllers.yaml ===")
    moveit_controllers = load_yaml('niryo_moveit', 'config/moveit_controllers.yaml')
    
    print("\n=== Final parameter structure ===")
    print(f"ompl_planning_yaml keys: {ompl_planning_yaml.keys() if ompl_planning_yaml else 'EMPTY'}")
    
    # Move group parameters
    move_group_params = [
        robot_description,
        robot_description_semantic,
        {'robot_description_kinematics': kinematics_yaml},
        ompl_planning_yaml,
        moveit_controllers,
        {
            'publish_planning_scene': True,
            'publish_geometry_updates': True,
            'publish_state_updates': True,
            'publish_transforms_updates': True,
        }
    ]
    
    # Nodes
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )
    
    move_group = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=move_group_params,
    )
    
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        parameters=[robot_description, robot_description_semantic]
    )
    
    return LaunchDescription([
        robot_state_publisher,
        move_group,
        rviz
    ])