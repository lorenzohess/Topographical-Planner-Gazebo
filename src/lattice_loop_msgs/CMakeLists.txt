cmake_minimum_required(VERSION 3.8)
project(lattice_loop_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/LocalMap.msg"
  "msg/SpeedCap.msg"
  "msg/PlannerStatus.msg"
  "msg/ControllerDebug.msg"
  DEPENDENCIES std_msgs
)

ament_package()
