import { useState } from "react";
import { creerOrganisation, rejoindreOrg } from "../api";
import { CI } from "../theme";
import { Building2, Users, ArrowRight, Loader2 } from "lucide-react";

export default function OrgSetup({ user, onDone }) {
  const [mode,       setMode]       = useState(null);   // "creer" | "rejoindre"
  const [nom,        setNom]        = useState("");
  const [code,       setCode]       = useState("");
  const [loading,    setLoading]    = useState(false);
  const [error,      setError]      = useState(null);

  const creer = async () => {
    if (!nom.trim()) return setError("Donnez un nom à votre organisation.");
    setLoading(true); setError(null);
    try {
      const r   = await creerOrganisation(nom.trim());
      const org = r.data.organisation;
      onDone(org, r.data.access_token);
    } catch (e) {
      setError(e.response?.data?.detail || "Erreur création organisation.");
    } finally { setLoading(false); }
  };

  const rejoindre = async () => {
    if (!code.trim()) return setError("Entrez le code d'invitation.");
    setLoading(true); setError(null);
    try {
      const r   = await rejoindreOrg(code.trim());
      const org = r.data.organisation;
      onDone(org, r.data.access_token);
    } catch (e) {
      if (e.response?.status === 401) {
        setError("Session expirée. Veuillez vous déconnecter et vous reconnecter.");
      } else if (e.response?.status === 409) {
        setError("Vous appartenez déjà à une organisation. Rechargez la page.");
      } else {
        setError(e.response?.data?.detail || "Code d'invitation invalide.");
      }
    } finally { setLoading(false); }
  };

  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(135deg,#FDF6EC,#F5E4C5)", display: "flex", alignItems: "center", justifyContent: "center", padding: 24 }}>
      <div style={{ width: "100%", maxWidth: 480 }}>
        {/* En-tête */}
        <div style={{ textAlign: "center", marginBottom: 32 }}>
          <div style={{ width: 60, height: 60, borderRadius: 18, background: "linear-gradient(135deg,#E8720A,#F89B30,#009A44)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 30, margin: "0 auto 14px", boxShadow: "0 6px 24px rgba(232,114,10,.3)" }}>🇨🇮</div>
          <h1 style={{ fontSize: 26, fontWeight: 900, color: CI.dark, marginBottom: 8 }}>Bienvenue, {user?.nom?.split(" ")[0]} !</h1>
          <p style={{ color: CI.muted, fontSize: 14 }}>Créez votre organisation ou rejoignez-en une existante.</p>
        </div>

        {!mode ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {[
              { key: "creer", Icon: Building2, titre: "Créer une organisation", desc: "Nouvelle entreprise — vous serez administrateur" },
              { key: "rejoindre", Icon: Users,     titre: "Rejoindre une organisation", desc: "Vous avez un code d'invitation de votre équipe" },
            ].map(({ key, Icon, titre, desc }) => (
              <button key={key} onClick={() => setMode(key)}
                style={{ background: "#fff", border: `2px solid ${CI.border}`, borderRadius: 18, padding: "22px 24px", cursor: "pointer", textAlign: "left", transition: "all .2s", display: "flex", alignItems: "center", gap: 18 }}
                onMouseEnter={e => { e.currentTarget.style.borderColor = CI.orange; e.currentTarget.style.transform = "translateY(-2px)"; e.currentTarget.style.boxShadow = "0 8px 24px rgba(232,114,10,.15)"; }}
                onMouseLeave={e => { e.currentTarget.style.borderColor = CI.border; e.currentTarget.style.transform = ""; e.currentTarget.style.boxShadow = ""; }}>
                <div style={{ width: 48, height: 48, borderRadius: 14, background: "linear-gradient(135deg,#E8720A,#F89B30)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                  <Icon size={22} color="#fff" />
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 800, fontSize: 15, color: CI.dark, marginBottom: 4 }}>{titre}</div>
                  <div style={{ fontSize: 13, color: CI.muted }}>{desc}</div>
                </div>
                <ArrowRight size={18} color={CI.muted} />
              </button>
            ))}
          </div>
        ) : (
          <div style={{ background: "#fff", borderRadius: 20, padding: 32, boxShadow: "0 8px 32px rgba(0,0,0,.08)" }}>
            <button onClick={() => { setMode(null); setError(null); }}
              style={{ background: "none", border: "none", cursor: "pointer", fontSize: 13, color: CI.muted, marginBottom: 20, display: "flex", alignItems: "center", gap: 6, fontWeight: 600 }}>
              ← Retour
            </button>

            {mode === "creer" ? (
              <>
                <h2 style={{ fontSize: 20, fontWeight: 900, color: CI.dark, marginBottom: 6 }}>Créer votre organisation</h2>
                <p style={{ color: CI.muted, fontSize: 13, marginBottom: 24 }}>Ce nom sera visible par tous vos membres.</p>
                <div style={{ marginBottom: 20 }}>
                  <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 8, textTransform: "uppercase", letterSpacing: ".5px" }}>Nom de l'organisation</label>
                  <input value={nom} onChange={e => setNom(e.target.value)} onKeyDown={e => e.key === "Enter" && creer()}
                    placeholder="Ex : Boutique Aya, Hôtel Ivoire…"
                    style={{ width: "100%", padding: "12px 16px", borderRadius: 12, border: `2px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                    onFocus={e => e.target.style.borderColor = CI.orange}
                    onBlur={e => e.target.style.borderColor = CI.border} />
                </div>
                {error && <div style={{ background: "#FEF0F0", border: "1px solid #F5AAAA", borderRadius: 10, padding: "10px 14px", color: "#8B1A1A", fontSize: 13, marginBottom: 16 }}>{error}</div>}
                <button onClick={creer} disabled={loading || !nom.trim()}
                  style={{ width: "100%", padding: 14, background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 12, fontWeight: 800, fontSize: 15, cursor: loading || !nom.trim() ? "not-allowed" : "pointer", opacity: !nom.trim() ? 0.6 : 1, display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                  {loading ? <><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /> Création…</> : <>Créer l'organisation <ArrowRight size={16} /></>}
                </button>
              </>
            ) : (
              <>
                <h2 style={{ fontSize: 20, fontWeight: 900, color: CI.dark, marginBottom: 6 }}>Rejoindre une organisation</h2>
                <p style={{ color: CI.muted, fontSize: 13, marginBottom: 24 }}>Demandez le code d'invitation à votre administrateur.</p>
                <div style={{ marginBottom: 20 }}>
                  <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 8, textTransform: "uppercase", letterSpacing: ".5px" }}>Code d'invitation</label>
                  <input value={code} onChange={e => setCode(e.target.value.toUpperCase())} onKeyDown={e => e.key === "Enter" && rejoindre()}
                    placeholder="Ex : AB12CD"
                    style={{ width: "100%", padding: "12px 16px", borderRadius: 12, border: `2px solid ${CI.border}`, fontSize: 16, outline: "none", letterSpacing: "4px", fontWeight: 800, textAlign: "center", boxSizing: "border-box" }}
                    onFocus={e => e.target.style.borderColor = CI.orange}
                    onBlur={e => e.target.style.borderColor = CI.border} />
                </div>
                {error && <div style={{ background: "#FEF0F0", border: "1px solid #F5AAAA", borderRadius: 10, padding: "10px 14px", color: "#8B1A1A", fontSize: 13, marginBottom: 16 }}>{error}</div>}
                <button onClick={rejoindre} disabled={loading || !code.trim()}
                  style={{ width: "100%", padding: 14, background: "linear-gradient(135deg,#009A44,#00C057)", color: "#fff", border: "none", borderRadius: 12, fontWeight: 800, fontSize: 15, cursor: loading || !code.trim() ? "not-allowed" : "pointer", opacity: !code.trim() ? 0.6 : 1, display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                  {loading ? <><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /> Connexion…</> : <>Rejoindre <ArrowRight size={16} /></>}
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
