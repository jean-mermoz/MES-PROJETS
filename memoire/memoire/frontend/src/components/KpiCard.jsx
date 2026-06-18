import { CI } from "../theme";

export default function KpiCard({ icon: Icon, value, label, sublabel = "", color = CI.orange }) {
  return (
    <div className="kpi-card">
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 3, background: `linear-gradient(90deg, ${color}, ${color}88)` }} />
      <div style={{ width: 38, height: 38, borderRadius: 10, background: `${color}18`, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 10 }}>
        {Icon && <Icon size={20} color={color} strokeWidth={2} />}
      </div>
      <div style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.8px", color, lineHeight: 1, marginBottom: 3 }}>{value}</div>
      <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.2px", textTransform: "uppercase", color: CI.muted }}>{label}</div>
      {sublabel && <div style={{ fontSize: 10, color: "#B09070", marginTop: 2 }}>{sublabel}</div>}
    </div>
  );
}
