FROM ros:jazzy-ros-core-noble

### Setup Dev Environment
RUN apt-get update
RUN apt-get -y install \
    python3-dev \
    curl\
    python3-pip \
    vim \
    ros-jazzy-example-interfaces \
    ros-jazzy-turtlesim \
    '~nros-jazzy-rqt*'

### Gazebo
RUN apt-get -y install \
    lsb-release \
    gnupg
RUN curl https://packages.osrfoundation.org/gazebo.gpg --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
RUN echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] https://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" \
    > /etc/apt/sources.list.d/gazebo-stable.list
RUN apt-get update
RUN apt-get -y install \
    ros-jazzy-ros-gz \
    ros-jazzy-teleop-twist-keyboard \
    ros-jazzy-joint-state-publisher \
    ros-jazzy-ros-gz-bridge \
    ros-jazzy-ros-gz-interfaces \
    ros-jazzy-ros-gz-sim \
    ros-jazzy-rviz2 && \
    rm -rf /var/lib/apt/lists/*
RUN echo /opt/ros/jazzy/opt/rviz_ogre_vendor/lib > /etc/ld.so.conf.d/rviz_ogre_vendor.conf
RUN ldconfig

### WEBOTS
#RUN apt-get -y install \
#    ros-jazzy-webots-ros2

### Additional packages
RUN apt-get update && apt-get -y install python3-venv python3-tk && rm -rf /var/lib/apt/lists/*

### Project packages (stateLattice: MRZR model, terrain generator, Nav2)
RUN apt-get update && apt-get -y install \
    ros-jazzy-xacro \
    ros-jazzy-robot-state-publisher \
    ros-jazzy-joint-state-publisher-gui \
    ros-jazzy-navigation2 \
    ros-jazzy-nav2-bringup \
    python3-numpy \
    python3-pil \
    python3-colcon-common-extensions && \
    rm -rf /var/lib/apt/lists/*


### Source setup.bash in .bashrc
RUN echo "source /opt/ros/jazzy/setup.bash" >> /etc/bash.bashrc
# Workspace overlay, once it has been built with colcon
RUN echo "[ -f /ros_ws/install/setup.bash ] && source /ros_ws/install/setup.bash" >> /etc/bash.bashrc
# Python venv lives in the mounted workspace (/ros_ws/.venv) so it survives rebuilds
RUN echo "[ -f /ros_ws/.venv/bin/activate ] && source /ros_ws/.venv/bin/activate" >> /etc/bash.bashrc

WORKDIR /ros_ws
