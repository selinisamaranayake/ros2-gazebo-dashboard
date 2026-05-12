import os
import shlex
from dataclasses import dataclass


@dataclass
class Settings:
    ros_cmd_vel_topic: str = os.getenv("ROS_CMD_VEL_TOPIC", "/cmd_vel")
    ros_cmd_vel_message_type: str = os.getenv("ROS_CMD_VEL_MESSAGE_TYPE", "geometry_msgs/msg/Twist")
    gazebo_launch_command: str = os.getenv(
        "GAZEBO_LAUNCH_COMMAND",
        "ros2 launch go2_gazebo_sim go2_launch.py",
    )
    linear_speed: float = float(os.getenv("ROBOT_LINEAR_SPEED", "0.5"))
    angular_speed: float = float(os.getenv("ROBOT_ANGULAR_SPEED", "1.0"))

    @property
    def gazebo_launch_args(self) -> list[str]:
        return shlex.split(self.gazebo_launch_command)


settings = Settings()
