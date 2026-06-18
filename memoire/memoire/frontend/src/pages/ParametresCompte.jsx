import { useState, useEffect } from "react";
import { modifierCompte, changerMotDePasse, getMonOrg, getMembres, changerRoleMembre, retirerMembre, getConfigAlertes, saveConfigAlertes, getQuota, updateOrg, envoyerAlertesEmail } from "../api";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import { CI } from "../theme";
import { User, Lock, Copy, CheckCircle2, Loader2, Users, Crown, Shield, UserMinus, Bell, CreditCard, Zap, TrendingUp } from "lucide-react";

function initialesNom(nom) {
  if (!nom) return "?";
  const parts = nom.trim().split(" ");
  return parts.length >= 2 ? (parts[0][0] + parts[1][0]).toUpperCase() : parts[0].slice(0, 2).toUpperCase();
}

const PLAN_CFG = {
  gratuit:    { label: "Gratuit",    color: CI.muted,   desc: "100 analyses/mois · 1 utilisateur",             upgrade: "Passer à Pro" },
  pro:        { label: "Pro",        color: "#7C3AED",  desc: "5 000 analyses/mois · 5 utilisateurs · API",    upgrade: "Passer à Entreprise" },
  entreprise: { label: "Entreprise", color: CI.orange,  desc: "Illimité · Utilisateurs illimités · API + SLA", upgrade: null },
};

const ROLE_CFG = {
  owner: { label: "Propriétaire", Icon: Crown,  color: CI.orange },
  admin: { label: "Admin",         Icon: Shield, color: "#7C3AED" },
  membre:{ label: "Membre",        Icon: User,   color: CI.muted  },
};

export default function ParametresCompte({ user, org, onUpdateAuth }) {
  const [onglet, setOnglet] = useState("profil");

  // Profil
  const [nom,    setNom]    = useState(user?.nom || "");
  const [email,  setEmail]  = useState(user?.email || "");
  const [saving, setSaving] = useState(false);
  const [profMsg,setProfMsg]= useState(null);

  // Mot de passe
  const [ancien,      setAncien]      = useState("");
  const [nouveau,     setNouveau]     = useState("");
  const [confirmMdp,  setConfirmMdp]  = useState("");
  const [mdpSaving,   setMdpSaving]   = useState(false);
  const [mdpMsg,      setMdpMsg]      = useState(null);

  // Organisation
  const [orgData,    setOrgData]    = useState(null);
  const [membres,    setMembres]    = useState([]);
  const [orgLoad,    setOrgLoad]    = useState(false);
  const [copied,     setCopied]     = useState(false);
  const [orgNom,     setOrgNom]     = useState("");
  const [orgNomSaving, setOrgNomSaving] = useState(false);
  const [orgNomMsg,  setOrgNomMsg]  = useState(null);

  // Alertes email
  const [alerteEmail,    setAlerteEmail]    = useState("");
  const [seuilAlerte,    setSeuilAlerte]    = useState(60);
  const [smtpHost,       setSmtpHost]       = useState("smtp.gmail.com");
  const [smtpPort,       setSmtpPort]       = useState(587);
  const [smtpUser,       setSmtpUser]       = useState("");
  const [smtpPassword,   setSmtpPassword]   = useState("");
  const [smtpPasswordSet, setSmtpPasswordSet] = useState(false);
  const [alerteSaving,   setAlerteSaving]   = useState(false);
  const [alerteMsg,      setAlerteMsg]      = useState(null);
  const [alerteLoaded,   setAlerteLoaded]   = useState(false);
  const [smtpTestPwd,    setSmtpTestPwd]    = useState("");
  const [testSending,    setTestSending]    = useState(false);
  const [testMsg,        setTestMsg]        = useState(null);

  // Facturation
  const [quota,      setQuota]      = useState(null);
  const [quotaLoad,  setQuotaLoad]  = useState(false);

  useEffect(() => {
    if (onglet === "organisation") {
      setOrgLoad(true);
      Promise.all([getMonOrg(), getMembres()])
        .then(([orgR, memR]) => {
          setOrgData(orgR.data);
          setOrgNom(orgR.data?.nom || "");
          setMembres(memR.data.membres || []);
        })
        .catch(() => {})
        .finally(() => setOrgLoad(false));
    }
    if (onglet === "alertes" && !alerteLoaded) {
      getConfigAlertes()
        .then(r => {
          const d = r.data;
          setAlerteEmail(d.alerte_email || "");
          setSeuilAlerte(d.seuil_alerte ?? 60);
          setSmtpHost(d.smtp_host || "smtp.gmail.com");
          setSmtpPort(d.smtp_port ?? 587);
          setSmtpUser(d.smtp_user || "");
          setSmtpPasswordSet(d.smtp_password_set || false);
          setAlerteLoaded(true);
        })
        .catch(() => {});
    }
    if (onglet === "facturation") {
      setQuotaLoad(true);
      getQuota()
        .then(r => setQuota(r.data))
        .catch(() => {})
        .finally(() => setQuotaLoad(false));
    }
  }, [onglet]);

  const sauvegarderProfil = async () => {
    setSaving(true); setProfMsg(null);
    try {
      const r = await modifierCompte({ nom: nom.trim(), email: email.trim() });
      if (onUpdateAuth) onUpdateAuth({ ...user, nom: r.data.user.nom, email: r.data.user.email }, r.data.access_token);
      setProfMsg({ type: "ok", msg: "Profil mis à jour avec succès." });
    } catch (e) {
      setProfMsg({ type: "err", msg: e.response?.data?.detail || "Erreur lors de la mise à jour." });
    } finally { setSaving(false); }
  };

  const changerMdp = async () => {
    if (nouveau !== confirmMdp) return setMdpMsg({ type: "err", msg: "Les mots de passe ne correspondent pas." });
    if (nouveau.length < 6)    return setMdpMsg({ type: "err", msg: "Mot de passe trop court (6 caractères minimum)." });
    setMdpSaving(true); setMdpMsg(null);
    try {
      await changerMotDePasse({ ancien_mot_de_passe: ancien, nouveau_mot_de_passe: nouveau });
      setMdpMsg({ type: "ok", msg: "Mot de passe modifié avec succès." });
      setAncien(""); setNouveau(""); setConfirmMdp("");
    } catch (e) {
      setMdpMsg({ type: "err", msg: e.response?.data?.detail || "Erreur lors du changement." });
    } finally { setMdpSaving(false); }
  };

  const changerRole = async (userId, role) => {
    await changerRoleMembre(userId, role).catch(() => {});
    setMembres(m => m.map(x => x.user_id === userId ? { ...x, role } : x));
  };

  const retirer = async (userId) => {
    if (!window.confirm(`Retirer ce membre de l'organisation ?`)) return;
    await retirerMembre(userId).catch(() => {});
    setMembres(m => m.filter(x => x.user_id !== userId));
  };

  const renommerOrg = async () => {
    if (!orgNom.trim()) return;
    setOrgNomSaving(true); setOrgNomMsg(null);
    try {
      await updateOrg(orgNom.trim());
      setOrgNomMsg({ type: "ok", msg: "Nom de l'organisation mis à jour." });
      setOrgData(d => ({ ...d, nom: orgNom.trim() }));
    } catch (e) {
      setOrgNomMsg({ type: "err", msg: e.response?.data?.detail || "Erreur lors de la mise à jour." });
    } finally { setOrgNomSaving(false); }
  };

  const copierCode = () => {
    navigator.clipboard.writeText(orgData?.invite_code || "");
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const envoyerTestEmail = async () => {
    if (!alerteEmail.trim()) return setTestMsg({ type: "err", msg: "Configurez d'abord un email destinataire." });
    if (!smtpUser.trim())    return setTestMsg({ type: "err", msg: "Configurez d'abord l'email expéditeur (SMTP)." });
    if (!smtpTestPwd.trim()) return setTestMsg({ type: "err", msg: "Entrez le mot de passe SMTP pour l'envoi." });
    setTestSending(true); setTestMsg(null);
    try {
      const r = await envoyerAlertesEmail({ expediteur: smtpUser, destinataire: alerteEmail, mot_de_passe: smtpTestPwd, smtp_host: smtpHost, smtp_port: smtpPort });
      const nb = r.data.nb_alertes;
      setTestMsg({ type: "ok", msg: `Email envoyé à ${r.data.destinataire}. ${nb > 0 ? `${nb} alerte(s) active(s) signalée(s).` : "Aucune alerte active — situation normale."}` });
    } catch (e) {
      setTestMsg({ type: "err", msg: e.response?.data?.detail || "Erreur lors de l'envoi. Vérifiez les paramètres SMTP." });
    } finally { setTestSending(false); }
  };

  const sauvegarderAlertes = async () => {
    setAlerteSaving(true); setAlerteMsg(null);
    try {
      await saveConfigAlertes({
        alerte_email:  alerteEmail || null,
        seuil_alerte:  seuilAlerte,
        smtp_host:     smtpHost,
        smtp_port:     smtpPort,
        smtp_user:     smtpUser || null,
        smtp_password: smtpPassword || undefined,
      });
      setAlerteMsg({ type: "ok", msg: "Configuration sauvegardée." });
      if (smtpPassword) setSmtpPassword("");
      setSmtpPasswordSet(true);
    } catch (e) {
      setAlerteMsg({ type: "err", msg: e.response?.data?.detail || "Erreur lors de la sauvegarde." });
    } finally { setAlerteSaving(false); }
  };

  const plan = PLAN_CFG[org?.plan || "gratuit"];

  const ONGLETS = [
    { key: "profil",       label: "Mon profil",    Icon: User },
    { key: "securite",     label: "Sécurité",       Icon: Lock },
    { key: "organisation", label: "Organisation",   Icon: Users },
    { key: "alertes",      label: "Alertes email",  Icon: Bell },
    { key: "facturation",  label: "Facturation",    Icon: CreditCard },
  ];

  return (
    <div className="page-content">
      <PageHeader badge="⚙️ Paramètres" title="Mon compte" subtitle="Gérez votre profil, sécurité et organisation" />

      {/* Onglets */}
      <div style={{ display: "flex", gap: 4, marginBottom: 24, borderBottom: `1.5px solid ${CI.border}` }}>
        {ONGLETS.map(({ key, label, Icon }) => (
          <button key={key} onClick={() => setOnglet(key)}
            style={{ padding: "9px 18px", border: "none", fontSize: 13, fontWeight: 700, cursor: "pointer", background: "transparent", color: onglet === key ? CI.orange : CI.muted, borderBottom: onglet === key ? `3px solid ${CI.orange}` : "3px solid transparent", borderRadius: "8px 8px 0 0", marginBottom: -2, display: "inline-flex", alignItems: "center", gap: 6 }}>
            <Icon size={14} /> {label}
          </button>
        ))}
      </div>

      {/* Profil */}
      {onglet === "profil" && (
        <div className="card" style={{ maxWidth: 520 }}>
          <SectionTitle>Informations personnelles</SectionTitle>

          {/* Avatar */}
          <div style={{ display: "flex", alignItems: "center", gap: 16, margin: "16px 0 24px" }}>
            <div style={{ width: 64, height: 64, borderRadius: 18, background: "linear-gradient(135deg,#009A44,#00C057)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 22, fontWeight: 900, color: "#fff", boxShadow: "0 4px 16px rgba(0,154,68,.3)" }}>
              {initialesNom(nom)}
            </div>
            <div>
              <div style={{ fontWeight: 800, fontSize: 15, color: CI.dark }}>{nom}</div>
              <div style={{ fontSize: 12, color: CI.muted }}>{email}</div>
            </div>
          </div>

          {[
            { label: "Nom complet", value: nom, setter: setNom, placeholder: "Votre nom" },
            { label: "Adresse email", value: email, setter: setEmail, placeholder: "votre@email.com", type: "email" },
          ].map(({ label, value, setter, placeholder, type }) => (
            <div key={label} style={{ marginBottom: 18 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>{label}</label>
              <input type={type || "text"} value={value} onChange={e => setter(e.target.value)} placeholder={placeholder}
                style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                onFocus={e => e.target.style.borderColor = CI.orange}
                onBlur={e => e.target.style.borderColor = CI.border} />
            </div>
          ))}

          {profMsg && (
            <div style={{ padding: "10px 14px", borderRadius: 10, marginBottom: 14, background: profMsg.type === "ok" ? "#E8F8EF" : "#FEF0F0", color: profMsg.type === "ok" ? "#1A6635" : "#8B1A1A", border: `1px solid ${profMsg.type === "ok" ? "#7DD4A6" : "#F5AAAA"}`, fontSize: 13, fontWeight: 600 }}>
              {profMsg.msg}
            </div>
          )}
          <button onClick={sauvegarderProfil} disabled={saving}
            style={{ padding: "11px 28px", background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 14, cursor: "pointer", display: "flex", alignItems: "center", gap: 7 }}>
            {saving ? <><Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /> Sauvegarde…</> : <><CheckCircle2 size={14} /> Sauvegarder</>}
          </button>
        </div>
      )}

      {/* Sécurité */}
      {onglet === "securite" && (
        <div className="card" style={{ maxWidth: 520 }}>
          <SectionTitle>Changer le mot de passe</SectionTitle>
          <div style={{ marginTop: 16 }}>
            {[
              { label: "Mot de passe actuel", value: ancien, setter: setAncien },
              { label: "Nouveau mot de passe", value: nouveau, setter: setNouveau },
              { label: "Confirmer le nouveau", value: confirmMdp, setter: setConfirmMdp },
            ].map(({ label, value, setter }) => (
              <div key={label} style={{ marginBottom: 18 }}>
                <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>{label}</label>
                <input type="password" value={value} onChange={e => setter(e.target.value)}
                  style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                  onFocus={e => e.target.style.borderColor = CI.orange}
                  onBlur={e => e.target.style.borderColor = CI.border} />
              </div>
            ))}
            {mdpMsg && (
              <div style={{ padding: "10px 14px", borderRadius: 10, marginBottom: 14, background: mdpMsg.type === "ok" ? "#E8F8EF" : "#FEF0F0", color: mdpMsg.type === "ok" ? "#1A6635" : "#8B1A1A", border: `1px solid ${mdpMsg.type === "ok" ? "#7DD4A6" : "#F5AAAA"}`, fontSize: 13, fontWeight: 600 }}>
                {mdpMsg.msg}
              </div>
            )}
            <button onClick={changerMdp} disabled={mdpSaving}
              style={{ padding: "11px 28px", background: "linear-gradient(135deg,#1A4A7A,#2563EB)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 14, cursor: "pointer", display: "flex", alignItems: "center", gap: 7 }}>
              {mdpSaving ? <><Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /> Mise à jour…</> : <><Lock size={14} /> Modifier le mot de passe</>}
            </button>
          </div>
        </div>
      )}

      {/* Alertes email */}
      {onglet === "alertes" && (
        <div style={{ maxWidth: 580 }}>
          <div className="card" style={{ marginBottom: 20 }}>
            <SectionTitle>Destinataire & seuil d'alerte</SectionTitle>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7, margin: "10px 0 20px" }}>
              SentimentCI enverra automatiquement un email quand la satisfaction tombe sous le seuil configuré.
            </p>

            <div style={{ marginBottom: 18 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>Email destinataire des alertes</label>
              <input type="email" value={alerteEmail} onChange={e => setAlerteEmail(e.target.value)}
                placeholder="responsable@entreprise.com"
                style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                onFocus={e => e.target.style.borderColor = CI.orange}
                onBlur={e => e.target.style.borderColor = CI.border} />
            </div>

            <div style={{ marginBottom: 18 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>
                Seuil satisfaction : <span style={{ color: CI.orange }}>{seuilAlerte}%</span>
              </label>
              <input type="range" min={10} max={90} value={seuilAlerte} onChange={e => setSeuilAlerte(Number(e.target.value))}
                style={{ width: "100%", accentColor: CI.orange }} />
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: CI.muted, marginTop: 4 }}>
                <span>10% (très tolérant)</span><span>90% (très strict)</span>
              </div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 20 }}>
            <SectionTitle>Configuration SMTP</SectionTitle>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7, margin: "10px 0 20px" }}>
              Utilisez Gmail : activez "Accès pour les applications moins sécurisées" ou créez un mot de passe d'application.
            </p>

            {[
              { label: "Serveur SMTP", value: smtpHost, setter: setSmtpHost, placeholder: "smtp.gmail.com" },
              { label: "Port", value: smtpPort, setter: v => setSmtpPort(Number(v)), placeholder: "587", type: "number" },
              { label: "Email expéditeur", value: smtpUser, setter: setSmtpUser, placeholder: "votre@gmail.com", type: "email" },
            ].map(({ label, value, setter, placeholder, type }) => (
              <div key={label} style={{ marginBottom: 16 }}>
                <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>{label}</label>
                <input type={type || "text"} value={value} onChange={e => setter(e.target.value)} placeholder={placeholder}
                  style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                  onFocus={e => e.target.style.borderColor = CI.orange}
                  onBlur={e => e.target.style.borderColor = CI.border} />
              </div>
            ))}

            <div style={{ marginBottom: 16 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>
                Mot de passe SMTP {smtpPasswordSet && !smtpPassword && <span style={{ color: CI.green, fontWeight: 600 }}>— déjà configuré</span>}
              </label>
              <input type="password" value={smtpPassword} onChange={e => setSmtpPassword(e.target.value)}
                placeholder={smtpPasswordSet ? "Laisser vide pour conserver l'actuel" : "Mot de passe d'application Gmail"}
                style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                onFocus={e => e.target.style.borderColor = CI.orange}
                onBlur={e => e.target.style.borderColor = CI.border} />
            </div>
          </div>

          {alerteMsg && (
            <div style={{ padding: "10px 14px", borderRadius: 10, marginBottom: 14, background: alerteMsg.type === "ok" ? "#E8F8EF" : "#FEF0F0", color: alerteMsg.type === "ok" ? "#1A6635" : "#8B1A1A", border: `1px solid ${alerteMsg.type === "ok" ? "#7DD4A6" : "#F5AAAA"}`, fontSize: 13, fontWeight: 600 }}>
              {alerteMsg.msg}
            </div>
          )}
          <button onClick={sauvegarderAlertes} disabled={alerteSaving}
            style={{ padding: "11px 28px", background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 14, cursor: "pointer", display: "flex", alignItems: "center", gap: 7 }}>
            {alerteSaving ? <><Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /> Sauvegarde…</> : <><Bell size={14} /> Sauvegarder les alertes</>}
          </button>

          {/* Envoi test */}
          <div className="card" style={{ marginTop: 24 }}>
            <SectionTitle>Tester l'envoi d'un rapport</SectionTitle>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7, margin: "10px 0 16px" }}>
              Envoie immédiatement un rapport de situation à l'adresse configurée ci-dessus.
            </p>
            <div style={{ marginBottom: 14 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: CI.muted, display: "block", marginBottom: 7, textTransform: "uppercase", letterSpacing: ".5px" }}>Mot de passe SMTP (requis)</label>
              <input type="password" value={smtpTestPwd} onChange={e => setSmtpTestPwd(e.target.value)}
                placeholder="Mot de passe d'application Gmail"
                style={{ width: "100%", padding: "11px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none", boxSizing: "border-box" }}
                onFocus={e => e.target.style.borderColor = CI.orange}
                onBlur={e => e.target.style.borderColor = CI.border} />
            </div>
            {testMsg && (
              <div style={{ padding: "10px 14px", borderRadius: 10, marginBottom: 14, background: testMsg.type === "ok" ? "#E8F8EF" : "#FEF0F0", color: testMsg.type === "ok" ? "#1A6635" : "#8B1A1A", border: `1px solid ${testMsg.type === "ok" ? "#7DD4A6" : "#F5AAAA"}`, fontSize: 13, fontWeight: 600 }}>
                {testMsg.msg}
              </div>
            )}
            <button onClick={envoyerTestEmail} disabled={testSending}
              style={{ padding: "11px 28px", background: "linear-gradient(135deg,#1A4A7A,#2563EB)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 14, cursor: "pointer", display: "flex", alignItems: "center", gap: 7, opacity: testSending ? .7 : 1 }}>
              {testSending ? <><Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /> Envoi…</> : <><Bell size={14} /> Envoyer un rapport maintenant</>}
            </button>
          </div>
        </div>
      )}

      {/* Facturation */}
      {onglet === "facturation" && (
        <div style={{ maxWidth: 580 }}>
          {quotaLoad ? (
            <div style={{ padding: 40, textAlign: "center" }}><Loader2 size={32} style={{ margin: "0 auto", display: "block", animation: "spin .7s linear infinite", color: CI.muted }} /></div>
          ) : (
            <>
              {/* Carte usage */}
              <div className="card" style={{ marginBottom: 20 }}>
                <SectionTitle>Utilisation ce mois</SectionTitle>
                <div style={{ margin: "18px 0" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
                    <span style={{ fontSize: 13, fontWeight: 700, color: CI.text }}>Analyses effectuées</span>
                    <span style={{ fontSize: 13, fontWeight: 900, color: CI.orange }}>
                      {quota?.used ?? 0} / {quota?.max ?? 100}
                    </span>
                  </div>
                  <div style={{ height: 12, borderRadius: 99, background: "#EDE0C8", overflow: "hidden" }}>
                    <div style={{
                      height: "100%",
                      width: `${Math.min(100, ((quota?.used ?? 0) / (quota?.max ?? 100)) * 100)}%`,
                      borderRadius: 99,
                      background: (() => {
                        const pct = (quota?.used ?? 0) / (quota?.max ?? 100);
                        return pct > 0.9 ? "#C00000" : pct > 0.7 ? "#F89B30" : "linear-gradient(90deg,#009A44,#00C958)";
                      })(),
                      transition: "width .5s ease",
                    }} />
                  </div>
                  <div style={{ fontSize: 11, color: CI.muted, marginTop: 6 }}>
                    {Math.round(((quota?.used ?? 0) / (quota?.max ?? 100)) * 100)}% utilisé · Remise à zéro le 1er du mois
                  </div>
                </div>
              </div>

              {/* Plan actuel */}
              <div className="card" style={{ marginBottom: 20 }}>
                <SectionTitle>Plan actuel</SectionTitle>
                <div style={{ margin: "16px 0", padding: "16px 20px", background: `${plan.color}10`, border: `2px solid ${plan.color}40`, borderRadius: 14 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
                    <div style={{ width: 40, height: 40, borderRadius: 10, background: plan.color, display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <Zap size={20} color="#fff" />
                    </div>
                    <div>
                      <div style={{ fontWeight: 900, fontSize: 18, color: plan.color }}>{plan.label}</div>
                      <div style={{ fontSize: 12, color: CI.muted }}>{plan.desc}</div>
                    </div>
                  </div>
                </div>

                {plan.upgrade && (
                  <div style={{ padding: "16px 20px", background: "linear-gradient(135deg,rgba(124,58,237,.06),rgba(232,114,10,.05))", border: "1.5px solid rgba(124,58,237,.2)", borderRadius: 14 }}>
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
                      <div>
                        <div style={{ fontWeight: 800, fontSize: 14, color: CI.dark, marginBottom: 4 }}>Passez au niveau supérieur</div>
                        <div style={{ fontSize: 12, color: CI.muted }}>Débloquez plus d'analyses, d'utilisateurs et de fonctionnalités</div>
                      </div>
                      <button style={{ background: "linear-gradient(135deg,#7C3AED,#9333EA)", color: "#fff", border: "none", borderRadius: 10, padding: "10px 20px", fontSize: 13, fontWeight: 800, cursor: "pointer", whiteSpace: "nowrap", display: "flex", alignItems: "center", gap: 7 }}>
                        <TrendingUp size={14} /> {plan.upgrade}
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Plans comparatif */}
              <div className="card">
                <SectionTitle>Comparatif des plans</SectionTitle>
                <div style={{ marginTop: 16, display: "flex", flexDirection: "column", gap: 10 }}>
                  {[
                    { plan: "Gratuit",    color: CI.muted,  analyses: "100/mois",  users: "1",         api: false, prix: "Gratuit" },
                    { plan: "Pro",        color: "#7C3AED", analyses: "5 000/mois", users: "5",         api: true,  prix: "25 000 FCFA/mois" },
                    { plan: "Entreprise", color: CI.orange, analyses: "Illimité",   users: "Illimité",  api: true,  prix: "Sur devis" },
                  ].map(p => (
                    <div key={p.plan} style={{ display: "flex", alignItems: "center", padding: "12px 16px", background: org?.plan === p.plan.toLowerCase() ? `${p.color}10` : "#FAFAFA", border: `1.5px solid ${org?.plan === p.plan.toLowerCase() ? p.color : CI.border}`, borderRadius: 12 }}>
                      <div style={{ width: 10, height: 10, borderRadius: "50%", background: p.color, marginRight: 12, flexShrink: 0 }} />
                      <div style={{ flex: 1 }}>
                        <div style={{ fontWeight: 800, fontSize: 13, color: p.color }}>{p.plan}</div>
                        <div style={{ fontSize: 11, color: CI.muted }}>{p.analyses} · {p.users} utilisateur{p.users !== "1" ? "s" : ""}{p.api ? " · API" : ""}</div>
                      </div>
                      <div style={{ fontSize: 12, fontWeight: 700, color: CI.text }}>{p.prix}</div>
                      {org?.plan === p.plan.toLowerCase() && (
                        <span style={{ marginLeft: 10, fontSize: 10, fontWeight: 800, color: p.color, background: `${p.color}18`, borderRadius: 99, padding: "3px 10px" }}>ACTUEL</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      )}

      {/* Organisation */}
      {onglet === "organisation" && (
        <>
          {orgLoad ? (
            <div style={{ padding: 40, textAlign: "center", color: CI.muted }}>
              <Loader2 size={32} style={{ margin: "0 auto 10px", display: "block", animation: "spin .7s linear infinite" }} />
            </div>
          ) : (
            <>
              {/* Infos org */}
              <div className="card" style={{ marginBottom: 20 }}>
                <SectionTitle>Informations de l'organisation</SectionTitle>
                <div style={{ marginTop: 14, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                  {[
                    { label: "Nom", value: orgData?.nom },
                    { label: "Plan", value: <span style={{ fontWeight: 800, color: plan.color }}>{plan.label}</span> },
                    { label: "Analyses ce mois", value: `${orgData?.nb_analyses_mois || 0} / ${orgData?.max_analyses || 100}` },
                    { label: "Membres", value: membres.length },
                  ].map(({ label, value }) => (
                    <div key={label} style={{ background: CI.bg, borderRadius: 12, padding: "12px 16px" }}>
                      <div style={{ fontSize: 10, fontWeight: 800, color: CI.muted, textTransform: "uppercase", letterSpacing: ".8px", marginBottom: 4 }}>{label}</div>
                      <div style={{ fontWeight: 700, color: CI.text, fontSize: 14 }}>{value}</div>
                    </div>
                  ))}
                </div>

                {/* Renommer l'organisation */}
                <div style={{ marginTop: 20, paddingTop: 18, borderTop: `1px solid ${CI.border}` }}>
                  <div style={{ fontSize: 12, fontWeight: 700, color: CI.muted, textTransform: "uppercase", letterSpacing: ".5px", marginBottom: 10 }}>Renommer l'organisation</div>
                  <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                    <input
                      type="text"
                      value={orgNom}
                      onChange={e => setOrgNom(e.target.value)}
                      onKeyDown={e => e.key === "Enter" && renommerOrg()}
                      placeholder="Nouveau nom de l'organisation"
                      style={{ flex: 1, padding: "10px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none" }}
                      onFocus={e => e.target.style.borderColor = CI.orange}
                      onBlur={e => e.target.style.borderColor = CI.border}
                    />
                    <button onClick={renommerOrg} disabled={orgNomSaving || !orgNom.trim()}
                      style={{ padding: "10px 20px", background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 13, cursor: "pointer", whiteSpace: "nowrap", display: "flex", alignItems: "center", gap: 6, opacity: orgNomSaving || !orgNom.trim() ? .6 : 1 }}>
                      {orgNomSaving ? <><Loader2 size={13} style={{ animation: "spin .7s linear infinite" }} /> Sauvegarde…</> : <><CheckCircle2 size={13} /> Renommer</>}
                    </button>
                  </div>
                  {orgNomMsg && (
                    <div style={{ marginTop: 8, padding: "8px 12px", borderRadius: 8, background: orgNomMsg.type === "ok" ? "#E8F8EF" : "#FEF0F0", color: orgNomMsg.type === "ok" ? "#1A6635" : "#8B1A1A", border: `1px solid ${orgNomMsg.type === "ok" ? "#7DD4A6" : "#F5AAAA"}`, fontSize: 12, fontWeight: 600 }}>
                      {orgNomMsg.msg}
                    </div>
                  )}
                </div>

                {/* Code d'invitation */}
                <div style={{ marginTop: 18, padding: "14px 18px", background: "linear-gradient(135deg,rgba(232,114,10,.08),rgba(0,154,68,.06))", border: `1.5px solid ${CI.border}`, borderRadius: 14, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
                  <div>
                    <div style={{ fontSize: 11, fontWeight: 700, color: CI.muted, marginBottom: 4 }}>CODE D'INVITATION</div>
                    <div style={{ fontSize: 22, fontWeight: 900, color: CI.orange, letterSpacing: 4 }}>{orgData?.invite_code}</div>
                    <div style={{ fontSize: 11, color: CI.muted, marginTop: 2 }}>Partagez ce code pour inviter des membres</div>
                  </div>
                  <button onClick={copierCode}
                    style={{ background: copied ? CI.green : "rgba(232,114,10,.15)", border: "none", borderRadius: 10, padding: "10px 18px", color: copied ? "#fff" : CI.orange, fontWeight: 700, fontSize: 13, cursor: "pointer", display: "flex", alignItems: "center", gap: 7, transition: "all .2s", flexShrink: 0 }}>
                    {copied ? <><CheckCircle2 size={14} /> Copié !</> : <><Copy size={14} /> Copier</>}
                  </button>
                </div>

                {plan.upgrade && (
                  <div style={{ marginTop: 14, padding: "12px 16px", background: "linear-gradient(135deg,rgba(124,58,237,.06),rgba(232,114,10,.05))", border: "1px solid rgba(124,58,237,.2)", borderRadius: 12, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                    <div style={{ fontSize: 12, color: CI.muted }}>{plan.desc}</div>
                    <button style={{ background: "linear-gradient(135deg,#7C3AED,#9333EA)", color: "#fff", border: "none", borderRadius: 8, padding: "7px 16px", fontSize: 12, fontWeight: 700, cursor: "pointer" }}>
                      {plan.upgrade}
                    </button>
                  </div>
                )}
              </div>

              {/* Membres */}
              <div className="card" style={{ padding: 0, overflow: "hidden" }}>
                <div style={{ padding: "16px 20px", borderBottom: `1px solid ${CI.border}` }}>
                  <SectionTitle>Membres ({membres.length})</SectionTitle>
                </div>
                {membres.map((m, i) => {
                  const rCfg = ROLE_CFG[m.role] || ROLE_CFG.membre;
                  const isCurrentUser = m.email === user?.email;
                  return (
                    <div key={m.id} style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 20px", borderTop: i > 0 ? `1px solid ${CI.border}` : "none" }}>
                      <div style={{ width: 38, height: 38, borderRadius: 10, background: "linear-gradient(135deg,#009A44,#00C057)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 14, fontWeight: 900, color: "#fff", flexShrink: 0 }}>
                        {initialesNom(m.nom)}
                      </div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ fontWeight: 700, fontSize: 14, color: CI.text }}>{m.nom} {isCurrentUser && <span style={{ fontSize: 10, color: CI.muted }}>(vous)</span>}</div>
                        <div style={{ fontSize: 12, color: CI.muted }}>{m.email}</div>
                      </div>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <span style={{ display: "inline-flex", alignItems: "center", gap: 5, background: `${rCfg.color}18`, border: `1px solid ${rCfg.color}40`, color: rCfg.color, borderRadius: 99, padding: "4px 12px", fontSize: 11, fontWeight: 700 }}>
                          <rCfg.Icon size={11} /> {rCfg.label}
                        </span>
                        {!isCurrentUser && m.role !== "owner" && (
                          <button onClick={() => retirer(m.user_id)}
                            title="Retirer de l'organisation"
                            style={{ background: "rgba(139,26,26,.08)", border: "1px solid rgba(139,26,26,.2)", borderRadius: 8, padding: "5px 8px", color: "#8B1A1A", cursor: "pointer" }}>
                            <UserMinus size={13} />
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
}
