const directions = [
  { id: "forward", label: "Forward" },
  { id: "left", label: "Left" },
  { id: "stop", label: "Stop" },
  { id: "right", label: "Right" },
  { id: "backward", label: "Backward" }
];

export default function ControlPad({ onMove, disabled }) {
  return (
    <div className="control-grid">
      <button disabled={disabled} onClick={() => onMove("forward")}>
        {directions[0].label}
      </button>
      <div />
      <div />

      <button disabled={disabled} onClick={() => onMove("left")}>
        {directions[1].label}
      </button>
      <button className="stop-btn" disabled={disabled} onClick={() => onMove("stop")}>
        {directions[2].label}
      </button>
      <button disabled={disabled} onClick={() => onMove("right")}>
        {directions[3].label}
      </button>

      <div />
      <button disabled={disabled} onClick={() => onMove("backward")}>
        {directions[4].label}
      </button>
      <div />
    </div>
  );
}
