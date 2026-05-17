#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

def main():
    rclpy.init()
    node = Node('move_forward')
    pub = node.create_publisher(Twist, '/cmd_vel', 10)
    
    distance = 0.5   # 目标距离(米)
    speed = 0.2      # 线速度(m/s)
    duration = distance / speed  # 运动时间
    
    twist = Twist()
    twist.linear.x = speed
    
    print(f"[开始] 前进 {distance}m, 速度 {speed}m/s, 持续 {duration:.1f}s")
    
    start_time = time.time()
    rate = node.create_rate(20)
    
    while rclpy.ok() and (time.time() - start_time) < duration:
        pub.publish(twist)
        rclpy.spin_once(node, timeout_sec=0.05)
    
    # 停止
    twist.linear.x = 0.0
    for _ in range(3):
        pub.publish(twist)
        time.sleep(0.02)
    
    print(f"[完成] 已前进约 {distance}m")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
