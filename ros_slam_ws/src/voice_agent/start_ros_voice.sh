#!/bin/bash

# Source ROS 2 environment
source /opt/ros/humble/setup.bash

# Source workspace if built (optional)
if [ -f "/home/sunrise/ROS_SLAM/slam_nv2_ws/install/setup.bash" ]; then
    source /home/sunrise/ROS_SLAM/slam_nv2_ws/install/setup.bash
fi

# Set working directory
cd /home/sunrise/ROS_SLAM/voice_agent/

# Set environment variables for OpenClaw if needed
# export OPENCLAW_DIR=...

# Start the voice assistant
python3 voice_assistant.py
