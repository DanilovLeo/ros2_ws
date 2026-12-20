# ROS2 Workspace

Collection of packages from ROS2 For Beginners course.

## Lab: mobile manipulator (Wild Thumper + Puma560)

A Puma560-class arm mounted on the Wild Thumper rover. Two independent control loops:

* **Platform**: ArduPilot SITL (Rover) through `ArduPilotPlugin`, commanded from the MAVProxy console.
* **Arm**: ROS 2 `ros2_control` (`gz_ros2_control` + `joint_trajectory_controller`).

The loops use disjoint joint sets (wheels/suspension vs `j1`..`j6`), so they do not conflict.

### Files (package `basic_robot`)

| File | Purpose |
|---|---|
| `models/wildthumper.urdf.xacro` | Rover as a xacro macro, converted 1:1 from `models/wildthumper/model.sdf` (same links, masses, inertia, collisions, `ArduPilotPlugin`, IMU) |
| `models/puma_560_arm.xacro` | Puma560 as a macro: attached to any parent link with a fixed joint, `scale` parameter, `ros2_control` for the arm joints |
| `models/wildthumper_puma.urdf.xacro` | Combined robot: arm base fixed (`arm_mount_joint`, type `fixed`) on `top_chassis_link` |
| `config/wildthumper_puma_controllers.yaml` | `joint_state_broadcaster` + `arm_controller` |
| `launch/wildthumper_puma_gazebo.launch.py` | Gazebo, `robot_state_publisher`, spawn, `ros_gz_bridge`, controllers, RViz2 |
| `rviz/wildthumper_puma.rviz` | RobotModel + TF |
| `../../gazebo-wildthumper-puma-start.sh` | Start script (sets the ArduPilot plugin path) |
| `../../arm-demo.sh` | Sends a sample trajectory to the arm |

### Model design notes

* **Scale and masses.** The full-size Puma560 is ~18.5 kg and ~0.87 m reach, the rover is ~3.1 kg, so the full arm would tip the rover over. The arm is scaled by `arm_scale` (default `0.35`): lengths x s, masses x s^3 (same density), inertia is recomputed from the scaled shapes. Arm mass ~0.79 kg, total ~3.9 kg.
* **Stability.** For every arm pose the centre of mass stays >= 110 mm inside the wheel support rectangle at a height of ~0.12 m, so tipping would need more than ~0.9 g of acceleration.
* **No collisions with the platform.** The arm base sits 1 mm above the top plate. Shoulder joint `j2` is limited to `[-0.25, pi/2]` rad: below about -30 deg the arm could fold onto the platform. With this limit the arm geometry stays >= 20 mm above the top plate for all other joint values.
* All paths are `package://` / `$(find ...)`; no absolute paths.

### Build

    colcon build --packages-select basic_robot --symlink-install

ArduPilot and `ardupilot_gazebo` are built as described in [Build ArduPilot-Gazebo from sources](#build-ardupilot-gazebo-from-sources) (`3rdparty` has a `COLCON_IGNORE`, so `colcon build` does not touch it).

### Run

Terminal 1, Gazebo + ROS 2 (add `use_arm_gui:=True` for slider control of the arm, `use_rviz:=False` to skip RViz2):

    ./gazebo-wildthumper-puma-start.sh

Terminal 2, ArduPilot SITL with MAVProxy (same script as for the plain rover):

    ./sitl-start.sh

In the MAVProxy console, drive the platform:

    mode MANUAL
    arm throttle
    rc 3 1700        # forward
    rc 1 1300        # turn
    rc 1 1500
    rc 3 1500        # stop
    disarm

Terminal 3, move the arm from ROS 2 while the platform is driving:

    ./arm-demo.sh

or publish a single goal:

    ros2 topic pub --once /arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
      "{joint_names: [j1, j2, j3, j4, j5, j6], points: [{positions: [0.8, 0.6, -0.6, 0.0, 0.4, 0.0], time_from_start: {sec: 3}}]}"

### Checks

    ros2 control list_controllers          # joint_state_broadcaster, arm_controller: active
    ros2 topic echo /joint_states --once   # arm joints (ros2_control) and platform joints (Gazebo)
    ros2 run tf2_tools view_frames         # single tree: base_link -> ... -> top_chassis_link -> link1 -> ... -> link7

In RViz2 (fixed frame `base_link`) the robot model and TF follow the arm and the wheels.

## ROS2 Setup

Compatible with Ubuntu 22.04 and ROS2 Humble Hawksbill. 

### Add Repository

    sudo apt install software-properties-common
    sudo add-apt-repository universe
    sudo apt update && sudo apt install curl -y
    sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
    sudo apt update
    sudo apt upgrade

 
### Install ROS2 Humble Hawksbill

    sudo apt install ros-humble-desktop ros-dev-tools

### Add to ~/.bashrc

    # ROS
    source /opt/ros/humble/setup.bash
    source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash

## Build

### Build all workspace packages or only one of them

    colcon build

    colcon build --packages-select my_robot_interfaces
    colcon build --packages-select my_robot_bringup
    colcon build --packages-select my_cpp_pkg
    colcon build --packages-select my_py_pkg --symlink-install
    colcon build --packages-select basic_robot --symlink-install

#### Build ArduPilot-Gazebo from sources

    (cd ./3rdparty/ardupilot_gazebo && mkdir -p build && cd build && cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_POLICY_VERSION_MINIMUM=3.5 && make -j4)

### Add executable to path

    source ./install/local_setup.bash

### Run packages individually

    ros2 run my_cpp_pkg cpp_node
    ros2 run my_cpp_pkg robot_news_station
    ros2 run my_cpp_pkg smartphone
    ros2 run my_cpp_pkg number_publisher
    ros2 run my_cpp_pkg number_counter
    ros2 run my_cpp_pkg add_two_ints_server
    ros2 run my_cpp_pkg add_two_ints_client_no_oop
    ros2 run my_cpp_pkg add_two_ints_client
    ros2 run my_cpp_pkg number_counter_reset_caller
    ros2 run my_cpp_pkg hw_status_publisher
    ros2 run my_cpp_pkg battery
    ros2 run my_cpp_pkg led_panel

    ros2 run my_py_pkg py_node
    ros2 run my_py_pkg robot_news_station
    ros2 run my_py_pkg smartphone
    ros2 run my_py_pkg number_publisher
    ros2 run my_py_pkg number_counter
    ros2 run my_py_pkg add_two_ints_server
    ros2 run my_py_pkg add_two_ints_client_no_oop
    ros2 run my_py_pkg add_two_ints_client
    ros2 run my_py_pkg number_counter_reset_caller
    ros2 run my_py_pkg hw_status_publisher
    ros2 run my_py_pkg battery
    ros2 run my_py_pkg led_panel

### Launch

    ros2 launch my_robot_bringup robot_news_station.launch.py
    ros2 launch my_robot_bringup number_app.launch.py

# Debug

    gz topic -e -t /world/default/pose/info -n 1 | grep -A 12 'name: "Puma560"'

    gz service -s /world/empty/set_pose \
    --reqtype gz.msgs.Pose --reptype gz.msgs.Boolean --timeout 1000 \
    --req 'name: "Puma560", position: {x: 1.0, y: 0.5, z: 0.0}'
