import threading
from typing import Optional

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import QoSProfile


class RosBridge:
    def __init__(self, cmd_vel_topic: str) -> None:
        self._cmd_vel_topic = cmd_vel_topic
        self._node: Optional[Node] = None
        self._publisher = None
        self._executor_thread: Optional[threading.Thread] = None
        self._spin_running = False
        self._lock = threading.Lock()

    def start(self) -> None:
        with self._lock:
            if self._node is not None:
                return

            if not rclpy.ok():
                rclpy.init(args=None)
            self._node = Node("web_dashboard_bridge")
            qos = QoSProfile(depth=10)
            self._publisher = self._node.create_publisher(Twist, self._cmd_vel_topic, qos)
            self._spin_running = True
            self._executor_thread = threading.Thread(target=self._spin, daemon=True)
            self._executor_thread.start()

    def stop(self) -> None:
        with self._lock:
            self._spin_running = False
            if self._executor_thread and self._executor_thread.is_alive():
                self._executor_thread.join(timeout=1.0)
            if self._node is not None:
                self._node.destroy_node()
                self._node = None
            if rclpy.ok():
                rclpy.shutdown()

    def publish_twist(self, linear_x: float, angular_z: float) -> None:
        if self._publisher is None:
            raise RuntimeError("ROS publisher is not initialized.")

        msg = Twist()
        msg.linear.x = linear_x
        msg.angular.z = angular_z
        self._publisher.publish(msg)

    def _spin(self) -> None:
        while self._spin_running and self._node is not None and rclpy.ok():
            rclpy.spin_once(self._node, timeout_sec=0.1)
