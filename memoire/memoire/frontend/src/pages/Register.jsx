import { useState } from "react";
import { register } from "../api";
import { CI } from "../theme";
import { Eye, EyeOff, AlertTriangle } from "lucide-react";

export default function Register({ onLogin, onGoLogin }) {
  const [nom, setNom]           = useState("");
  const [email, setEmail]       = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm]   = useState("");
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);
  const [showPwd, setShowPwd]   = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (password !== confirm) { setError("Les mots de passe ne correspondent pas."); return; }
    if (password.length < 6)  { setError("Mot de passe trop court (6 caractères minimum)."); return; }
    setLoading(true); setError(null);
    try {
      const r = await register({ nom, email, password });
      onLogin(r.data.user, r.data.access_token, r.data.organisation);
    } catch (err) {
      setError(err.response?.data?.detail || "Erreur lors de l'inscription.");
    } finally { setLoading(false); }
  };

  const inputStyle = (focus) => ({
    width: "100%", padding: "11px 14px", borderRadius: 10, fontSize: 14,
    border: `1.5px solid ${focus ? CI.orange : CI.border}`, outline: "none", transition: "border .2s",
  });

  const [focused, setFocused] = useState({});
  const onFocus = (k) => setFocused(f => ({ ...f, [k]: true }));
  const onBlur  = (k) => setFocused(f => ({ ...f, [k]: false }));

  return (
    <div style={{
      width: "100%", minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      background: "linear-gradient(135deg, #FDF6EC 0%, #F5E4C5 50%, #E8F8EF 100%)",
    }}>
      <div style={{ width: "100%", maxWidth: 420, padding: "0 16px" }}>
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{
            width: 70, height: 70, borderRadius: 20, margin: "0 auto 14px",
            background: "linear-gradient(135deg,#E8720A,#F89B30,#009A44)",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 36, boxShadow: "0 8px 32px rgba(232,114,10,.35)",
          }}>🇨🇮</div>
          <div style={{ fontSize: 26, fontWeight: 900, color: CI.dark, letterSpacing: "-.5px" }}>SentimentCI</div>
          <div style={{ fontSize: 13, color: CI.muted, marginTop: 4 }}>Créez votre compte</div>
        </div>

        <div style={{
          background: "#fff", borderRadius: 24,
          boxShadow: "0 8px 48px rgba(0,0,0,.10)",
          padding: "32px 28px",
          border: `1px solid ${CI.border}`,
        }}>
          <h2 style={{ fontSize: 22, fontWeight: 900, color: CI.dark, marginBottom: 6 }}>Inscription</h2>
          <p style={{ fontSize: 13, color: CI.muted, marginBottom: 24 }}>Rejoignez la plateforme SentimentCI</p>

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
            {[
              { key: "nom",   label: "Nom complet",     type: "text",  val: nom,   set: setNom,   placeholder: "Jean Kouassi" },
              { key: "email", label: "Adresse email",   type: "email", val: email, set: setEmail, placeholder: "vous@example.com" },
            ].map(f => (
              <div key={f.key} style={{ marginBottom: 16 }}>
                <label style={{ display: "block", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, marginBottom: 6 }}>
                  {f.label}
                </label>
                <input type={f.type} value={f.val} onChange={e => f.set(e.target.value)}
                  placeholder={f.placeholder} required
                  style={inputStyle(focused[f.key])}
                  onFocus={() => onFocus(f.key)} onBlur={() => onBlur(f.key)}
                />
              </div>
            ))}

            <div style={{ marginBottom: 16 }}>
              <label style={{ display: "block", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, marginBottom: 6 }}>
                Mot de passe
              </label>
              <div style={{ position: "relative" }}>
                <input type={showPwd ? "text" : "password"} value={password} onChange={e => setPassword(e.target.value)}
                  placeholder="6 caractères minimum" required
                  style={{ ...inputStyle(focused.pwd), paddingRight: 42 }}
                  onFocus={() => onFocus("pwd")} onBlur={() => onBlur("pwd")}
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

            <div style={{ marginBottom: 24 }}>
              <label style={{ display: "block", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, marginBottom: 6 }}>
                Confirmer le mot de passe
              </label>
              <input type="password" value={confirm} onChange={e => setConfirm(e.target.value)}
                placeholder="••••••••" required
                style={{
                  ...inputStyle(focused.confirm),
                  borderColor: confirm && confirm !== password ? "#F5AAAA" : focused.confirm ? CI.orange : CI.border,
                }}
                onFocus={() => onFocus("confirm")} onBlur={() => onBlur("confirm")}
              />
              {confirm && confirm !== password && (
                <div style={{ fontSize: 11, color: "#C53030", marginTop: 4, fontWeight: 600, display: "flex", alignItems: "center", gap: 5 }}>
                  <AlertTriangle size={12} /> Les mots de passe ne correspondent pas
                </div>
              )}
            </div>

            <button type="submit" disabled={loading} style={{
              width: "100%", padding: "13px", borderRadius: 12, fontSize: 15, fontWeight: 800,
              background: loading ? "#D0B898" : "linear-gradient(135deg,#009A44,#00C057)",
              color: "#fff", border: "none", cursor: loading ? "not-allowed" : "pointer",
              boxShadow: "0 4px 16px rgba(0,154,68,.3)", transition: "opacity .2s",
            }}>
              {loading ? (
                <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                  <span style={{ width: 16, height: 16, border: "2.5px solid rgba(255,255,255,.4)", borderTopColor: "#fff", borderRadius: "50%", animation: "spin .7s linear infinite", display: "inline-block" }} />
                  Création du compte…
                </span>
              ) : "Créer mon compte →"}
            </button>
          </form>

          <div style={{ marginTop: 20, textAlign: "center", fontSize: 13, color: CI.muted }}>
            Déjà un compte ?{" "}
            <button onClick={onGoLogin} style={{ background: "none", border: "none", color: CI.orange, fontWeight: 700, cursor: "pointer", fontSize: 13 }}>
              Se connecter
            </button>
          </div>
        </div>

        <div style={{ textAlign: "center", marginTop: 20, fontSize: 11, color: CI.muted }}>
          🎓 Master 2 · NLP & ML · Côte d'Ivoire 2025
        </div>
      </div>

    </div>
  );
}
