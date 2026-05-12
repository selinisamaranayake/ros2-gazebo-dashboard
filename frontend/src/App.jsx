import { useMemo, useState } from "react";
import ControlPad from "./components/ControlPad";

const apiBase = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function callApi(path, options = {}) {
  const response = await fetch(`${apiBase}${path}`, {
    method: options.method || "GET",
    headers: { "Content-Type": "application/json" },
    body: options.body ? JSON.stringify(options.body) : undefined
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

export default function App() {
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("Ready.");
  const [lastCmd, setLastCmd] = useState("none");

  const statusText = useMemo(() => `${status} Last command: ${lastCmd}`, [status, lastCmd]);

  const trigger = async (action) => {
    setBusy(true);
    try {
      if (action === "start") {
        const result = await callApi("/simulation/start", { method: "POST" });
        setStatus(`Simulation ${result.status}.`);
      } else if (action === "stop") {
        await callApi("/simulation/stop", { method: "POST" });
        setStatus("Simulation stopped.");
      }
    } catch (err) {
      setStatus(`Error: ${err.message}`);
    } finally {
      setBusy(false);
    }
  };

  const onMove = async (direction) => {
    setBusy(true);
    try {
      await callApi("/robot/move", { method: "POST", body: { direction } });
      setLastCmd(direction);
      setStatus("Twist published.");
    } catch (err) {
      setStatus(`Error: ${err.message}`);
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="container">
      <h1>ROS 2 Humble + Gazebo Fortress Dashboard</h1>
      <p className="status">{statusText}</p>

      <section className="card">
        <h2>Simulation</h2>
        <div className="button-row">
          <button disabled={busy} onClick={() => trigger("start")}>
            Launch Gazebo
          </button>
          <button disabled={busy} onClick={() => trigger("stop")}>
            Stop Gazebo
          </button>
        </div>
      </section>

      <section className="card">
        <h2>Robot Controls</h2>
        <ControlPad onMove={onMove} disabled={busy} />
      </section>
    </main>
  );
}
