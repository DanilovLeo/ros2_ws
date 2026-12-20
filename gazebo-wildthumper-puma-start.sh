#!/bin/bash
# Gazebo + ROS 2 part of the mobile manipulator (platform + arm).
# Start ArduPilot SITL afterwards in a second terminal: ./sitl-start.sh

cd "$(dirname "$0")"
source ./install/local_setup.bash
export GZ_SIM_SYSTEM_PLUGIN_PATH=$PWD/3rdparty/ardupilot_gazebo/build:$GZ_SIM_SYSTEM_PLUGIN_PATH
ros2 launch basic_robot wildthumper_puma_gazebo.launch.py "$@"
