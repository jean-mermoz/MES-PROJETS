import { useEffect, useState } from "react";
import { getComparaison } from "../api";
import KpiCard from "../components/KpiCard";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, RadarChart, Radar, PolarGrid, PolarAngleAxis, Legend } from "recharts";
import { CI } from "../theme";
import { Trophy, Target, AlertCircle, Zap, BarChart3, Network, Table2, TrendingUp } from "lucide-react";

export default function ComparaisonModeles() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [onglet, setOnglet]   = useState("f1");

  useEffect(() => {
    getComparaison().then(r => setData(r.data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <p style={{ padding: 32, color: CI.muted }}>Chargement…</p>;
  if (!data)   return <p style={{ padding: 32, color: CI.red }}>Erreur chargement données.</p>;

  const { modeles, cv_scores, meilleur } = data;
  const best   = modeles.find(m => m.nom === meilleur) || modeles[0];
  const COLORS  = [CI.orange, CI.green, "#7C3AED", CI.red, CI.orange2, CI.green2];

  const radarData = ["accuracy","precision","recall","f1_score"].map(key => ({
    metric: key === "f1_score" ? "F1" : key.charAt(0).toUpperCase() + key.slice(1),
    ...Object.fromEntries(modeles.filter(m => m.duree_sec != null).map(m => [m.nom, m[key]])),
  }));

  const ONGLETS = [
    ["f1",    BarChart3,  "F1-Score"],
    ["radar", Network,   "Radar"],
    ["table", Table2,    "Tableau"],
    ["cv",    TrendingUp,"Validation croisée"],
  ];

  return (
    <div className="page-content">
      <PageHeader badge="◈ Évaluation comparative" title="Comparaison des Modèles" subtitle="Résultats réels d'entraînement — Accuracy, F1, Recall, Precision" />

      <div style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 28 }}>
        <KpiCard icon={Trophy}       value={`${best?.f1_score?.toFixed(1)}%`}  label="Meilleur F1 macro"    sublabel={best?.nom}  color={CI.orange} />
        <KpiCard icon={Target}       value={`${best?.accuracy?.toFixed(1)}%`}  label="Meilleure Accuracy"   sublabel={best?.nom}  color={CI.green} />
        <KpiCard icon={AlertCircle}  value={best?.f1_negatif ? `${best.f1_negatif.toFixed(1)}%` : "—"} label="F1 Classe Négative" sublabel={best?.nom} color={CI.red} />
        <KpiCard icon={Zap}          value={modeles.length} label="Modèles testés" sublabel="Classiques + BERT" color="#7C3AED" />
      </div>

      {/* Onglets */}
      <div style={{ display: "flex", gap: 4, marginBottom: 20, borderBottom: `1.5px solid ${CI.border}` }}>
        {ONGLETS.map(([id, Icon, lbl]) => (
          <button key={id} onClick={() => setOnglet(id)} style={{
            padding: "9px 18px", border: "none", fontSize: 12, fontWeight: 600, cursor: "pointer",
            background: "transparent",
            color: onglet === id ? CI.orange : CI.muted,
            borderBottom: onglet === id ? `3px solid ${CI.orange}` : "3px solid transparent",
            borderRadius: "8px 8px 0 0",
            display: "inline-flex", alignItems: "center", gap: 6,
          }}>
            <Icon size={14} /> {lbl}
          </button>
        ))}
      </div>

      {onglet === "f1" && (
        <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: 24 }}>
          <SectionTitle>F1-Score par modèle</SectionTitle>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={modeles.map(m => ({ ...m, name: m.nom }))}>
              <XAxis dataKey="name" tick={{ fontSize: 11, fill: CI.muted }} />
              <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: CI.muted }} unit="%" />
              <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} formatter={v => [`${v}%`]} />
              <Bar dataKey="f1_score" name="F1-Score" radius={[8,8,0,0]}>
                {modeles.map((m, i) => <Cell key={i} fill={m.nom === meilleur ? CI.orange : `${CI.orange}40`} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {onglet === "radar" && (
        <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: 24 }}>
          <SectionTitle>Vue radar — comparaison multi-métriques</SectionTitle>
          <ResponsiveContainer width="100%" height={340}>
            <RadarChart data={radarData}>
              <PolarGrid stroke={CI.border} />
              <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12, fill: CI.text }} />
              {modeles.filter(m => m.duree_sec != null).map((m, i) => (
                <Radar key={m.nom} name={m.nom} dataKey={m.nom} stroke={COLORS[i]} fill={COLORS[i]} fillOpacity={0.1} />
              ))}
              <Legend />
              <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      )}

      {onglet === "table" && (
        <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, overflow: "hidden" }}>
          <div className="table-scroll">
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ background: CI.bg }}>
                  {["Modèle","Accuracy","Precision","Recall","F1 Macro","F1 Négatif ⚠️","Temps/avis"].map(h => (
                    <th key={h} style={{ padding: "12px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {modeles.map((m, i) => (
                  <tr key={i} style={{ borderTop: `1px solid ${CI.border}`, background: m.nom === meilleur ? `${CI.orange}08` : "transparent" }}>
                    <td style={{ padding: "12px 16px", fontWeight: m.nom === meilleur ? 800 : 500, color: CI.text }}>
                      {m.nom === meilleur ? <><Trophy size={13} color={CI.orange} style={{ marginRight: 4, verticalAlign: "middle" }} /></> : ""}{m.nom}
                    </td>
                    <td style={{ padding: "12px 16px", color: CI.text }}>{m.accuracy?.toFixed(1)}%</td>
                    <td style={{ padding: "12px 16px", color: CI.text }}>{m.precision?.toFixed(1)}%</td>
                    <td style={{ padding: "12px 16px", color: CI.text }}>{m.recall?.toFixed(1)}%</td>
                    <td style={{ padding: "12px 16px", fontWeight: 700, color: CI.orange }}>{m.f1_score?.toFixed(1)}%</td>
                    <td style={{ padding: "12px 16px", fontWeight: 700, color: CI.red }}>{m.f1_negatif ? `${m.f1_negatif.toFixed(1)}%` : "—"}</td>
                    <td style={{ padding: "12px 16px", color: CI.muted }}>{m.duree_sec ? `${m.duree_sec.toFixed(2)}s` : "N/A"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Note BERT */}
      {modeles.some(m => m.nom?.toLowerCase().includes("bert") || m.nom?.toLowerCase().includes("camem")) && (
        <div style={{ background: "#FFFBEB", border: "1.5px solid #FDE68A", borderRadius: 14, padding: "14px 18px", marginBottom: 20, display: "flex", gap: 12, alignItems: "flex-start" }}>
          <AlertCircle size={20} color="#D97706" style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <div style={{ fontWeight: 800, fontSize: 14, color: "#92400E", marginBottom: 4 }}>Pourquoi BERT affiche F1=38.5% — inférieur au SVM ?</div>
            <div style={{ fontSize: 12, color: "#78350F", lineHeight: 1.7 }}>
              Le fine-tuning DistilCamemBERT a été effectué sur <strong>300 exemples seulement</strong> (contrainte mémoire GPU), contre plusieurs milliers pour les modèles classiques.
              Un transformer nécessite généralement ≥1 000 exemples par classe pour converger. Avec 300 exemples répartis sur 3 classes (~100/classe),
              le modèle n'a pas assez de signal pour apprendre des représentations stables — d'où des performances proches du hasard (baselin aléatoire = 33%).
              <br /><strong>Conclusion mémoire :</strong> Sur un corpus réduit comme celui-ci, le SVM TF-IDF surpasse BERT. BERT deviendrait compétitif à partir de ~3 000 avis annotés.
            </div>
          </div>
        </div>
      )}

      {onglet === "cv" && cv_scores?.length > 0 && (
        <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: 24 }}>
          <SectionTitle>F1-Score — Validation croisée 5 plis (Stratified K-Fold)</SectionTitle>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={cv_scores.map(d => ({ nom: d.nom, f1: +(d.cv_f1_mean * 100).toFixed(2) }))}>
              <XAxis dataKey="nom" tick={{ fontSize: 11, fill: CI.muted }} />
              <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11, fill: CI.muted }} />
              <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} formatter={v => [`${v}%`, "F1 moyen"]} />
              <Bar dataKey="f1" name="F1 moyen" radius={[8,8,0,0]}>
                {cv_scores.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <div className="table-scroll">
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13, marginTop: 16 }}>
              <thead>
                <tr style={{ background: CI.bg }}>
                  {["Modèle","F1 moyen (CV)","Écart-type"].map(h => (
                    <th key={h} style={{ padding: "10px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {cv_scores.map((d, i) => (
                  <tr key={i} style={{ borderTop: `1px solid ${CI.border}` }}>
                    <td style={{ padding: "10px 16px", color: CI.text }}>{d.nom}</td>
                    <td style={{ padding: "10px 16px", fontWeight: 700, color: CI.orange }}>{(d.cv_f1_mean * 100).toFixed(2)}%</td>
                    <td style={{ padding: "10px 16px", color: CI.muted }}>±{(d.cv_f1_std * 100).toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
