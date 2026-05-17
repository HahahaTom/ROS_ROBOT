#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import threading
import os
import sys
import time

# Add current directory to path so we can import moss modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from voice_agent.voice_assistant import VoiceAssistant, send_to_openclaw, speak

class RosVoiceAssistant(VoiceAssistant):
    """Subclass of MOSS VoiceAssistant to add ROS 2 capabilities."""
    def __init__(self, ros_node):
        self.ros_node = ros_node
        super().__init__()

    def handle_command(self, text, audio=None, diarized=False, wake_speaker=None):
        """Override handle_command to publish to ROS 2."""
        self.ros_node.get_logger().info(f"Processing command: {text}")
        
        # Publish the raw command to ROS 2 topic
        msg = String()
        msg.data = text
        self.ros_node.voice_cmd_pub.publish(msg)
        
        # Call the original handler (which calls OpenClaw LLM)
        super().handle_command(text, audio, diarized, wake_speaker)

class VoiceAgentNode(Node):
    def __init__(self):
        super().__init__('voice_agent_node')
        
        # ROS 2 Publisher for recognized voice commands
        self.voice_cmd_pub = self.create_publisher(String, 'voice_commands', 10)
        
        # ROS 2 Subscriber for TTS (allow other nodes to speak)
        self.tts_sub = self.create_subscription(String, 'tts_say', self.tts_callback, 10)
        
        # Initialize the modified VoiceAssistant
        self.assistant = RosVoiceAssistant(self)
        
        # Start the listening loop in a background thread
        self.thread = threading.Thread(target=self.assistant.listen_loop, daemon=True)
        self.thread.start()
        
        self.get_logger().info("MOSS Voice Agent ROS 2 Node Started")

    def tts_callback(self, msg):
        """Allow other ROS nodes to trigger speech."""
        self.get_logger().info(f"TTS requested: {msg.data}")
        # Pause listening during TTS
        self.assistant.is_speaking = True
        self.assistant._pause_arecord()
        speak(msg.data)
        self.assistant.is_speaking = False
        self.assistant._drain_queue()

def main(args=None):
    rclpy.init(args=args)
    node = VoiceAgentNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
