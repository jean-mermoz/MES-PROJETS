import { useState } from "react";
import { login } from "../api";
import { CI } from "../theme";
import { Eye, EyeOff, AlertTriangle, Zap } from "lucide-react";

const DEMO_EMAIL = "demo@sentimentci.ci";
const DEMO_PWD   = "Demo1234!";

export default function Login({ onLogin, onGoRegister, onPricing }) {
  const [email, setEmail]       = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);
  const [showPwd, setShowPwd]   = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email || !password) return;
    setLoading(true); setError(null);
    try {
      const r = await login({ email, password });
      onLogin(r.data.user, r.data.access_token, r.data.organisation);
    } catch (err) {
      setError(err.response?.data?.detail || "Erreur de connexion.");
    } finally { setLoading(false); }
  };

  const lancerDemo = async () => {
    setLoading(true); setError(null);
    try {
      const r = await login({ email: DEMO_EMAIL, password: DEMO_PWD });
      onLogin(r.data.user, r.data.access_token, r.data.organisation);
    } catch {
      setError("Compte démo indisponible. Lancez d'abord : python demo_seed.py");
    } finally { setLoading(false); }
  };

  return (
    <div style={{
      width: "100%", minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      background: "linear-gradient(135deg, #FDF6EC 0%, #F5E4C5 50%, #E8F8EF 100%)",
    }}>
      <div style={{ width: "100%", maxWidth: 420, padding: "0 16px" }}>
        <div style={{ textAlign: "center", marginBottom: 32 }}>
          <div style={{
            width: 70, height: 70, borderRadius: 20, margin: "0 auto 14px",
            background: "linear-gradient(135deg,#E8720A,#F89B30,#009A44)",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 36, boxShadow: "0 8px 32px rgba(232,114,10,.35)",
          }}>🇨🇮</div>
          <div style={{ fontSize: 26, fontWeight: 900, color: CI.dark, letterSpacing: "-.5px" }}>SentimentCI</div>
          <div style={{ fontSize: 13, color: CI.muted, marginTop: 4 }}>Analyse des avis clients · Côte d'Ivoire</div>
        </div>

        <div style={{
          background: "#fff", borderRadius: 24,
          boxShadow: "0 8px 48px rgba(0,0,0,.10)",
          padding: "32px 28px",
          border: `1px solid ${CI.border}`,
        }}>
          <h2 style={{ fontSize: 22, fontWeight: 900, color: CI.dark, marginBottom: 6 }}>Connexion</h2>
          <p style={{ fontSize: 13, color: CI.muted, marginBottom: 24 }}>Accédez à votre espace d'analyse</p>

          {error && (
            <div style={{
              background: "#FEF0F0", border: "1.5px solid #F5AAAA",
              borderRadius: 10, padding: "10px 14px", marginBottom: 18,
              fontSize: 13, color: "#8B1A1A", fontWeight: 600,
              display: "flex", alignItems: "center", gap: 8,
            }}>
              <AlertTriangle size={15} /> {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: "block", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, marginBottom: 6 }}>
                Adresse email
              </label>
              <input
                type="email" value={email} onChange={e => setEmail(e.target.value)}
                placeholder="vous@example.com" required
                style={{ width: "100%", padding: "11px 14px", borderRadius: 10, fontSize: 14, border: `1.5px solid ${CI.border}`, outline: "none", transition: "border .2s" }}
                onFocus={e => e.target.style.borderColor = CI.orange}
                onBlur={e  => e.target.style.borderColor = CI.border}
              />
            </div>

            <div style={{ marginBottom: 24 }}>
              <label style={{ display: "block", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, marginBottom: 6 }}>
                Mot de passe
              </label>
              <div style={{ position: "relative" }}>
                <input
                  type={showPwd ? "text" : "password"} value={password} onChange={e => setPassword(e.target.value)}
                  placeholder="••••••••" required
                  style={{ width: "100%", padding: "11px 42px 11px 14px", borderRadius: 10, fontSize: 14, border: `1.5px solid ${CI.border}`, outline: "none", transition: "border .2s" }}
                  onFocus={e => e.target.style.borderColor = CI.orange}
                  onBlur={e  => e.target.style.borderColor = CI.border}
                />
                <button type="button" onClick={() => setShowPwd(v => !v)} style={{
                  position: "absolute", right: 12, top: "50%", transform: "translateY(-50%)",
                  background: "none", border: "none", cursor: "pointer", color: CI.muted,
                  display: "flex", alignItems: "center",
                }}>
                  {showPwd ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>

            <button type="submit" disabled={loading} style={{
              width: "100%", padding: "13px", borderRadius: 12, fontSize: 15, fontWeight: 800,
              background: loading ? "#D0B898" : "linear-gradient(135deg,#E8720A,#F89B30)",
              color: "#fff", border: "none", cursor: loading ? "not-allowed" : "pointer",
              boxShadow: "0 4px 16px rgba(232,114,10,.35)", transition: "opacity .2s",
            }}>
              {loading ? (
                <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                  <span style={{ width: 16, height: 16, border: "2.5px solid rgba(255,255,255,.4)", borderTopColor: "#fff", borderRadius: "50%", animation: "spin .7s linear infinite", display: "inline-block" }} />
                  Connexion…
                </span>
              ) : "Se connecter →"}
            </button>
          </form>

          {/* Bouton démo */}
          <div style={{ margin: "20px 0 0", padding: "14px 16px", background: "linear-gradient(135deg,#F3EEFF,#EDE0C8)", border: "1.5px solid #C4B5FD", borderRadius: 14 }}>
            <div style={{ fontSize: 11, fontWeight: 800, color: "#7C3AED", textTransform: "uppercase", letterSpacing: "1px", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
              <Zap size={12} /> Accès démo instantané
            </div>
            <div style={{ fontSize: 12, color: "#5B21B6", marginBottom: 10, lineHeight: 1.5 }}>
              35 avis pré-chargés · NPS calculé · Recommandations IA prêtes
            </div>
            <button onClick={lancerDemo} disabled={loading} style={{
              width: "100%", padding: "10px", borderRadius: 10, fontSize: 13, fontWeight: 800,
              background: "linear-gradient(135deg,#7C3AED,#A855F7)",
              color: "#fff", border: "none", cursor: loading ? "not-allowed" : "pointer",
              boxShadow: "0 3px 12px rgba(124,58,237,.35)", transition: "opacity .2s",
            }}
              onMouseEnter={e => { if (!loading) e.currentTarget.style.opacity = ".88"; }}
              onMouseLeave={e => e.currentTarget.style.opacity = "1"}>
              {loading ? "Connexion…" : "Essayer la démo →"}
            </button>
          </div>

          <div style={{ marginTop: 16, textAlign: "center", fontSize: 13, color: CI.muted }}>
            Pas encore de compte ?{" "}
            <button onClick={onGoRegister} style={{ background: "none", border: "none", color: CI.orange, fontWeight: 700, cursor: "pointer", fontSize: 13 }}>
              S'inscrire
            </button>
          </div>
        </div>

        <div style={{ textAlign: "center", marginTop: 16, fontSize: 12, color: CI.muted }}>
          {onPricing && (
            <button onClick={onPricing} style={{ background: "none", border: "none", cursor: "pointer", color: CI.orange, fontWeight: 700, fontSize: 12 }}>
              Voir les tarifs →
            </button>
          )}
        </div>
      </div>

    </div>
  );
}
