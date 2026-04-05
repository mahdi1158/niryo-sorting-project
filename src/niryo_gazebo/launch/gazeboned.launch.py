import os
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                             ExecuteProcess, RegisterEventHandler, SetEnvironmentVariable)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():

    gazebo_pkg        = get_package_share_directory('niryo_gazebo')
    description_pkg   = get_package_share_directory('niryo_ned_description')
    moveit_config_pkg = get_package_share_directory('niryo_ned2_moveit_config')

    world_file         = os.path.join(gazebo_pkg, 'worlds', 'sorting_world.sdf')
    urdf_file = os.path.join(
    description_pkg,
    'urdf',
    'ned2',
    'niryo_ned2_gazebo.urdf.xacro'
  )
    initial_positions  = os.path.join(moveit_config_pkg, 'config', 'initial_positions.yaml')
    controllers_file   = os.path.join(gazebo_pkg, 'config', 'controllers.yaml')

    # Fix mesh paths — Gazebo needs to find package:// URIs
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(description_pkg, '..', '..') + ':' +
              os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    # Robot description using moveit config URDF (includes ros2_control)
    robot_description_content = Command([
        'xacro ', urdf_file,
        ' initial_positions_file:=', initial_positions,
    ])
    robot_description = {'robot_description': robot_description_content}

    # MoveIt config
    moveit_config = (
        MoveItConfigsBuilder('niryo_ned2')
        .robot_description(file_path=urdf_file)
        .robot_description_semantic(
            file_path=os.path.join(moveit_config_pkg, 'config', 'niryo_ned2.srdf'))
        .robot_description_kinematics(
            file_path=os.path.join(moveit_config_pkg, 'config', 'kinematics.yaml'))
        .trajectory_execution(
            file_path=os.path.join(moveit_config_pkg, 'config', 'moveit_controllers.yaml'))
        .planning_pipelines(pipelines=['ompl'])
        .to_moveit_configs()
    )

    # 1. Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'),
                         'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # 2. Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description],
    )

    # 3. Spawn robot in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'niryo_ned2',
            '-topic', 'robot_description',
            '-x', '0', '-y', '0', '-z', '0.4',
        ],
        output='screen',
    )

    # 4. ROS-GZ bridge
    camera_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/camera/image_raw@sensor_msgs/msg/Image@gz.msgs.Image',
            '/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock',
        ],
        output='screen',
    )

    # 5. Controller manager
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, controllers_file],
        output='screen',
    )

    # 6. Spawn controllers
    spawn_jsb = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
             'joint_state_broadcaster'],
        output='screen',
    )

    spawn_arm = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
             'arm_controller'],
        output='screen',
    )

    load_arm_after_jsb = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_jsb,
            on_exit=[spawn_arm],
        )
    )

    # 7. MoveIt2
    move_group = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=[moveit_config.to_dict()],
    )

    # 8. RViz
    rviz_config = os.path.join(moveit_config_pkg, 'config', 'moveit.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='log',
        arguments=['-d', rviz_config],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.planning_pipelines,
            moveit_config.robot_description_kinematics,
        ],
    )

    return LaunchDescription([
        gz_resource_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        camera_bridge,
        controller_manager,
        spawn_jsb,
        load_arm_after_jsb,
        move_group,
        rviz,
    ])