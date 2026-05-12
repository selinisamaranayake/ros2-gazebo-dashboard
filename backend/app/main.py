import subprocess
from contextlib import asynccontextmanager
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import settings
from .ros_bridge import RosBridge


ros_bridge = RosBridge(cmd_vel_topic=settings.ros_cmd_vel_topic)
gazebo_process: Optional[subprocess.Popen] = None


class MoveRequest(BaseModel):
    direction: Literal["forward", "backward", "left", "right", "stop"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    ros_bridge.start()
    yield
    ros_bridge.stop()
    stop_gazebo()


app = FastAPI(title="ROS 2 Gazebo Dashboard API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def stop_gazebo() -> None:
    global gazebo_process
    if gazebo_process and gazebo_process.poll() is None:
        gazebo_process.terminate()
        try:
            gazebo_process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            gazebo_process.kill()
    gazebo_process = None


@app.get("/health")
def health():
    return {
        "status": "ok",
        "cmd_vel_topic": settings.ros_cmd_vel_topic,
        "gazebo_launch_command": settings.gazebo_launch_command,
    }


@app.post("/simulation/start")
def simulation_start():
    global gazebo_process
    if gazebo_process and gazebo_process.poll() is None:
        return {"status": "already_running"}

    try:
        gazebo_process = subprocess.Popen(
            settings.gazebo_launch_args,
            stdout=None,
            stderr=None,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=f"Launch command failed: {exc}") from exc

    return {"status": "started", "pid": gazebo_process.pid}


@app.post("/simulation/stop")
def simulation_stop():
    stop_gazebo()
    return {"status": "stopped"}


@app.post("/robot/move")
def robot_move(payload: MoveRequest):
    linear_x = 0.0
    angular_z = 0.0

    if payload.direction == "forward":
        linear_x = settings.linear_speed
    elif payload.direction == "backward":
        linear_x = -settings.linear_speed
    elif payload.direction == "left":
        angular_z = settings.angular_speed
    elif payload.direction == "right":
        angular_z = -settings.angular_speed

    try:
        ros_bridge.publish_twist(linear_x=linear_x, angular_z=angular_z)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {"status": "published", "direction": payload.direction, "linear_x": linear_x, "angular_z": angular_z}
