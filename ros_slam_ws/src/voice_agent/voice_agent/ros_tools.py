#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
import sys
import argparse
import time
import os

class RosControl(Node):
    def __init__(self):
        super().__init__('moss_ros_control')
        self._nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

    def send_goal(self, x, y, theta=0.0):
        if not self._nav_client.wait_for_server(timeout_sec=5.0):
            print("Error: Navigation server not available")
            return False

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = "map"
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = float(x)
        goal_msg.pose.pose.position.y = float(y)
        goal_msg.pose.pose.orientation.z = 0.0 # simplified
        goal_msg.pose.pose.orientation.w = 1.0

        print(f"Sending goal: x={x}, y={y}")
        self._nav_client.send_goal_async(goal_msg)
        return True

    def save_map(self, map_name="map"):
        import subprocess
        try:
            # 优化路径：使用相对路径或动态解析，避免硬编码 /home/sunrise
            _base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            maps_dir = os.path.join(os.path.dirname(os.path.dirname(_base_dir)), "maps")
            os.makedirs(maps_dir, exist_ok=True)
            map_full_path = os.path.join(maps_dir, map_name)
            
            cmd = f"ros2 run nav2_map_server map_saver_cli -f {map_full_path}"
            subprocess.run(cmd, shell=True, check=True)
            print(f"Map saved as {map_full_path}")
            return True
        except Exception as e:
            print(f"Error saving map: {e}")
            return False

    def switch_map(self, map_name):
        import subprocess
        try:
            # 优化路径解析
            _base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            # 假设地图放在统一的 maps 目录下
            map_path = os.path.join(os.path.dirname(os.path.dirname(_base_dir)), "maps", f"{map_name}.yaml")
            
            if not os.path.exists(map_path):
                print(f"Map {map_name} not found at {map_path}")
                return False
            
            cmd = f"ros2 service call /map_server/load_map nav2_msgs/srv/LoadMap \"{{map_url: '{map_path}'}}\""
            subprocess.run(cmd, shell=True, check=True)
            print(f"Map switched to {map_name}")
            return True
        except Exception as e:
            print(f"Error switching map: {e}")
            return False

def main():
    parser = argparse.ArgumentParser(description='MOSS ROS Control Tool')
    subparsers = parser.add_subparsers(dest='command')

    nav_parser = subparsers.add_parser('nav', help='Navigate to pose')
    nav_parser.add_argument('x', type=float)
    nav_parser.add_argument('y', type=float)

    save_parser = subparsers.add_parser('save_map', help='Save current SLAM map')
    save_parser.add_argument('name', nargs='?', default='map')

    switch_parser = subparsers.add_parser('switch_map', help='Switch to a different map')
    switch_parser.add_argument('name', help='Name of the map (without .yaml)')

    args = parser.parse_args()

    rclpy.init()
    node = RosControl()

    if args.command == 'nav':
        if node.send_goal(args.x, args.y):
            print("Navigation goal sent successfully")
            rclpy.spin_once(node, timeout_sec=1.0)
    elif args.command == 'save_map':
        node.save_map(args.name)
    elif args.command == 'switch_map':
        node.switch_map(args.name)
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
