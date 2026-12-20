#!/bin/bash
# Moves the arm through a few poses via the ROS 2 joint_trajectory_controller.
# Run while the simulation is up (works together with driving the platform from MAVProxy).

cd "$(dirname "$0")"
source ./install/local_setup.bash
ros2 action send_goal /arm_controller/follow_joint_trajectory \
  control_msgs/action/FollowJointTrajectory "{
  trajectory: {
    joint_names: [j1, j2, j3, j4, j5, j6],
    points: [
      {positions: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],   time_from_start: {sec: 2}},
      {positions: [1.57, 0.8, -0.8, 0.0, 0.5, 0.0],  time_from_start: {sec: 5}},
      {positions: [-1.57, 0.8, 0.8, 0.5, -0.5, 1.0], time_from_start: {sec: 9}},
      {positions: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],   time_from_start: {sec: 12}}
    ]
  }
}"
