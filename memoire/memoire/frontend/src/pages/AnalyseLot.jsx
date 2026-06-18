import { useState, useRef, useEffect, useMemo } from "react";
import { analyserAvis } from "../api";

const LS_KEY = "sentimentci_historique_lot";
import SentimentBadge from "../components/SentimentBadge";
import KpiCard from "../components/KpiCard";
import SectionTitle from "../components/SectionTitle";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { CI } from "../theme";
import { ThumbsUp, ThumbsDown, Minus, BarChart3, Zap, ListChecks, Download, Trash2, Clock, GitMerge } from "lucide-react";

const EXEMPLES_RAPIDES = [
  "Super produit, livraison rapide !",
  "Service client catastrophique, aucune réponse.",
  "Qualité correcte pour le prix.",
  "Emballage abîmé à la réception, très déçu.",
  "Je recommande vivement cette boutique.",
  "Délai de livraison trop long.",
  "Produit conforme à la description.",
  "Remboursement refusé sans explication.",
];

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString("fr-FR", { day: "2-digit", month: "short" }) + " " +
    d.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
}

export default function AnalyseLot() {
  const [texte, setTexte]         = useState("");
  const [historique, setHistorique] = useState([]);
  const [loading, setLoading]     = useState(false);
  const [progression, setProgression] = useState({ actuel: 0, total: 0 });
  const [error, setError]         = useState(null);
  const [filtre, setFiltre]       = useState("Tous");
  const [focused, setFocused]     = useState(false);
  const taRef = useRef();

  // Restaure l'historique au montage
  useEffect(() => {
    try {
      const saved = localStorage.getItem(LS_KEY);
      if (saved) setHistorique(JSON.parse(saved));
    } catch {}
  }, []);

  // Persiste l'historique à chaque changement
  useEffect(() => {
    try { localStorage.setItem(LS_KEY, JSON.stringify(historique)); } catch {}
  }, [historique]);

  const lignes = texte.split("\n").map(l => l.trim()).filter(l => l.length > 3);

  const ajouterExemple = (ex) => {
    setTexte(t => {
      const base = t.trim();
      return base ? base + "\n" + ex : ex;
    });
    taRef.current?.focus();
  };

  const analyser = async () => {
    if (!lignes.length) return;
    setLoading(true); setError(null);
    setProgression({ actuel: 0, total: lignes.length });
    const now = new Date().toISOString();
    const nouveaux = [];
    try {
      for (let i = 0; i < lignes.length; i++) {
        const r = await analyserAvis(lignes[i]);
        nouveaux.push({
          id: `${Date.now()}-${i}`,
          texte: r.data.texte,
          sentiment: r.data.sentiment,
          confiance: r.data.confiance,
          date: now,
        });
        setProgression({ actuel: i + 1, total: lignes.length });
      }
      setHistorique(prev => [...nouveaux, ...prev]);
      setTexte("");
    } catch (e) {
      setError("Erreur API : " + (e.response?.data?.detail || e.message));
    } finally {
      setLoading(false);
      setProgression({ actuel: 0, total: 0 });
    }
  };

  const viderHistorique = () => {
    setHistorique([]);
    localStorage.removeItem(LS_KEY);
  };

  const exporterCsv = () => {
    if (!historique.length) return;
    const rows = ["Date,Avis,Sentiment,Confiance (%)"];
    historique.forEach(r => {
      const avis = `"${r.texte.replace(/"/g, '""')}"`;
      const conf = r.confiance != null ? r.confiance.toFixed(1) : "";
      rows.push(`${r.date},${avis},${r.sentiment},${conf}`);
    });
    const blob = new Blob(["﻿" + rows.join("\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `historique_lot_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // Stats calculées depuis l'historique complet
  const stats = useMemo(() => {
    const positifs = historique.filter(r => r.sentiment === "Positif").length;
    const negatifs = historique.filter(r => r.sentiment === "Négatif").length;
    const neutres  = historique.filter(r => r.sentiment === "Neutre").length;
    const total    = historique.length;
    const satisfaction = total > 0 ? (positifs / total * 100) : 0;
    return { positifs, negatifs, neutres, total, satisfaction };
  }, [historique]);

  const pieData = [
    { name: "Positifs", value: stats.positifs, color: CI.green },
    { name: "Négatifs", value: stats.negatifs, color: CI.red },
    { name: "Neutres",  value: stats.neutres,  color: CI.orange },
  ].filter(d => d.value > 0);

  const filtres = historique.filter(r => filtre === "Tous" || r.sentiment === filtre);

  return (
    <div className="page-content" translate="no">
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
          <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", letterSpacing: ".5px" }}>
            <ListChecks size={13} style={{ display: "inline", marginRight: 5 }} /> Analyse en lot
          </div>
          {lignes.length > 0 && (
            <div style={{ background: CI.bg, border: `1px solid ${CI.border}`, borderRadius: 99, padding: "4px 12px", fontSize: 11, fontWeight: 700, color: CI.orange }}>
              {lignes.length} avis détectés
            </div>
          )}
        </div>
        <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Analyse en Lot</h1>
        <p style={{ color: CI.muted, fontSize: 13 }}>Un avis par ligne · Les avis analysés rejoignent l'historique automatiquement</p>
      </div>

      {/* Badge cascade */}
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 20, padding: "10px 18px", background: "linear-gradient(135deg,#FFF3E0,#F3EEFF)", border: "1.5px solid #E8720A40", borderRadius: 14 }}>
        <GitMerge size={18} color={CI.orange} />
        <div>
          <div style={{ fontWeight: 800, fontSize: 13, color: CI.text }}>Cascade automatique activée</div>
          <div style={{ fontSize: 11, color: CI.muted }}>SVM + CamemBERT tournent ensemble · AfroXLMR pour le nouchi ivoirien</div>
        </div>
      </div>

      {/* Ajouts rapides */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 10 }}>
          Ajouts rapides — cliquez pour ajouter
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          {EXEMPLES_RAPIDES.map((ex, i) => (
            <button key={i} onClick={() => ajouterExemple(ex)}
              style={{
                background: "linear-gradient(135deg,#E8720A,#F89B30)",
                color: "#fff", border: "none", borderRadius: 99,
                padding: "7px 16px", fontSize: 12, fontWeight: 700,
                cursor: "pointer", transition: "transform .15s, box-shadow .15s",
                boxShadow: "0 3px 10px rgba(232,114,10,.3)",
              }}
              onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-2px)"; e.currentTarget.style.boxShadow = "0 6px 18px rgba(232,114,10,.45)"; }}
              onMouseLeave={e => { e.currentTarget.style.transform = ""; e.currentTarget.style.boxShadow = "0 3px 10px rgba(232,114,10,.3)"; }}>
              <span>+ {ex.length > 30 ? ex.slice(0, 28) + "…" : ex}</span>
            </button>
          ))}
        </div>
      </div>

      <div style={{ display: "flex", gap: 24, flexWrap: "wrap", alignItems: "flex-start" }}>
        {/* Zone de saisie */}
        <div style={{ flex: "1 1 420px" }}>
          <div style={{
            borderRadius: 18,
            border: `2px solid ${focused ? CI.orange : CI.border}`,
            background: CI.card,
            boxShadow: focused ? "0 0 0 4px rgba(232,114,10,.1), 0 8px 32px rgba(232,114,10,.08)" : "0 2px 12px rgba(0,0,0,.04)",
            transition: "border-color .2s, box-shadow .2s",
            overflow: "hidden",
          }}>
            <div style={{ padding: "12px 18px 0", background: focused ? "linear-gradient(90deg,rgba(232,114,10,.06),transparent)" : "transparent", transition: "background .3s" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", textTransform: "uppercase", color: focused ? CI.orange : CI.muted, transition: "color .2s" }}>
                  Avis clients — un par ligne
                </span>
                {lignes.length > 0 && (
                  <span style={{ fontSize: 11, fontWeight: 800, color: CI.orange, background: "rgba(232,114,10,.1)", padding: "3px 10px", borderRadius: 99 }}>
                    {lignes.length} avis
                  </span>
                )}
              </div>
            </div>

            <textarea ref={taRef}
              value={texte} onChange={e => setTexte(e.target.value)}
              onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
              onKeyDown={e => e.key === "Enter" && e.ctrlKey && analyser()}
              placeholder={"Collez vos avis ici, un par ligne :\n\nSuper produit, livraison rapide !\nService client catastrophique...\nQualité correcte pour le prix.\n…"}
              rows={11}
              data-gramm="false"
              data-gramm_editor="false"
              spellCheck={false}
              style={{
                width: "100%", border: "none", background: "transparent",
                resize: "vertical", padding: "10px 18px 14px",
                fontSize: 13.5, lineHeight: 1.8, outline: "none",
                fontFamily: "'Plus Jakarta Sans', sans-serif", color: CI.text,
              }} />

            <div style={{ padding: "10px 16px 14px", borderTop: `1px solid ${CI.border}`, display: "flex", alignItems: "center", justifyContent: "space-between", background: "rgba(255,255,255,.5)", flexWrap: "wrap", gap: 8 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                {[
                  { label: "lignes", val: texte.split("\n").filter(Boolean).length },
                  { label: "avis valides", val: lignes.length, accent: true },
                ].map(({ label, val, accent }) => (
                  <div key={label} style={{ textAlign: "center" }}>
                    <div style={{ fontSize: 16, fontWeight: 900, color: accent ? CI.orange : CI.muted }}>{val}</div>
                    <div style={{ fontSize: 9, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted }}>{label}</div>
                  </div>
                ))}
                <span style={{ fontSize: 10, color: CI.muted, borderLeft: `1px solid ${CI.border}`, paddingLeft: 12 }}>Ctrl+Entrée pour analyser</span>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                {texte.length > 0 && (
                  <button onClick={() => setTexte("")}
                    style={{ background: "transparent", border: `1px solid ${CI.border}`, borderRadius: 8, padding: "7px 14px", fontSize: 12, color: CI.muted, cursor: "pointer", fontWeight: 600 }}>
                    Effacer
                  </button>
                )}
                <button onClick={analyser} disabled={loading || lignes.length === 0} className="btn-primary" style={{ padding: "8px 22px" }}>
                  {loading ? (
                    <span style={{ display: "flex", alignItems: "center", gap: 7 }}>
                      <span style={{ width: 13, height: 13, border: "2px solid rgba(255,255,255,.4)", borderTopColor: "#fff", borderRadius: "50%", animation: "spin .7s linear infinite", display: "inline-block" }} />
                      <span>{progression.total > 0 ? `${progression.actuel}/${progression.total}` : "Analyse…"}</span>
                    </span>
                  ) : (
                    <span style={{ display: "flex", alignItems: "center", gap: 7 }}>
                      <Zap size={14} />
                      <span>{lignes.length > 0 ? `Analyser (${lignes.length})` : "Analyser"}</span>
                    </span>
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Barre de progression */}
          {loading && progression.total > 0 && (
            <div style={{ marginTop: 12, background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 12, padding: "12px 16px", animation: "fadeUp .2s ease" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <span style={{ fontSize: 12, fontWeight: 700, color: CI.text }}>Analyse en cascade…</span>
                <span style={{ fontSize: 12, fontWeight: 800, color: CI.orange }}>{progression.actuel} / {progression.total}</span>
              </div>
              <div style={{ width: "100%", height: 8, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                <div style={{
                  width: `${(progression.actuel / progression.total) * 100}%`,
                  height: "100%",
                  background: "linear-gradient(90deg,#E8720A,#7C3AED)",
                  borderRadius: 99,
                  transition: "width .4s cubic-bezier(.22,1,.36,1)",
                }} />
              </div>
              <div style={{ fontSize: 10, color: CI.muted, marginTop: 6 }}>SVM + CamemBERT · AfroXLMR si nouchi détecté</div>
            </div>
          )}

          {error && (
            <div style={{ marginTop: 12, color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", padding: 13, borderRadius: 12, fontSize: 13, animation: "fadeUp .2s ease" }}>
              {error}
            </div>
          )}
        </div>

        {/* Stats historique */}
        {historique.length > 0 && (
          <div style={{ flex: "0 0 260px", animation: "fadeUp .3s ease both" }}>
            <div style={{ background: CI.card, border: `2px solid ${CI.border}`, borderRadius: 20, padding: 20, marginBottom: 14 }}>
              <SectionTitle>Répartition globale</SectionTitle>
              <ResponsiveContainer width="100%" height={150}>
                <PieChart>
                  <Pie data={pieData} innerRadius={45} outerRadius={68} paddingAngle={3} dataKey="value">
                    {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
              <div style={{ textAlign: "center" }}>
                <div style={{ fontSize: 28, fontWeight: 900, color: CI.orange, lineHeight: 1 }}>
                  {stats.satisfaction.toFixed(1)}%
                </div>
                <div style={{ fontSize: 11, color: CI.muted, marginTop: 2 }}>Score de satisfaction</div>
                <div style={{ margin: "12px auto 0", width: "80%", height: 7, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                  <div style={{
                    width: `${stats.satisfaction}%`, height: "100%",
                    background: stats.satisfaction >= 70 ? `linear-gradient(90deg,${CI.orange},${CI.green})` : `linear-gradient(90deg,${CI.red},${CI.orange})`,
                    borderRadius: 99, transition: "width 1s cubic-bezier(.22,1,.36,1)",
                  }} />
                </div>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
              <KpiCard icon={ThumbsUp}   value={stats.positifs} label="Positifs" color={CI.green}  sublabel={`${stats.total > 0 ? (stats.positifs/stats.total*100).toFixed(0) : 0}%`} />
              <KpiCard icon={ThumbsDown} value={stats.negatifs} label="Négatifs" color={CI.red}    sublabel={`${stats.total > 0 ? (stats.negatifs/stats.total*100).toFixed(0) : 0}%`} />
              <KpiCard icon={Minus}      value={stats.neutres}  label="Neutres"  color={CI.orange} sublabel={`${stats.total > 0 ? (stats.neutres/stats.total*100).toFixed(0) : 0}%`} />
              <KpiCard icon={BarChart3}  value={stats.total}    label="Total"    color={CI.muted} />
            </div>
          </div>
        )}
      </div>

      {/* Historique */}
      {historique.length > 0 && (
        <div style={{ marginTop: 28, animation: "fadeUp .4s ease both" }}>
          {/* Barre titre + actions */}
          <div style={{ display: "flex", gap: 6, marginBottom: 14, alignItems: "center", flexWrap: "wrap", justifyContent: "space-between" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <Clock size={16} color={CI.orange} />
              <span style={{ fontWeight: 800, fontSize: 15, color: CI.text }}>Historique</span>
              <span style={{ background: CI.bg, border: `1px solid ${CI.border}`, borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 700, color: CI.muted }}>
                {historique.length} avis
              </span>
            </div>
            <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
              {/* Filtres */}
              <div style={{ display: "flex", gap: 6 }}>
                <span style={{ fontSize: 12, fontWeight: 700, color: CI.muted, alignSelf: "center" }}>Filtrer :</span>
                {["Tous", "Positif", "Négatif", "Neutre"].map(f => (
                  <button key={f} onClick={() => setFiltre(f)}
                    className={`btn-filter${filtre === f ? " active" : ""}`}
                    style={{
                      border: `1px solid ${filtre === f ? CI.orange : CI.border}`,
                      background: filtre === f ? CI.orange : CI.card,
                      color: filtre === f ? "#fff" : CI.text,
                    }}>
                    {f} {f !== "Tous" ? `(${historique.filter(r => r.sentiment === f).length})` : ""}
                  </button>
                ))}
              </div>
              <button onClick={exporterCsv} style={{
                display: "flex", alignItems: "center", gap: 6,
                padding: "7px 16px", borderRadius: 9, border: `1.5px solid ${CI.border}`,
                background: CI.card, color: CI.text, fontSize: 12, fontWeight: 700, cursor: "pointer",
              }}>
                <Download size={13} /> Exporter CSV
              </button>
              <button onClick={viderHistorique} style={{
                display: "flex", alignItems: "center", gap: 6,
                padding: "7px 16px", borderRadius: 9, border: "1.5px solid #F5AAAA",
                background: "#FEF0F0", color: "#8B1A1A", fontSize: 12, fontWeight: 700, cursor: "pointer",
              }}>
                <Trash2 size={13} /> Vider
              </button>
            </div>
          </div>

          <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, overflow: "hidden" }}>
            <div className="table-scroll">
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                <thead>
                  <tr style={{ background: CI.bg }}>
                    {["#", "Avis client", "Sentiment", "Confiance", "Date"].map(h => (
                      <th key={h} style={{ padding: "11px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {filtres.map((r, i) => (
                    <tr key={r.id} className="tr-hover" style={{ borderTop: `1px solid ${CI.border}` }}>
                      <td style={{ padding: "10px 16px", color: CI.muted, fontSize: 11, width: 36 }}>{i + 1}</td>
                      <td style={{ padding: "10px 16px", color: CI.text, maxWidth: 480 }}>{r.texte}</td>
                      <td style={{ padding: "10px 16px" }}><SentimentBadge sentiment={r.sentiment} /></td>
                      <td style={{ padding: "10px 16px" }}>
                        {r.confiance != null && (
                          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                            <div style={{ width: 50, height: 5, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                              <div style={{ width: `${Math.min(r.confiance, 100)}%`, height: "100%", background: "linear-gradient(90deg,#E8720A,#009A44)", borderRadius: 99 }} />
                            </div>
                            <span style={{ fontSize: 11, color: CI.muted, fontWeight: 600 }}>{r.confiance.toFixed(0)}%</span>
                          </div>
                        )}
                      </td>
                      <td style={{ padding: "10px 16px", color: CI.muted, fontSize: 11, whiteSpace: "nowrap" }}>
                        {formatDate(r.date)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
