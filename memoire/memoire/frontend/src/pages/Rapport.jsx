import { useEffect, useState } from "react";
import { getStatistiques, downloadPdf } from "../api";
import KpiCard from "../components/KpiCard";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import { CI } from "../theme";
import { FileText, ThumbsUp, ThumbsDown, Minus, TrendingUp, Shield, AlertTriangle, Briefcase, DollarSign, FileDown, Loader2, Trophy, AlertOctagon } from "lucide-react";

export default function Rapport() {
  const [stats, setStats]         = useState(null);
  const [statsError, setStatsError] = useState(false);
  const [nb, setNb]               = useState(1000);
  const [panier, setPanier]       = useState(25000);
  const [freq, setFreq]           = useState(4);
  const [pdfLoading, setPdfLoading] = useState(false);

  useEffect(() => {
    getStatistiques()
      .then(r => setStats(r.data))
      .catch(() => setStatsError(true));
  }, []);

  const telechargerPdf = async () => {
    setPdfLoading(true);
    try {
      const r = await downloadPdf();
      const url = URL.createObjectURL(new Blob([r.data], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url; a.download = `rapport_sentimentci_${new Date().toISOString().slice(0,10)}.pdf`; a.click();
      URL.revokeObjectURL(url);
    } catch { alert("Erreur génération PDF. Vérifiez que l'API tourne sur :8004"); }
    finally { setPdfLoading(false); }
  };

  if (statsError) return (
    <div className="page-content">
      <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20, color: "#8B1A1A" }}>
        <div style={{ fontWeight: 800, marginBottom: 8, display: "flex", alignItems: "center", gap: 8 }}>
          <AlertTriangle size={18} /> Impossible de charger les statistiques
        </div>
        <div style={{ fontSize: 13 }}>Vérifiez que l'API tourne sur localhost:8004 puis actualisez la page.</div>
      </div>
    </div>
  );
  if (!stats) return <p style={{ padding: 32, color: CI.muted }}>Chargement…</p>;

  const sat    = stats.satisfaction;
  const total  = stats.total || 1;
  const satColor = sat >= 70 ? CI.green : sat >= 50 ? CI.orange : CI.red;
  const nps      = Math.round(stats.positifs / total * 100 - stats.negatifs / total * 100);
  const retention = Math.min(+(sat * 0.95).toFixed(1), 99);
  const risque    = Math.round(nb * stats.negatifs / total);
  const ca        = nb * panier * freq;
  const caRisque  = risque * panier * freq;
  const clv       = Math.min(Math.round(panier * freq / Math.max(1 - retention / 100, 0.01)), panier * freq * 10);
  const gain      = sat < 85 ? Math.round(ca * (85 - sat) / 100 * 0.6) : 0;
  const npsColor  = nps >= 30 ? CI.green : nps >= 0 ? CI.orange : CI.red;

  const recos = sat < 50
    ? ["Identifier et traiter les causes profondes des avis négatifs.", "Mettre en place un dispositif de gestion des réclamations.", "Déclencher un audit qualité complet.", "Contacter directement les clients insatisfaits."]
    : sat <= 70
    ? ["Analyser en détail les avis négatifs et neutres.", "Mettre en place un suivi mensuel de la satisfaction.", "Former les équipes sur les points de friction identifiés.", "Tester des actions correctives ciblées."]
    : ["Maintenir les standards de qualité actuels.", "Partager les résultats avec toutes les équipes.", "Analyser les avis négatifs restants pour progresser.", "Viser 85%+ de satisfaction d'ici 6 mois."];

  const inputStyle = { padding: "9px 12px", border: `1.5px solid ${CI.border}`, borderRadius: 11, fontSize: 13, width: "100%", background: CI.card };

  return (
    <div className="page-content">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 14, marginBottom: 24 }}>
        <div style={{ flex: 1 }}>
          <PageHeader badge="◉ Rapport stratégique" title="Rapport Stratégique" subtitle="Indicateurs décisionnels et recommandations pour la direction commerciale" />
        </div>
        <button onClick={telechargerPdf} disabled={pdfLoading} style={{
          background: pdfLoading ? "#D0B898" : "linear-gradient(135deg, #009A44, #00C958)",
          color: "#fff", border: "none", borderRadius: 12,
          padding: "12px 24px", fontWeight: 700, fontSize: 13,
          cursor: pdfLoading ? "not-allowed" : "pointer",
          boxShadow: "0 3px 12px rgba(0,154,68,.28)",
          display: "flex", alignItems: "center", gap: 8, flexShrink: 0,
        }}>
          {pdfLoading
            ? <span style={{ display: "flex", alignItems: "center", gap: 8 }}><Loader2 size={15} style={{ animation: "spin .7s linear infinite" }} /> Génération…</span>
            : <span style={{ display: "flex", alignItems: "center", gap: 8 }}><FileDown size={15} /> Télécharger PDF</span>
          }
        </button>
      </div>

      {/* Score + KPIs */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 24 }}>
        <div style={{ background: CI.card, border: `2px solid ${satColor}40`, borderRadius: 18, padding: 28, textAlign: "center", flex: "0 0 200px" }}>
          <div style={{ fontSize: 9, fontWeight: 800, color: CI.muted, textTransform: "uppercase", letterSpacing: "1.2px", marginBottom: 8 }}>Score Satisfaction</div>
          <div style={{ fontSize: 52, fontWeight: 900, color: satColor, lineHeight: 1 }}>{sat.toFixed(1)}<span style={{ fontSize: 22 }}>%</span></div>
          <div style={{ marginTop: 12, height: 8, background: "#EDE0C8", borderRadius: 99 }}>
            <div style={{ width: `${sat}%`, height: "100%", borderRadius: 99, background: "linear-gradient(90deg,#E8720A,#009A44)" }} />
          </div>
          <div style={{ marginTop: 10, fontWeight: 800, color: satColor, fontSize: 14 }}>
            <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 6 }}>
              {sat >= 70 ? <><Trophy size={16} /> Excellente</> : sat >= 50 ? <><TrendingUp size={16} /> Correcte</> : <><AlertOctagon size={16} /> Critique</>}
            </span>
          </div>
        </div>
        <div style={{ flex: 1, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, alignContent: "start" }}>
          <KpiCard icon={FileText}   value={stats.total.toLocaleString()}    label="Total analysés"  color={CI.orange} />
          <KpiCard icon={ThumbsUp}   value={stats.positifs.toLocaleString()} label="Positifs" sublabel={`${(stats.positifs/total*100).toFixed(1)}%`} color={CI.green} />
          <KpiCard icon={ThumbsDown} value={stats.negatifs.toLocaleString()} label="Négatifs" sublabel={`${(stats.negatifs/total*100).toFixed(1)}%`} color={CI.red} />
          <KpiCard icon={Minus}      value={stats.neutres.toLocaleString()}  label="Neutres"  sublabel={`${(stats.neutres/total*100).toFixed(1)}%`}  color={CI.orange2} />
        </div>
      </div>

      {/* Impact commercial */}
      <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 18, padding: 24, marginBottom: 20 }}>
        <SectionTitle>Impact Commercial Estimé 💰</SectionTitle>
        <div style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 18 }}>
          {[
            { label: "Clients actifs", val: nb, set: setNb, step: 100 },
            { label: "Panier moyen (FCFA)", val: panier, set: setPanier, step: 1000 },
            { label: "Fréquence achat/an", val: freq, set: setFreq, step: 1 },
          ].map(({ label, val, set, step }) => (
            <div key={label} style={{ flex: "1 1 160px" }}>
              <label style={{ fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, display: "block", marginBottom: 5 }}>{label}</label>
              <input type="number" value={val} min={1} step={step} onChange={e => set(+e.target.value || 1)} style={inputStyle} />
            </div>
          ))}
        </div>
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          <KpiCard icon={TrendingUp}     value={nps >= 0 ? `+${nps}` : `${nps}`} label="NPS Estimé" sublabel={nps>=50?"Excellent":nps>=30?"Bon":nps>=0?"Passable":"Critique"} color={npsColor} />
          <KpiCard icon={Shield}         value={`${retention}%`}                  label="Taux rétention" sublabel="Clients fidèles"                       color={retention>=70?CI.green:CI.orange} />
          <KpiCard icon={AlertTriangle}  value={risque.toLocaleString()}           label="Clients à risque" sublabel={`${caRisque.toLocaleString()} FCFA en jeu`} color={CI.red} />
          <KpiCard icon={Briefcase}      value={clv.toLocaleString()}              label="CLV (FCFA)" sublabel="Valeur vie client"                         color="#7C3AED" />
          {gain > 0 && <KpiCard icon={DollarSign} value={`+${gain.toLocaleString()}`} label="Gain si sat. → 85%" sublabel="FCFA estimés"              color={CI.green} />}
        </div>
      </div>

      {/* Recommandations */}
      <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 18, padding: 24 }}>
        <SectionTitle>Recommandations Stratégiques 🎯</SectionTitle>
        {recos.map((r, i) => {
          const priority = i === 0 ? { bg: "#FEF0F0", border: "#F5AAAA", bar: CI.red, textColor: "#8B1A1A", label: "CRITIQUE" }
                         : i === 1 ? { bg: "#FEF5E0", border: "#F0C060", bar: CI.orange, textColor: "#7A4800", label: "IMPORTANT" }
                         : { bg: "#E8F8EF", border: "#7DD4A6", bar: CI.green, textColor: "#1A6635", label: "MODÉRÉ" };
          return (
            <div key={i} style={{
              background: priority.bg, border: `1.5px solid ${priority.border}`,
              borderRadius: 14, padding: "14px 16px", marginBottom: 10,
              position: "relative", overflow: "hidden",
            }}>
              <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 4, background: priority.bar, borderRadius: "4px 0 0 4px" }} />
              <div style={{ paddingLeft: 12 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
                  <span style={{
                    background: priority.bg, color: priority.textColor,
                    border: `1px solid ${priority.border}`, padding: "2px 9px",
                    borderRadius: 99, fontSize: 9, fontWeight: 800,
                  }}>{priority.label}</span>
                  <span style={{ fontWeight: 800, fontSize: 12, color: priority.textColor }}>Recommandation {i + 1}</span>
                </div>
                <p style={{ fontSize: 13, color: priority.textColor, lineHeight: 1.7, margin: 0 }}>{r}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
