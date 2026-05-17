import os
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='voice_agent', # This assumes you might create a symlink or formal pkg later
            executable='python3',
            arguments=['/home/sunrise/ROS_SLAM/voice_agent/voice_agent_node.py'],
            name='voice_agent_node',
            output='screen',
            emulate_tty=True,
        )
    ])
