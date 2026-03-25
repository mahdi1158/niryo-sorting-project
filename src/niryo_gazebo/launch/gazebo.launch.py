from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, DeclareLaunchArgument
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue
from launch.actions import TimerAction
import os


def generate_launch_description():
    # Declare arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    # Get package paths
    pkg_description = FindPackageShare('niryo_description')
    pkg_gazebo = FindPackageShare('niryo_gazebo')
    pkg_ros_gz_sim = FindPackageShare('ros_gz_sim')
    
    # URDF path with simulation mode
    urdf_path = PathJoinSubstitution([
        pkg_description,
        'urdf',
        'niryo_ned2.urdf.xacro'
    ])
    
    # Process xacro with simulation mode
    robot_description_content = ParameterValue(
        Command([
            FindExecutable(name='xacro'), ' ',
            urdf_path, ' ',
            'use_gazebo:=true'
        ]),
        value_type=str
    )
    
    robot_description = {'robot_description': robot_description_content}
    
    # World file path
    world_path = PathJoinSubstitution([
        pkg_gazebo,
        'worlds',
        'sorting_world.sdf'
    ])
    
    # Gazebo launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                pkg_ros_gz_sim,
                'launch',
                'gz_sim.launch.py'
            ])
        ]),
        launch_arguments={
            'gz_args': ['-r -v4 ', world_path],
            'on_exit_shutdown': 'true'
        }.items()
    )
    
    # Robot state publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[
            robot_description,
            {'use_sim_time': use_sim_time}
        ]
    )
    
    # Spawn robot
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'niryo_ned2',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.475'
        ],
        output='screen'
    )
    
    # Bridge for joint states
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        ],
        output='screen'
    )
    
    # Controller spawners
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )
    
    arm_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['arm_controller'],
        output='screen'
    )
    
    # Delay controller spawners with timers
    delayed_joint_state_broadcaster = TimerAction(
        period=5.0,
        actions=[joint_state_broadcaster_spawner]
    )
    
    delayed_arm_controller = TimerAction(
        period=7.0,
        actions=[arm_controller_spawner]
    )
    
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true', description='Use simulation time'),
        gazebo,
        robot_state_publisher_node,
        spawn_robot,
        bridge,
        delayed_joint_state_broadcaster,
        delayed_arm_controller,
    ])