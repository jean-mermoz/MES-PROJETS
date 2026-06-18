import { CI } from "../theme";

export default function SectionTitle({ children }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12, marginTop: 4 }}>
      <div style={{
        width: 3, height: 16, borderRadius: 99,
        background: `linear-gradient(180deg, ${CI.orange}, ${CI.green})`,
        flexShrink: 0,
      }} />
      <h3 style={{ fontSize: 14, fontWeight: 800, color: CI.dark, margin: 0 }}>{children}</h3>
    </div>
  );
}
