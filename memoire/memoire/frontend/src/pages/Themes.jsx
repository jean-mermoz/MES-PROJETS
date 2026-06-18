import { useEffect, useState } from "react";
import { getThemesNegatifs } from "../api";
import SectionTitle from "../components/SectionTitle";
import KpiCard from "../components/KpiCard";
import { CI } from "../theme";
import {
  Truck, Tag, Package, Users, Monitor, HelpCircle,
  AlertTriangle, Loader2, RefreshCw, Inbox, Layers,
} from "lucide-react";

const CAT_CFG = {
  "Livraison":        { icon: Truck,       color: "#E8720A", bg: "rgba(232,114,10,.08)" },
  "Prix":             { icon: Tag,         color: "#7C3AED", bg: "rgba(124,58,237,.08)" },
  "Qualité produit":  { icon: Package,     color: "#1A6635", bg: "rgba(26,102,53,.08)"  },
  "Service client":   { icon: Users,       color: "#1A4A7A", bg: "rgba(26,74,122,.08)"  },
  "Application / UX": { icon: Monitor,     color: "#BE185D", bg: "rgba(190,24,93,.08)"  },
  "Autre":            { icon: HelpCircle,  color: CI.muted,  bg: "rgba(120,120,120,.06)"},
};

function ThemeCard({ theme, rang }) {
  const cfg  = CAT_CFG[theme.categorie] || CAT_CFG["Autre"];
  const Icon = cfg.icon;
  const maxPoids = theme.mots_cles.length > 0 ? 1 : 1;
  const pctCorpus = (theme.poids * 100).toFixed(1);

  return (
    <div className="card" style={{ borderLeft: `4px solid ${cfg.color}`, transition: "box-shadow .2s" }}>
      {/* En-tête thème */}
      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
        <div style={{ width: 40, height: 40, borderRadius: 10, background: cfg.bg, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
          <Icon size={20} color={cfg.color} />
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1px", textTransform: "uppercase", color: cfg.color }}>
              Thème {rang}
            </span>
            <span style={{ fontSize: 10, fontWeight: 700, color: cfg.color, background: cfg.bg, borderRadius: 99, padding: "2px 8px" }}>
              {pctCorpus}% du corpus
            </span>
          </div>
          <div style={{ fontWeight: 900, fontSize: 15, color: CI.text, marginTop: 2 }}>{theme.categorie}</div>
        </div>
        {/* Barre de poids */}
        <div style={{ textAlign: "right" }}>
          <div style={{ width: 60, height: 6, background: CI.border, borderRadius: 99, overflow: "hidden" }}>
            <div style={{ width: `${Math.min(parseFloat(pctCorpus) * 5, 100)}%`, height: "100%", background: cfg.color, borderRadius: 99 }} />
          </div>
        </div>
      </div>

      {/* Mots-clés */}
      <div>
        <div style={{ fontSize: 10, fontWeight: 700, color: CI.muted, textTransform: "uppercase", letterSpacing: ".8px", marginBottom: 10 }}>
          Mots-clés représentatifs
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
          {theme.mots_cles.slice(0, 8).map((mot, i) => {
            const largeur = Math.round(100 - i * 10);
            return (
              <div key={mot} style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ width: 80, fontSize: 12, fontWeight: 600, color: CI.text, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                  {mot}
                </div>
                <div style={{ flex: 1, height: 8, background: CI.border, borderRadius: 99, overflow: "hidden" }}>
                  <div style={{
                    width: `${largeur}%`, height: "100%",
                    background: `linear-gradient(90deg,${cfg.color},${cfg.color}88)`,
                    borderRadius: 99,
                    transition: "width .5s ease",
                  }} />
                </div>
                <div style={{ fontSize: 10, color: CI.muted, minWidth: 30, textAlign: "right" }}>{largeur}%</div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Badges mots restants */}
      {theme.mots_cles.length > 8 && (
        <div style={{ marginTop: 10, display: "flex", flexWrap: "wrap", gap: 4 }}>
          {theme.mots_cles.slice(8).map(m => (
            <span key={m} style={{ fontSize: 11, color: cfg.color, background: cfg.bg, borderRadius: 99, padding: "2px 8px", fontWeight: 600 }}>
              {m}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

export default function Themes() {
  const [data,    setData]    = useState(null);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState(null);

  const charger = () => {
    setLoading(true);
    setError(null);
    getThemesNegatifs()
      .then(r => setData(r.data))
      .catch(() => setError("Impossible de charger les thèmes."))
      .finally(() => setLoading(false));
  };

  useEffect(() => { charger(); }, []);

  const themes   = data?.themes || [];
  const nbAvis   = data?.nb_avis || 0;
  const message  = data?.message;

  return (
    <div className="page-content">
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
          <div style={{ background: "linear-gradient(135deg,#7C3AED,#A855F7)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
            <Layers size={13} /> Extraction LDA
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
          <div>
            <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Thèmes & Tendances</h1>
            <p style={{ color: CI.muted, fontSize: 13 }}>Identification automatique des thèmes récurrents dans les avis négatifs (LDA)</p>
          </div>
          <button onClick={charger} disabled={loading} style={{
            display: "inline-flex", alignItems: "center", gap: 7,
            padding: "9px 18px", borderRadius: 10, fontWeight: 700, fontSize: 13,
            background: loading ? CI.border : "linear-gradient(135deg,#7C3AED,#A855F7)",
            color: loading ? CI.muted : "#fff", border: "none", cursor: loading ? "not-allowed" : "pointer",
            boxShadow: loading ? "none" : "0 4px 14px rgba(124,58,237,.3)", transition: "all .2s",
          }}>
            <RefreshCw size={14} style={{ animation: loading ? "spin .7s linear infinite" : "none" }} />
            Actualiser
          </button>
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div style={{ textAlign: "center", padding: 60, color: CI.muted }}>
          <Loader2 size={40} color="#7C3AED" style={{ margin: "0 auto 14px", display: "block", animation: "spin .7s linear infinite" }} />
          <div style={{ fontWeight: 700, fontSize: 14 }}>Analyse LDA en cours…</div>
          <div style={{ fontSize: 12, marginTop: 6 }}>Extraction des thèmes depuis les avis négatifs</div>
        </div>
      )}

      {/* Erreur */}
      {error && !loading && (
        <div style={{ color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20, fontSize: 13, display: "flex", alignItems: "center", gap: 8 }}>
          <AlertTriangle size={16} /> {error}
        </div>
      )}

      {/* Message (pas assez d'avis) */}
      {!loading && !error && message && themes.length === 0 && (
        <div style={{ padding: 40, textAlign: "center", color: CI.muted }}>
          <Inbox size={48} color={CI.muted} style={{ margin: "0 auto 14px", display: "block", opacity: .4 }} />
          <div style={{ fontWeight: 800, fontSize: 16, marginBottom: 8 }}>Données insuffisantes</div>
          <div style={{ fontSize: 13, maxWidth: 420, margin: "0 auto", lineHeight: 1.7 }}>{message}</div>
          <div style={{ marginTop: 16, padding: "12px 20px", background: `rgba(124,58,237,.06)`, border: `1px solid rgba(124,58,237,.2)`, borderRadius: 12, fontSize: 13, color: CI.text, display: "inline-block" }}>
            💡 Importez des avis via <strong>Analyse CSV</strong> ou <strong>Analyse en lot</strong> pour alimenter cette vue.
          </div>
        </div>
      )}

      {/* KPIs */}
      {!loading && !error && themes.length > 0 && (
        <>
          <div className="kpi-row" style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 28 }}>
            <KpiCard icon={Layers}   value={nbAvis}         label="Avis négatifs analysés" color="#7C3AED" />
            <KpiCard icon={HelpCircle} value={themes.length} label="Thèmes identifiés"       color={CI.orange} />
            <KpiCard
              icon={CAT_CFG[themes[0]?.categorie]?.icon || HelpCircle}
              value={themes[0]?.categorie || "—"}
              label="Thème dominant"
              color={CAT_CFG[themes[0]?.categorie]?.color || CI.muted}
            />
          </div>

          {/* Grille thèmes */}
          <SectionTitle>Thèmes extraits par LDA</SectionTitle>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(340px,1fr))", gap: 16, marginTop: 14 }}>
            {themes.map((t, i) => (
              <ThemeCard key={t.id} theme={t} rang={i + 1} />
            ))}
          </div>

          {/* Légende catégories */}
          <div className="card" style={{ marginTop: 20 }}>
            <SectionTitle>Catégories métier</SectionTitle>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 12 }}>
              {Object.entries(CAT_CFG).filter(([k]) => k !== "Autre").map(([nom, cfg]) => {
                const Icon = cfg.icon;
                return (
                  <div key={nom} style={{ display: "flex", alignItems: "center", gap: 6, padding: "6px 14px", background: cfg.bg, borderRadius: 99, border: `1px solid ${cfg.color}30` }}>
                    <Icon size={13} color={cfg.color} />
                    <span style={{ fontSize: 12, fontWeight: 700, color: cfg.color }}>{nom}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
