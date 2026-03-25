from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.conditions import IfCondition
from ament_index_python.packages import get_package_share_directory
import os
import yaml
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue


def load_yaml(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)
    
    try:
        with open(absolute_file_path, 'r') as file:
            return yaml.safe_load(file)
    except EnvironmentError:
        return None


def launch_setup(context, *args, **kwargs):
    # Package paths
    moveit_config_pkg = FindPackageShare('niryo_moveit')
    description_pkg = FindPackageShare('niryo_description')
    
    # URDF/xacro file path
    urdf_path = PathJoinSubstitution([
        description_pkg,
        'urdf',
        'niryo_ned2.urdf.xacro'
    ])
    
    # Generate robot description
    robot_description_content = ParameterValue(
        Command(['xacro ', urdf_path]),
        value_type=str
    )
    
    robot_description = {'robot_description': robot_description_content}
    
    # SRDF file path
    srdf_path = PathJoinSubstitution([
        moveit_config_pkg,
        'config',
        'niryo_ned2.srdf'
    ])
    
    # Read SRDF
    with open(srdf_path.perform(context), 'r') as file:
        robot_description_semantic_content = file.read()
    
    robot_description_semantic = {
        'robot_description_semantic': robot_description_semantic_content
    }
    
    # Kinematics config
    kinematics_yaml = load_yaml('niryo_moveit', 'config/kinematics.yaml')
    robot_description_kinematics = {'robot_description_kinematics': kinematics_yaml}
    
    # Joint limits config
    joint_limits_yaml = load_yaml('niryo_moveit', 'config/joint_limits.yaml')
    robot_description_planning = {'robot_description_planning': joint_limits_yaml}
    
    # OMPL planning config
    ompl_planning_yaml = load_yaml('niryo_moveit', 'config/ompl_planning.yaml')
    ompl_planning_pipeline_config = {'move_group': {
        'planning_plugin': ompl_planning_yaml['planning_plugin'],
        'request_adapters': ompl_planning_yaml['request_adapters'],
        'start_state_max_bounds_error': ompl_planning_yaml['start_state_max_bounds_error'],
    }}
    
    ompl_planning_pipeline_config['move_group'].update({
        'niryo_arm': ompl_planning_yaml['niryo_arm']
    })
    
    # Trajectory execution config
    trajectory_execution = {
        'moveit_manage_controllers': True,
        'trajectory_execution.allowed_execution_duration_scaling': 1.2,
        'trajectory_execution.allowed_goal_duration_margin': 0.5,
        'trajectory_execution.allowed_start_tolerance': 0.01,
    }
    
    # MoveIt controllers
    moveit_controllers = load_yaml('niryo_moveit', 'config/moveit_controllers.yaml')
    
# Planning scene monitor config
    planning_scene_monitor_parameters = {
        'publish_planning_scene': True,
        'publish_geometry_updates': True,
        'publish_state_updates': True,
        'publish_transforms_updates': True,
        'monitor_dynamics': False,
    }
    
# Sensors config (empty - no 3D sensors)
    sensors_yaml = load_yaml('niryo_moveit', 'config/sensors_3d.yaml')
    # Start robot_state_publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )
    
    # Start move_group node
    move_group_node = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=[
            robot_description,
            robot_description_semantic,
            robot_description_kinematics,
            robot_description_planning,
            ompl_planning_pipeline_config,
            trajectory_execution,
            moveit_controllers,
            planning_scene_monitor_parameters,
            sensors_yaml,
        ],
    )
    
    # RViz configuration
    rviz_config = PathJoinSubstitution([
        moveit_config_pkg,
        'launch',
        'moveit.rviz'
    ])
    
    # Start RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='log',
        arguments=['-d', rviz_config],
        parameters=[
            robot_description,
            robot_description_semantic,
            robot_description_kinematics,
            robot_description_planning,
        ],
        condition=IfCondition(LaunchConfiguration('use_rviz'))
    )
    
    return [
        robot_state_publisher_node,
        move_group_node,
        rviz_node,
    ]


def generate_launch_description():
    declared_arguments = []
    
    declared_arguments.append(
        DeclareLaunchArgument(
            'use_rviz',
            default_value='true',
            description='Start RViz'
        )
    )
    
    return LaunchDescription(
        declared_arguments + [OpaqueFunction(function=launch_setup)]
    )