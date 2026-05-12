# ROS 2 Humble + Gazebo Fortress Web Dashboard

React frontend + FastAPI backend dashboard that can:
- start/stop your Gazebo simulation (`ros2 launch go2_gazebo_sim go2_launch.py`)
- send robot movement commands from browser buttons
- publish `geometry_msgs/msg/Twist` to `/cmd_vel` using `rclpy`

## 1) Prerequisites (Ubuntu 22.04 / WSL2)

1. Install ROS 2 Humble and Gazebo Fortress in Ubuntu 22.04.
2. Ensure your simulation package works in terminal:
   ```bash
   ros2 launch go2_gazebo_sim go2_launch.py
   ```
3. Install Python and Node.js tooling:
   ```bash
   sudo apt update
   sudo apt install -y python3-pip python3-venv curl
   curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
   sudo apt install -y nodejs
   ```

## 2) Backend setup (FastAPI + rclpy)

```bash
cd ros2-gazebo-dashboard/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Before starting backend, source ROS and your workspace overlay in the same terminal:

```bash
source /opt/ros/humble/setup.bash
# If you have a workspace overlay, source it too:
# source ~/your_ws/install/setup.bash
```

Run backend:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 3) Frontend setup (React + Vite)

```bash
cd ros2-gazebo-dashboard/frontend
npm install
cp .env.example .env
npm run dev -- --host 0.0.0.0 --port 5173
```

Open:
- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`

## 4) Configurable topics and command

Edit `backend/.env`:

```bash
ROS_CMD_VEL_TOPIC=/cmd_vel
GAZEBO_LAUNCH_COMMAND=ros2 launch go2_gazebo_sim go2_launch.py
ROBOT_LINEAR_SPEED=0.5
ROBOT_ANGULAR_SPEED=1.0
```

Notes:
- `ROS_CMD_VEL_TOPIC` lets you change the publish topic.
- `GAZEBO_LAUNCH_COMMAND` lets you replace launch target without code changes.
- Speeds can be tuned via env vars.

## 5) API endpoints

- `POST /simulation/start` -> starts Gazebo launch command
- `POST /simulation/stop` -> stops launched process
- `POST /robot/move` -> sends movement command (`forward`, `backward`, `left`, `right`, `stop`)
- `GET /health` -> quick status, topic, configured launch command

## 6) WSL2 notes

- If frontend runs in WSL and browser is in Windows, `localhost` usually works with modern WSL2.
- If needed, replace `VITE_API_BASE_URL` with the WSL IP + port.
- If Gazebo GUI is not visible in WSL, use headless sim for now and add VNC/noVNC as below.

## 7) Adding Gazebo GUI viewing later with noVNC/VNC

The dashboard currently controls simulation and commands only. To stream GUI into browser:

1. Run a desktop session inside WSL/Ubuntu with `Xvfb` (virtual display).
2. Start `gazebo`/`gz sim` on that display.
3. Start a VNC server bound to the same display (examples: `x11vnc`, `tigervnc`).
4. Run noVNC (`websockify`) to expose VNC as WebSocket.
5. Embed noVNC page in React using an `<iframe>` or route.

High-level process chain:

`Gazebo on DISPLAY :1` -> `VNC server (:1)` -> `websockify/noVNC` -> Browser view in dashboard

Recommended next step:
- Add one backend endpoint that starts/stops your VNC + noVNC stack and returns the viewer URL.
