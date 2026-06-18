export default function PageHeader({ badge, title, subtitle }) {
  return (
    <div style={{
      background: "linear-gradient(105deg, #E8720A 0%, #F89B30 45%, #F5B060 68%, #3AAA6A 85%, #009A44 100%)",
      padding: "22px 24px 18px",
      borderRadius: 18,
      position: "relative",
      overflow: "hidden",
      marginBottom: 24,
      boxShadow: "0 8px 32px rgba(232,114,10,.25)",
    }}>
      {/* Bulles décoratives */}
      <div style={{ position: "absolute", top: -30, right: -30, width: 150, height: 150, background: "rgba(255,255,255,.1)", borderRadius: "50%" }} />
      <div style={{ position: "absolute", bottom: -40, right: 100, width: 100, height: 100, background: "rgba(255,255,255,.07)", borderRadius: "50%" }} />

      {/* Badge */}
      <div style={{
        display: "inline-flex", alignItems: "center", gap: 6,
        background: "rgba(255,255,255,.2)", border: "1px solid rgba(255,255,255,.35)",
        borderRadius: 99, padding: "5px 13px", marginBottom: 10,
      }}>
        <span style={{ fontSize: 11, fontWeight: 700, color: "#fff", letterSpacing: ".4px" }}>{badge}</span>
      </div>

      <h1 style={{
        color: "#fff", fontSize: 22, fontWeight: 900, margin: "0 0 5px",
        letterSpacing: "-.4px", textShadow: "0 1px 8px rgba(0,0,0,.15)",
        position: "relative", zIndex: 1,
      }}>{title}</h1>
      <p style={{
        color: "rgba(255,255,255,.82)", fontSize: 12, margin: 0,
        position: "relative", zIndex: 1,
      }}>{subtitle}</p>
    </div>
  );
}
