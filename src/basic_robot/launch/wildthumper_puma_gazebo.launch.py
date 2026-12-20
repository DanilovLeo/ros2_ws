"""Mobile manipulator bring-up: Wild Thumper (ArduPilot SITL) + Puma560 arm (ros2_control).

Starts, in order:
  1. Gazebo (gz sim) with the smalltown world;
  2. robot_state_publisher with the combined xacro model;
  3. spawn of the robot from /robot_description;
  4. ros_gz_bridge: /clock and the platform joint states;
  5. after the spawn: joint_state_broadcaster, then arm_controller;
  6. RViz2 (optional) and rqt_joint_trajectory_controller (optional).

ArduPilot SITL is started separately with ./sitl-start.sh: ArduPilotPlugin inside the
model waits for it on UDP 127.0.0.1:9002.
"""
import math
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = get_package_share_directory("basic_robot")
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")

    model = LaunchConfiguration("model")
    arm_scale = LaunchConfiguration("arm_scale")
    world = LaunchConfiguration("world")
    rviz_config_file = LaunchConfiguration("rviz_config_file")
    use_rviz = LaunchConfiguration("use_rviz")
    use_arm_gui = LaunchConfiguration("use_arm_gui")
    use_sim_time = LaunchConfiguration("use_sim_time")

    declare_args = [
        DeclareLaunchArgument(
            "model",
            default_value=PathJoinSubstitution(
                [FindPackageShare("basic_robot"), "models", "wildthumper_puma.urdf.xacro"]),
            description="Path to the robot xacro file"),
        DeclareLaunchArgument(
            "arm_scale", default_value="0.35",
            description="Puma560 scale relative to the original arm"),
        DeclareLaunchArgument(
            "world",
            default_value=PathJoinSubstitution(
                [FindPackageShare("basic_robot"), "worlds", "smalltown.sdf"]),
            description="Gazebo world file"),
        DeclareLaunchArgument(
            "rviz_config_file",
            default_value=PathJoinSubstitution(
                [FindPackageShare("basic_robot"), "rviz", "wildthumper_puma.rviz"]),
            description="RViz2 config file"),
        DeclareLaunchArgument("use_rviz", default_value="True", description="Start RViz2"),
        DeclareLaunchArgument(
            "use_arm_gui", default_value="False",
            description="Start rqt_joint_trajectory_controller to move the arm with sliders"),
        DeclareLaunchArgument(
            "use_sim_time", default_value="True",
            description="Use the Gazebo clock (/clock)"),
    ]

    # Let Gazebo resolve model:// and package://basic_robot/... URIs
    set_resource_path = [
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.join(pkg_share, "models")),
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.join(pkg_share, "..")),
    ]

    robot_description = ParameterValue(
        Command(["xacro ", model, " arm_scale:=", arm_scale]), value_type=str)

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description,
                     "use_sim_time": use_sim_time}],
        output="screen",
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")),
        launch_arguments={"gz_args": ["-r ", world]}.items(),
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-topic", "robot_description",
            "-name", "wildthumper_puma",
            "-x", "1.6",
            "-z", "0.15",
            "-Y", str(math.pi),
        ],
        output="screen",
    )

    # Arm joint states come from joint_state_broadcaster (ros2_control),
    # platform joint states come from Gazebo through this bridge.
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/platform/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
        ],
        remappings=[("/platform/joint_states", "/joint_states")],
        output="screen",
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
        output="screen",
    )

    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["arm_controller"],
        output="screen",
    )

    # Controllers can be loaded only after gz_ros2_control is up, i.e. after the spawn
    start_controllers = [
        RegisterEventHandler(OnProcessExit(
            target_action=spawn_robot, on_exit=[joint_state_broadcaster_spawner])),
        RegisterEventHandler(OnProcessExit(
            target_action=joint_state_broadcaster_spawner, on_exit=[arm_controller_spawner])),
    ]

    rviz = Node(
        condition=IfCondition(use_rviz),
        package="rviz2",
        executable="rviz2",
        arguments=["-d", rviz_config_file],
        parameters=[{"use_sim_time": use_sim_time}],
        output="screen",
    )

    arm_gui = Node(
        condition=IfCondition(use_arm_gui),
        package="rqt_joint_trajectory_controller",
        executable="rqt_joint_trajectory_controller",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    return LaunchDescription(
        declare_args + set_resource_path + [
            gazebo,
            robot_state_publisher,
            spawn_robot,
            bridge,
            rviz,
            arm_gui,
        ] + start_controllers
    )
