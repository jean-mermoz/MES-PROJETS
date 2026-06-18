import { useState, useEffect } from "react";
import {
  LayoutDashboard, Search, ListChecks, FileSpreadsheet,
  Globe, Package, TrendingUp, Bot, FileText, LogOut,
  Bell, Settings, Key, Users, ChevronDown, ChevronUp,
  AlertOctagon, Info, CheckCircle2, AlertTriangle, Plug,
  Lightbulb, BarChart3, Layers,
} from "lucide-react";
import { CI } from "../theme";
import { getNotifications, lireNotification, lireToutNotif } from "../api";

const MENU = [
  { group: "Vue générale" },
  { id: "dashboard",      icon: LayoutDashboard, label: "Dashboard" },

  { group: "Analyse des avis" },
  { id: "manuelle",       icon: Search,          label: "Analyse manuelle" },
  { id: "lot",            icon: ListChecks,      label: "Analyse en lot" },
  { id: "csv",            icon: FileSpreadsheet, label: "Analyse CSV" },
  { id: "scraping",       icon: Globe,           label: "Scraping URL" },
  { id: "produit_region", icon: Package,         label: "Produit & Région" },

  { group: "Décision & Rapports" },
  { id: "recommandations", icon: Lightbulb,      label: "Recommandations IA" },
  { id: "analytics",       icon: BarChart3,      label: "Analytics avancées" },
  { id: "themes",          icon: Layers,         label: "Thèmes & Tendances" },
  { id: "evolution",       icon: TrendingUp,     label: "Évolution temporelle" },
  { id: "comparaison",     icon: Bot,            label: "Comparaison modèles" },
  { id: "rapport",         icon: FileText,       label: "Rapport stratégique" },

  { group: "Connecteurs" },
  { id: "integrations",   icon: Plug,            label: "Intégrations" },

  { group: "Paramètres" },
  { id: "api_keys",       icon: Key,             label: "Clés API" },
  { id: "parametres",     icon: Settings,        label: "Mon compte" },
];

function initialesNom(nom) {
  if (!nom) return "?";
  const parts = nom.trim().split(" ");
  return parts.length >= 2
    ? (parts[0][0] + parts[1][0]).toUpperCase()
    : parts[0].slice(0, 2).toUpperCase();
}

const NOTIF_CFG = {
  alerte:        { Icon: AlertOctagon, color: "#8B1A1A",  bg: "#FEF0F0" },
  avertissement: { Icon: AlertTriangle, color: "#92400E", bg: "#FFFBEB" },
  succes:        { Icon: CheckCircle2, color: "#1A6635",  bg: "#E8F8EF" },
  info:          { Icon: Info,          color: "#1A4A7A",  bg: "#EFF6FF" },
};

function NotifPanel({ onClose }) {
  const [notifs,   setNotifs]   = useState([]);
  const [nbNonLus, setNbNonLus] = useState(0);

  useEffect(() => {
    getNotifications()
      .then(r => { setNotifs(r.data.notifications || []); setNbNonLus(r.data.nb_non_lues || 0); })
      .catch(() => {});
  }, []);

  const lire = async (id) => {
    await lireNotification(id).catch(() => {});
    setNotifs(n => n.map(x => x.id === id ? { ...x, lu: true } : x));
    setNbNonLus(n => Math.max(0, n - 1));
  };

  const toutLire = async () => {
    await lireToutNotif().catch(() => {});
    setNotifs(n => n.map(x => ({ ...x, lu: true })));
    setNbNonLus(0);
  };

  return (
    <>
      <div onClick={onClose} style={{ position: "fixed", inset: 0, zIndex: 200 }} />
      <div className="notif-panel" style={{
        position: "fixed", top: 60, left: 250, width: 360, maxHeight: 480,
        background: "#fff", border: `1.5px solid ${CI.border}`, borderRadius: 16,
        boxShadow: "0 12px 48px rgba(0,0,0,.18)", zIndex: 201,
        display: "flex", flexDirection: "column", overflow: "hidden",
      }}>
        <div style={{ padding: "14px 16px", borderBottom: `1px solid ${CI.border}`, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <span style={{ fontWeight: 800, fontSize: 14, color: CI.text }}>Notifications</span>
          {nbNonLus > 0 && (
            <button onClick={toutLire} style={{ fontSize: 11, color: CI.orange, background: "none", border: "none", cursor: "pointer", fontWeight: 700 }}>
              Tout lire
            </button>
          )}
        </div>
        <div style={{ flex: 1, overflowY: "auto" }}>
          {notifs.length === 0 ? (
            <div style={{ padding: 24, textAlign: "center", color: CI.muted, fontSize: 13 }}>Aucune notification</div>
          ) : notifs.map(n => {
            const cfg = NOTIF_CFG[n.type] || NOTIF_CFG.info;
            return (
              <div key={n.id} onClick={() => !n.lu && lire(n.id)}
                style={{
                  padding: "12px 16px", borderBottom: `1px solid ${CI.border}`,
                  background: n.lu ? "transparent" : cfg.bg,
                  cursor: n.lu ? "default" : "pointer",
                  display: "flex", gap: 10, alignItems: "flex-start",
                }}>
                <cfg.Icon size={15} color={cfg.color} style={{ marginTop: 2, flexShrink: 0 }} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontWeight: n.lu ? 600 : 800, fontSize: 13, color: cfg.color, marginBottom: 2 }}>{n.titre}</div>
                  {n.message && <div style={{ fontSize: 11, color: CI.muted, lineHeight: 1.5 }}>{n.message}</div>}
                  <div style={{ fontSize: 10, color: CI.muted, marginTop: 4 }}>{n.created_at}</div>
                </div>
                {!n.lu && <div style={{ width: 8, height: 8, borderRadius: "50%", background: CI.orange, flexShrink: 0, marginTop: 4 }} />}
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
}

export default function Sidebar({ page, setPage, user, org, onLogout }) {
  const [notifOpen, setNotifOpen]   = useState(false);
  const [nbNonLus,  setNbNonLus]   = useState(0);
  const [menuOpen,  setMenuOpen]    = useState(false);  // mobile

  useEffect(() => {
    getNotifications()
      .then(r => setNbNonLus(r.data.nb_non_lues || 0))
      .catch(() => {});
    const interval = setInterval(() => {
      getNotifications()
        .then(r => setNbNonLus(r.data.nb_non_lues || 0))
        .catch(() => {});
    }, 60_000);
    return () => clearInterval(interval);
  }, []);

  const planCfg = {
    gratuit:    { label: "Gratuit",    color: CI.muted,   bg: "rgba(0,0,0,.06)"  },
    pro:        { label: "Pro",        color: "#7C3AED",  bg: "rgba(124,58,237,.1)" },
    entreprise: { label: "Entreprise", color: "#E8720A",  bg: "rgba(232,114,10,.1)" },
  };
  const plan = planCfg[org?.plan] || planCfg.gratuit;

  return (
    <>
      {/* Bouton hamburger mobile */}
      <button className="sidebar-toggle" onClick={() => setMenuOpen(o => !o)}>
        {menuOpen ? "✕" : "☰"}
      </button>

      <aside className={`sidebar${menuOpen ? " open" : ""}`}>
        {/* Bandeau drapeau CI */}
        <div style={{ height: 4, background: "linear-gradient(90deg,#E8720A 33%,#fff 33% 66%,#009A44 66%)" }} />

        {/* Logo */}
        <div style={{ padding: "18px 16px 10px", textAlign: "center" }}>
          <div style={{
            width: 50, height: 50, borderRadius: 14, margin: "0 auto 8px",
            background: "linear-gradient(135deg,#E8720A,#F89B30,#009A44)",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 26, boxShadow: "0 4px 16px rgba(232,114,10,.3)",
            transition: "transform .25s cubic-bezier(.34,1.56,.64,1)", cursor: "default",
          }}
            onMouseEnter={e => e.currentTarget.style.transform = "scale(1.12) rotate(-4deg)"}
            onMouseLeave={e => e.currentTarget.style.transform = "scale(1) rotate(0deg)"}
          >🇨🇮</div>
          <div style={{ color: CI.dark, fontWeight: 900, fontSize: 16, letterSpacing: "-.3px" }}>SentimentCI</div>

          {/* Statut organisation — toujours visible */}
          {org ? (
            <div style={{ marginTop: 6, display: "flex", flexDirection: "column", alignItems: "center", gap: 3 }}>
              <div style={{ fontSize: 10, fontWeight: 700, color: plan.color, background: plan.bg, borderRadius: 99, padding: "2px 10px", display: "inline-block" }}>
                {plan.label} · {org.nom?.slice(0, 18)}{(org.nom?.length || 0) > 18 ? "…" : ""}
              </div>
              <div style={{ fontSize: 9, fontWeight: 700, color: CI.green, display: "flex", alignItems: "center", gap: 3 }}>
                <span style={{ width: 6, height: 6, borderRadius: "50%", background: CI.green, display: "inline-block" }} />
                Organisation connectée
              </div>
            </div>
          ) : (
            <div style={{ marginTop: 6, display: "flex", flexDirection: "column", alignItems: "center", gap: 3 }}>
              <div style={{ fontSize: 10, fontWeight: 700, color: "#92400E", background: "#FEF3C7", borderRadius: 99, padding: "2px 10px", display: "inline-block" }}>
                Aucune organisation
              </div>
              <div style={{ fontSize: 9, fontWeight: 700, color: "#92400E", display: "flex", alignItems: "center", gap: 3 }}>
                <span style={{ width: 6, height: 6, borderRadius: "50%", background: "#F59E0B", display: "inline-block" }} />
                Non connecté à un espace
              </div>
            </div>
          )}
        </div>

        {/* Utilisateur + notifications */}
        {user && (
          <div style={{ margin: "0 10px 4px", background: "linear-gradient(135deg,rgba(0,154,68,.08),rgba(0,154,68,.04))", border: "1.5px solid rgba(0,154,68,.25)", borderRadius: 14, padding: "10px 12px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div style={{ width: 34, height: 34, borderRadius: 10, flexShrink: 0, background: "linear-gradient(135deg,#009A44,#00C057)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 12, fontWeight: 900, color: "#fff", boxShadow: "0 2px 8px rgba(0,154,68,.3)" }}>
                {initialesNom(user.nom)}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontSize: 12, fontWeight: 800, color: CI.dark, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{user.nom}</div>
                <div style={{ fontSize: 9, color: CI.muted, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{user.email}</div>
                {org ? (
                  <div style={{ fontSize: 9, fontWeight: 700, color: CI.green, marginTop: 2, display: "flex", alignItems: "center", gap: 3 }}>
                    <span style={{ width: 5, height: 5, borderRadius: "50%", background: CI.green, flexShrink: 0 }} />
                    {org.nom?.slice(0, 20)}{(org.nom?.length || 0) > 20 ? "…" : ""}
                  </div>
                ) : (
                  <div style={{ fontSize: 9, fontWeight: 700, color: "#F59E0B", marginTop: 2, display: "flex", alignItems: "center", gap: 3 }}>
                    <span style={{ width: 5, height: 5, borderRadius: "50%", background: "#F59E0B", flexShrink: 0 }} />
                    Sans organisation
                  </div>
                )}
              </div>
              {/* Cloche notifications */}
              <button onClick={() => setNotifOpen(o => !o)}
                style={{ position: "relative", background: "none", border: "none", cursor: "pointer", padding: 4 }}>
                <Bell size={16} color={nbNonLus > 0 ? CI.orange : CI.muted} />
                {nbNonLus > 0 && (
                  <span style={{
                    position: "absolute", top: -1, right: -1,
                    width: 15, height: 15, borderRadius: "50%",
                    background: CI.red, color: "#fff",
                    fontSize: 9, fontWeight: 900,
                    display: "flex", alignItems: "center", justifyContent: "center",
                  }}>{nbNonLus > 9 ? "9+" : nbNonLus}</span>
                )}
              </button>
            </div>
            <button onClick={onLogout} style={{ marginTop: 8, width: "100%", background: "rgba(139,26,26,.06)", border: "1px solid rgba(139,26,26,.15)", borderRadius: 8, padding: "5px 0", fontSize: 11, fontWeight: 700, color: "#8B1A1A", cursor: "pointer", transition: "background .2s", display: "flex", alignItems: "center", justifyContent: "center", gap: 6 }}
              onMouseEnter={e => e.currentTarget.style.background = "rgba(139,26,26,.12)"}
              onMouseLeave={e => e.currentTarget.style.background = "rgba(139,26,26,.06)"}>
              <LogOut size={12} /> Déconnexion
            </button>
          </div>
        )}

        <hr style={{ border: "none", height: 1, background: `linear-gradient(90deg,${CI.border},transparent)`, margin: "6px 14px" }} />

        {/* Navigation */}
        <nav style={{ flex: 1, padding: "0 8px", overflowY: "auto" }}>
          {MENU.map((item, i) =>
            item.group ? (
              <div key={i} style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.2px", textTransform: "uppercase", color: CI.muted, padding: "12px 4px 4px", display: "flex", alignItems: "center", gap: 6 }}>
                <div style={{ flex: 1, height: 1, background: `linear-gradient(90deg,${CI.border},transparent)` }} />
                <span>{item.group}</span>
                <div style={{ flex: 1, height: 1, background: `linear-gradient(270deg,${CI.border},transparent)` }} />
              </div>
            ) : (
              <button key={item.id} onClick={() => { setPage(item.id); setMenuOpen(false); }}
                className={`nav-item${page === item.id ? " active" : ""}`}>
                <item.icon size={15} strokeWidth={2} style={{ flexShrink: 0 }} />
                <span>{item.label}</span>
              </button>
            )
          )}
        </nav>

        {/* Footer */}
        <div style={{ padding: "10px 14px", borderTop: `1px solid ${CI.border}`, textAlign: "center" }}>
          <div style={{ fontSize: 9, color: CI.muted, lineHeight: 1.8 }}>
            SentimentCI · v3.0<br />
            {org?.invite_code && <span style={{ fontWeight: 700, color: CI.orange }}>Code : {org.invite_code}</span>}
          </div>
        </div>
      </aside>

      {notifOpen && <NotifPanel onClose={() => setNotifOpen(false)} />}
    </>
  );
}
