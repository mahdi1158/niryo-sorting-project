<<<<<<< HEAD
import os

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    description_pkg = get_package_share_directory('niryo_description')

    urdf_file = os.path.join(
        description_pkg,
        'urdf',
        'niryo.urdf.xacro'
    )

    robot_description = ParameterValue(
        Command(['xacro ', urdf_file]),
        value_type=str
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}],
        output='screen'
    )

    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-r', 'empty.sdf'],
        output='screen'
    )

=======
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
>>>>>>> aa303dfd513000502e071221fcd452fff63e80fc
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
<<<<<<< HEAD
            '-name', 'niryo_ned2',
            '-topic', 'robot_description'
        ],
        output='screen'
    )

    joint_state_broadcaster = Node(
=======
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
>>>>>>> aa303dfd513000502e071221fcd452fff63e80fc
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )
<<<<<<< HEAD

    arm_controller = Node(
=======
    
    arm_controller_spawner = Node(
>>>>>>> aa303dfd513000502e071221fcd452fff63e80fc
        package='controller_manager',
        executable='spawner',
        arguments=['arm_controller'],
        output='screen'
    )
<<<<<<< HEAD

    return LaunchDescription([
        gz_sim,
        robot_state_publisher,
        spawn_robot,
        joint_state_broadcaster,
        arm_controller,
    ])
=======
    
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
>>>>>>> aa303dfd513000502e071221fcd452fff63e80fc
