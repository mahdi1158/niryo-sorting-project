import os
from launch import LaunchDescription
from launch.actions import (IncludeLaunchDescription, ExecuteProcess,
                             RegisterEventHandler, SetEnvironmentVariable,
                             TimerAction)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    gazebo_pkg      = get_package_share_directory('niryo_gazebo')
    description_pkg = get_package_share_directory('niryo_ned_description')

    world_file   = os.path.join(gazebo_pkg, 'worlds', 'sorting_world.sdf')
    gz_urdf_file = os.path.join(gazebo_pkg, 'urdf', 'niryo_ned2_gz.urdf.xacro')

    # ── Environment ──────────────────────────────────────────────────────────
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(description_pkg, '..', '..') + ':' +
              os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    # ── Gazebo ────────────────────────────────────────────────────────────────
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'),
                         'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # ── Robot description (Gazebo URDF — includes gripper) ───────────────────
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[
            {'robot_description': Command(['xacro ', gz_urdf_file])},
            {'use_sim_time': True},
        ],
    )

    # ── Spawn robot into Gazebo ───────────────────────────────────────────────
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

    # ── Bridges ───────────────────────────────────────────────────────────────
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )

    camera_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image'],
        output='screen',
    )

    # ── Controllers (chained: jsb → arm → gripper) ───────────────────────────
    spawn_jsb = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller',
             '--set-state', 'active', 'joint_state_broadcaster'],
        output='screen',
    )

    spawn_arm = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller',
             '--set-state', 'active',
             'niryo_robot_follow_joint_trajectory_controller'],
        output='screen',
    )

    spawn_gripper = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller',
             '--set-state', 'active', 'gripper_controller'],
        output='screen',
    )

    load_arm_after_jsb = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_jsb,
            on_exit=[spawn_arm],
        )
    )

    load_gripper_after_arm = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_arm,
            on_exit=[spawn_gripper],
        )
    )

    return LaunchDescription([
        gz_resource_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        clock_bridge,
        camera_bridge,
        spawn_jsb,
        load_arm_after_jsb,
        load_gripper_after_arm,
    ])