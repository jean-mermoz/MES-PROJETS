import { useEffect, useState } from "react";

function Bear() {
  return (
    <div style={{ position: "relative", width: 120, height: 160, margin: "0 auto" }}>

      {/* ── OREILLES ── */}
      <div style={{ position: "absolute", top: 0, left: 22, width: 24, height: 24, borderRadius: "50%", background: "#7B3F1E", zIndex: 1 }} />
      <div style={{ position: "absolute", top: 4, left: 27, width: 14, height: 14, borderRadius: "50%", background: "#C1836B" }} />
      <div style={{ position: "absolute", top: 0, right: 22, width: 24, height: 24, borderRadius: "50%", background: "#7B3F1E", zIndex: 1 }} />
      <div style={{ position: "absolute", top: 4, right: 27, width: 14, height: 14, borderRadius: "50%", background: "#C1836B" }} />

      {/* ── TÊTE ── */}
      <div style={{
        position: "absolute", top: 8, left: "50%", transform: "translateX(-50%)",
        width: 72, height: 68, borderRadius: "50%", background: "#A0522D", zIndex: 2,
        animation: "bearNod 0.55s ease-in-out infinite alternate",
        display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 5,
      }}>
        {/* Yeux */}
        <div style={{ display: "flex", gap: 18, marginTop: 4 }}>
          {[0,1].map(i => (
            <div key={i} style={{ width: 11, height: 11, borderRadius: "50%", background: "#1a0800",
              boxShadow: "inset 2px 2px 3px rgba(255,255,255,0.35)" }} />
          ))}
        </div>
        {/* Museau */}
        <div style={{ width: 32, height: 22, borderRadius: "50%", background: "#C1836B",
          display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 2 }}>
          <div style={{ width: 12, height: 8, borderRadius: "50%", background: "#5C2800" }} />
          <div style={{ fontSize: 10, color: "#5C2800", fontWeight: 900, lineHeight: 1 }}>ᵕ</div>
        </div>
      </div>

      {/* ── CORPS ── (centré, attaché à la tête) */}
      <div style={{
        position: "absolute", top: 68, left: "50%", transform: "translateX(-50%)",
        width: 68, height: 72, borderRadius: "38% 38% 44% 44%", background: "#8B4513", zIndex: 2,
        display: "flex", alignItems: "center", justifyContent: "center",
      }}>
        {/* Ventre */}
        <div style={{ width: 34, height: 36, borderRadius: "50%", background: "#C1836B", marginTop: 10 }} />
      </div>

      {/* ── BRAS GAUCHE ── attaché au côté gauche du corps */}
      <div style={{
        position: "absolute", top: 74, left: 10, zIndex: 1,
        transformOrigin: "top right",
        animation: "waveLeft 0.55s ease-in-out infinite alternate",
      }}>
        <div style={{ width: 20, height: 50, borderRadius: "10px 10px 12px 12px", background: "#8B4513" }} />
        {/* Main */}
        <div style={{ width: 24, height: 20, borderRadius: "50%", background: "#7B3F1E", marginTop: -4, marginLeft: -2 }} />
      </div>

      {/* ── BRAS DROIT ── attaché au côté droit du corps */}
      <div style={{
        position: "absolute", top: 74, right: 10, zIndex: 1,
        transformOrigin: "top left",
        animation: "waveRight 0.55s ease-in-out infinite alternate",
      }}>
        <div style={{ width: 20, height: 50, borderRadius: "10px 10px 12px 12px", background: "#8B4513" }} />
        {/* Main */}
        <div style={{ width: 24, height: 20, borderRadius: "50%", background: "#7B3F1E", marginTop: -4, marginLeft: -2 }} />
      </div>

      {/* ── JAMBE GAUCHE ── */}
      <div style={{
        position: "absolute", bottom: 0, left: 22, zIndex: 1,
        transformOrigin: "top center",
        animation: "stepLeft 0.55s ease-in-out infinite alternate",
      }}>
        <div style={{ width: 24, height: 46, borderRadius: "10px 10px 8px 8px", background: "#7B3F1E" }} />
        {/* Pied */}
        <div style={{ width: 30, height: 16, borderRadius: "50%", background: "#5C2800", marginTop: -4, marginLeft: -3 }} />
      </div>

      {/* ── JAMBE DROITE ── */}
      <div style={{
        position: "absolute", bottom: 0, right: 22, zIndex: 1,
        transformOrigin: "top center",
        animation: "stepRight 0.55s ease-in-out infinite alternate",
      }}>
        <div style={{ width: 24, height: 46, borderRadius: "10px 10px 8px 8px", background: "#7B3F1E" }} />
        {/* Pied */}
        <div style={{ width: 30, height: 16, borderRadius: "50%", background: "#5C2800", marginTop: -4, marginLeft: -3 }} />
      </div>

    </div>
  );
}

export default function BearLoading({ visible }) {
  const [show, setShow] = useState(false);

  useEffect(() => {
    if (visible) {
      setShow(true);
    } else {
      const t = setTimeout(() => setShow(false), 300);
      return () => clearTimeout(t);
    }
  }, [visible]);

  if (!show) return null;

  return (
    <div style={{
      position: "fixed", inset: 0, zIndex: 9999,
      background: "rgba(253,246,236,0.9)",
      backdropFilter: "blur(6px)",
      display: "flex", flexDirection: "column",
      alignItems: "center", justifyContent: "center",
      opacity: visible ? 1 : 0,
      transition: "opacity .3s ease",
    }}>

      {/* Ombre au sol */}
      <div style={{
        width: 68, height: 12, borderRadius: "50%",
        background: "rgba(90,40,0,0.18)",
        marginBottom: -8,
        animation: "shadowPulse 0.55s ease-in-out infinite alternate",
      }} />

      <Bear />

      {/* Points colorés */}
      <div style={{ display: "flex", gap: 8, marginTop: 22 }}>
        {[0,1,2,3,4].map(i => (
          <div key={i} style={{
            width: 9, height: 9, borderRadius: "50%",
            background: i % 2 === 0 ? "#E8720A" : "#009A44",
            animation: `dotBounce 0.65s ease-in-out ${i * 0.1}s infinite alternate`,
          }} />
        ))}
      </div>

      <div style={{ marginTop: 14, fontWeight: 900, fontSize: 16, color: "#E8720A", letterSpacing: "-.2px" }}>
        Chargement en cours…
      </div>
      <div style={{ fontSize: 12, color: "#9A7B5A", marginTop: 5 }}>
        Le nounours travaille pour toi 🍯
      </div>

    </div>
  );
}
