cmake_minimum_required(VERSION 3.8)
project(even_robot_description)

find_package(ament_cmake REQUIRED)
install(DIRECTORY urdf rviz worlds launch models DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/teleop_wasd.py DESTINATION lib/${PROJECT_NAME})
ament_package()
