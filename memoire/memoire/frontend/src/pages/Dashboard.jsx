import { useEffect, useState, useCallback } from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { getStatistiques, getAvis, getAlertes, getStatParProduit, downloadPdf, getAvisUrgents, getThemesNegatifs, exporterExcel, getAnalyticsAvancees, supprimerTousAvis } from "../api";
import KpiCard from "../components/KpiCard";
import SectionTitle from "../components/SectionTitle";
import SentimentBadge from "../components/SentimentBadge";
import { CI, sentimentCfg } from "../theme";
import {
  FileText, ThumbsUp, ThumbsDown, Minus, Database,
  Loader2, X, Inbox, Calendar, Link2, Package, MapPin,
  Trophy, TrendingUp, AlertOctagon, Bell, BellRing,
  CheckCircle2, AlertTriangle, Download, Flame,
  TrendingDown, ChevronDown, ChevronUp, ChevronLeft, ChevronRight, Hash,
  Activity, Star, Lightbulb, Trash2,
} from "lucide-react";

const SENTIMENTS = [
  { key: "tous",    label: "Tous",     icon: FileText,    color: CI.orange },
  { key: "Positif", label: "Positifs", icon: ThumbsUp,    color: CI.green },
  { key: "Négatif", label: "Négatifs", icon: ThumbsDown,  color: CI.red },
  { key: "Neutre",  label: "Neutres",  icon: Minus,       color: CI.orange2 },
];

const PRIORITE_CFG = {
  haute:   { bg: "#FEF0F0", border: "#F5AAAA", color: "#8B1A1A", label: "Urgente" },
  moyenne: { bg: "#FFF7ED", border: "#FDB976", color: "#92400E", label: "Modérée" },
  normale: { bg: "#F9FAFB", border: CI.border,  color: CI.muted,  label: "Normale" },
};

function exporterCsv(avis, nom = "avis") {
  const ORDRE = { "Positif": 0, "Neutre": 1, "Négatif": 2 };
  const tries = [...avis].sort((a, b) => (ORDRE[a.sentiment] ?? 3) - (ORDRE[b.sentiment] ?? 3));
  const lignes = [
    ["id","texte","sentiment","confiance","source","date","produit","region"].join(";"),
    ...tries.map(a => [
      a.id, `"${(a.texte||"").replace(/"/g,'""')}"`,
      a.sentiment, a.confiance ?? "", a.source ?? "", a.date ?? "",
      a.produit ?? "", a.region ?? "",
    ].join(";")),
  ];
  const blob = new Blob(["﻿" + lignes.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url  = URL.createObjectURL(blob);
  const el   = document.createElement("a");
  el.href = url; el.download = `${nom}_${new Date().toISOString().slice(0,10)}.csv`;
  el.click(); URL.revokeObjectURL(url);
}

// ── Panneau latéral détail avis ────────────────────────────────────────────────
function PanneauDetail({ filtre, onClose }) {
  const [avis, setAvis]             = useState([]);
  const [loading, setLoading]       = useState(true);
  const [search, setSearch]         = useState("");
  const [modeUrgence, setModeUrgence] = useState(false);
  const [page, setPage]             = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [xlsxLoading, setXlsxLoading] = useState(false);
  const [csvLoading,  setCsvLoading]  = useState(false);
  const LIMIT = 50;

  useEffect(() => {
    setLoading(true); setModeUrgence(false); setPage(1);
    if (filtre === "Négatif") {
      Promise.all([getAvisUrgents(30), getAvis("Négatif", 1, LIMIT)])
        .then(([urgRes, allRes]) => {
          const urgents = urgRes.data.urgents || [];
          const tous    = allRes.data.avis    || [];
          const idsUrgents = new Set(urgents.map(u => u.id));
          const extra = tous.filter(a => !idsUrgents.has(a.id));
          setAvis([...urgents, ...extra]);
          setTotalCount(allRes.data.total || 0);
          setTotalPages(allRes.data.pages || 1);
          if (urgents.some(u => u.score_urgence > 0)) setModeUrgence(true);
        }).catch(() => setAvis([])).finally(() => setLoading(false));
    } else {
      getAvis(filtre === "tous" ? null : filtre, 1, LIMIT)
        .then(r => {
          setAvis(r.data.avis || []);
          setTotalCount(r.data.total || 0);
          setTotalPages(r.data.pages || 1);
        })
        .catch(() => setAvis([]))
        .finally(() => setLoading(false));
    }
  }, [filtre]);

  const changerPage = async (nouvPage) => {
    if (nouvPage < 1 || nouvPage > totalPages) return;
    setLoading(true);
    try {
      const r = await getAvis(filtre === "tous" ? null : filtre, nouvPage, LIMIT);
      setAvis(r.data.avis || []);
      setPage(nouvPage);
    } catch {} finally { setLoading(false); }
  };

  const cfg   = filtre !== "tous" ? sentimentCfg(filtre) : null;
  const label = SENTIMENTS.find(s => s.key === filtre)?.label || "Tous";
  const SIcon = SENTIMENTS.find(s => s.key === filtre)?.icon || FileText;

  const filtered = avis.filter(a =>
    !search || (a.texte || "").toLowerCase().includes(search.toLowerCase())
  );

  return (
    <>
      <div onClick={onClose} style={{
        position: "fixed", inset: 0, background: "rgba(26,13,0,.35)",
        backdropFilter: "blur(3px)", zIndex: 100,
        animation: "fadeIn .2s ease",
      }} />

      <div style={{
        position: "fixed", top: 0, right: 0, bottom: 0, width: 540,
        background: CI.card, borderLeft: `2px solid ${cfg ? cfg.border : CI.border}`,
        boxShadow: "-8px 0 48px rgba(0,0,0,.18)",
        zIndex: 101, display: "flex", flexDirection: "column",
        animation: "slideInRight .28s cubic-bezier(.22,1,.36,1)",
      }}>
        <div style={{
          padding: "20px 24px 16px",
          background: cfg ? cfg.bg : CI.bg,
          borderBottom: `1px solid ${cfg ? cfg.border : CI.border}`,
          flexShrink: 0,
        }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <div>
              <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 4 }}>
                Détail des avis
              </div>
              <div style={{ fontSize: 20, fontWeight: 900, color: cfg ? cfg.color : CI.text, display: "flex", alignItems: "center", gap: 8 }}>
                <SIcon size={20} />
                {label}
                <span style={{ fontSize: 13, fontWeight: 600, color: CI.muted }}>({avis.length} avis)</span>
              </div>
              {modeUrgence && (
                <div style={{ marginTop: 6, fontSize: 11, color: "#8B1A1A", background: "#FEF0F0", border: "1px solid #F5AAAA", borderRadius: 6, padding: "3px 10px", display: "inline-flex", alignItems: "center", gap: 5 }}>
                  <Flame size={11} /> Triés par urgence — les plus critiques en premier
                </div>
              )}
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              {avis.length > 0 && (<>
                <button disabled={csvLoading} onClick={async () => {
                    setCsvLoading(true);
                    try {
                      const sentiment = filtre === "tous" ? null : filtre;
                      const r = await getAvis(sentiment, 1, 9999);
                      exporterCsv(r.data.avis || [], `avis_${filtre}`);
                    } catch {} finally { setCsvLoading(false); }
                  }}
                  title="Exporter tous les avis en CSV"
                  style={{ background: "rgba(0,0,0,.06)", border: "none", borderRadius: 10, padding: "0 10px", height: 36, cursor: "pointer", display: "flex", alignItems: "center", gap: 5, fontSize: 11, fontWeight: 700, color: CI.muted }}
                  onMouseEnter={e => e.currentTarget.style.background = "rgba(0,0,0,.12)"}
                  onMouseLeave={e => e.currentTarget.style.background = "rgba(0,0,0,.06)"}>
                  {csvLoading ? <Loader2 size={13} style={{ animation: "spin .7s linear infinite" }} /> : <Download size={13} />} CSV
                </button>
                <button disabled={xlsxLoading} title="Exporter en Excel"
                  onClick={async () => {
                    setXlsxLoading(true);
                    try {
                      const res = await exporterExcel(filtre === "tous" ? null : filtre);
                      const url = URL.createObjectURL(new Blob([res.data], { type: res.headers["content-type"] }));
                      const a = document.createElement("a"); a.href = url;
                      a.download = `avis_${filtre}_${new Date().toISOString().slice(0,10)}.xlsx`;
                      a.click(); URL.revokeObjectURL(url);
                    } catch {} finally { setXlsxLoading(false); }
                  }}
                  style={{ background: xlsxLoading ? "#D1C4A8" : "#1A6635", border: "none", borderRadius: 10, padding: "0 10px", height: 36, cursor: xlsxLoading ? "not-allowed" : "pointer", display: "flex", alignItems: "center", gap: 5, fontSize: 11, fontWeight: 700, color: "#fff" }}>
                  {xlsxLoading ? <Loader2 size={13} style={{ animation: "spin .7s linear infinite" }} /> : <Download size={13} />} Excel
                </button>
              </>)}
              <button onClick={onClose} style={{ background: "rgba(0,0,0,.06)", border: "none", borderRadius: 10, width: 36, height: 36, cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center" }}
                onMouseEnter={e => e.currentTarget.style.background = "rgba(0,0,0,.12)"}
                onMouseLeave={e => e.currentTarget.style.background = "rgba(0,0,0,.06)"}>
                <X size={16} />
              </button>
            </div>
          </div>

          <input
            value={search} onChange={e => setSearch(e.target.value)}
            placeholder="Rechercher dans les avis…"
            style={{ width: "100%", padding: "9px 14px", borderRadius: 10, fontSize: 13, border: `1.5px solid ${CI.border}` }}
          />
        </div>

        <div style={{ flex: 1, overflowY: "auto", padding: "12px 16px" }}>
          {loading ? (
            <div style={{ padding: 32, textAlign: "center", color: CI.muted }}>
              <Loader2 size={32} style={{ margin: "0 auto 8px", display: "block", animation: "spin .7s linear infinite" }} />
              Chargement…
            </div>
          ) : filtered.length === 0 ? (
            <div style={{ padding: 32, textAlign: "center", color: CI.muted }}>
              <Inbox size={40} style={{ margin: "0 auto 10px", display: "block", opacity: .4 }} />
              <div style={{ fontWeight: 700, marginBottom: 4 }}>Aucun avis trouvé</div>
              <div style={{ fontSize: 12 }}>Effectuez des analyses pour alimenter la base.</div>
            </div>
          ) : (
            filtered.map((a, i) => {
              const c    = sentimentCfg(a.sentiment);
              const prio = a.priorite ? PRIORITE_CFG[a.priorite] : null;
              return (
                <div key={a.id || i} style={{
                  background: prio?.bg || "rgba(255,255,255,.7)",
                  border: `1.5px solid ${prio?.border || CI.border}`,
                  borderLeft: `4px solid ${prio?.color || c.color}`,
                  borderRadius: 12, padding: "12px 14px", marginBottom: 10,
                }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 10, marginBottom: 8 }}>
                    <div style={{ fontSize: 13, color: CI.text, lineHeight: 1.6, flex: 1 }}>{a.texte}</div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-end" }}>
                      <SentimentBadge sentiment={a.sentiment} confiance={a.confiance} />
                      {prio && a.priorite !== "normale" && (
                        <span style={{ fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: prio.color, background: prio.bg, border: `1px solid ${prio.border}`, borderRadius: 99, padding: "2px 8px" }}>
                          {a.priorite === "haute" ? "🔴" : "🟡"} {prio.label}
                        </span>
                      )}
                    </div>
                  </div>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    {a.date && (
                      <span style={{ fontSize: 10, color: CI.muted, background: CI.bg, padding: "2px 8px", borderRadius: 99, display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <Calendar size={10} /> {a.date}
                      </span>
                    )}
                    {a.source && (
                      <span style={{ fontSize: 10, color: CI.muted, background: CI.bg, padding: "2px 8px", borderRadius: 99, display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <Link2 size={10} /> {a.source}
                      </span>
                    )}
                    {a.produit && (
                      <span style={{ fontSize: 10, color: CI.muted, background: CI.bg, padding: "2px 8px", borderRadius: 99, display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <Package size={10} /> {a.produit}
                      </span>
                    )}
                    {a.region && (
                      <span style={{ fontSize: 10, color: CI.muted, background: CI.bg, padding: "2px 8px", borderRadius: 99, display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <MapPin size={10} /> {a.region}
                      </span>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>

        {!loading && (
          <div style={{ padding: "10px 16px", borderTop: `1px solid ${CI.border}`, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
            <span style={{ fontSize: 11, color: CI.muted }}>
              {totalCount} avis au total {search && `· filtre "${search}"`}
            </span>
            {totalPages > 1 && (
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <button onClick={() => changerPage(page - 1)} disabled={page <= 1}
                  style={{ background: "none", border: `1px solid ${CI.border}`, borderRadius: 7, padding: "4px 8px", cursor: page <= 1 ? "not-allowed" : "pointer", opacity: page <= 1 ? 0.4 : 1 }}>
                  <ChevronLeft size={13} />
                </button>
                <span style={{ fontSize: 11, color: CI.muted, fontWeight: 700 }}>{page} / {totalPages}</span>
                <button onClick={() => changerPage(page + 1)} disabled={page >= totalPages}
                  style={{ background: "none", border: `1px solid ${CI.border}`, borderRadius: 7, padding: "4px 8px", cursor: page >= totalPages ? "not-allowed" : "pointer", opacity: page >= totalPages ? 0.4 : 1 }}>
                  <ChevronRight size={13} />
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </>
  );
}

// ── Section Alertes ────────────────────────────────────────────────────────────
function AlertesSection() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [ouvert, setOuvert]   = useState(true);

  useEffect(() => {
    getAlertes()
      .then(r => setData(r.data))
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return null;
  if (!data)   return null;

  const { alertes, nb_critiques, nb_attention } = data;

  const iconAlerteColor = nb_critiques > 0 ? CI.red : nb_attention > 0 ? "#D97706" : CI.green;
  const IconAlerte      = nb_critiques > 0 ? BellRing : Bell;

  return (
    <div style={{
      background: CI.card, border: `1.5px solid ${nb_critiques > 0 ? "#F5AAAA" : nb_attention > 0 ? "#FDB976" : "#7DD4A6"}`,
      borderRadius: 16, marginBottom: 24, overflow: "hidden",
    }}>
      <button onClick={() => setOuvert(o => !o)} style={{
        width: "100%", background: "none", border: "none", cursor: "pointer",
        display: "flex", alignItems: "center", justifyContent: "space-between",
        padding: "14px 20px",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <IconAlerte size={18} color={iconAlerteColor} />
          <span style={{ fontWeight: 800, fontSize: 14, color: CI.text }}>
            Alertes décisionnelles
          </span>
          {nb_critiques > 0 && (
            <span style={{ background: CI.red, color: "#fff", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 800 }}>
              {nb_critiques} critique{nb_critiques > 1 ? "s" : ""}
            </span>
          )}
          {nb_attention > 0 && (
            <span style={{ background: "#F59E0B", color: "#fff", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 800 }}>
              {nb_attention} attention
            </span>
          )}
          {nb_critiques === 0 && nb_attention === 0 && (
            <span style={{ background: CI.green, color: "#fff", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 800 }}>
              OK
            </span>
          )}
        </div>
        {ouvert ? <ChevronUp size={16} color={CI.muted} /> : <ChevronDown size={16} color={CI.muted} />}
      </button>

      {ouvert && (
        <div style={{ padding: "0 16px 16px", display: "flex", flexDirection: "column", gap: 8 }}>
          {alertes.map((a, i) => {
            const cfg = a.type === "critique"
              ? { bg: "#FEF0F0", border: "#F5AAAA", color: "#8B1A1A", Icon: AlertOctagon }
              : a.type === "attention"
              ? { bg: "#FFFBEB", border: "#FDE68A", color: "#92400E", Icon: AlertTriangle }
              : { bg: "#E8F8EF", border: "#7DD4A6", color: "#1A6635", Icon: CheckCircle2 };

            return (
              <div key={i} style={{
                display: "flex", alignItems: "flex-start", gap: 12,
                background: cfg.bg, border: `1px solid ${cfg.border}`,
                borderRadius: 10, padding: "10px 14px",
              }}>
                <cfg.Icon size={16} color={cfg.color} style={{ marginTop: 2, flexShrink: 0 }} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontWeight: 700, fontSize: 13, color: cfg.color, marginBottom: 2 }}>{a.titre}</div>
                  <div style={{ fontSize: 12, color: CI.text }}>{a.message}</div>
                </div>
                <div style={{
                  fontWeight: 900, fontSize: 14, color: cfg.color,
                  background: "rgba(255,255,255,.6)", borderRadius: 8,
                  padding: "4px 10px", flexShrink: 0, whiteSpace: "nowrap",
                }}>
                  {a.valeur}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

// ── Section Produits critiques ─────────────────────────────────────────────────
function ProduitsSection() {
  const [produits, setProduits] = useState([]);
  const [loading, setLoading]   = useState(true);
  const [ouvert, setOuvert]     = useState(true);

  useEffect(() => {
    getStatParProduit()
      .then(r => {
        const tous = r.data.par_produit || [];
        // Tous les produits triés par satisfaction croissante
        setProduits(tous.sort((a, b) => a.satisfaction - b.satisfaction));
      })
      .catch(() => setProduits([]))
      .finally(() => setLoading(false));
  }, []);

  if (loading || produits.length === 0) return null;

  const critiques  = produits.filter(p => p.satisfaction < 50);
  const attention  = produits.filter(p => p.satisfaction >= 50 && p.satisfaction < 70);
  const bons       = produits.filter(p => p.satisfaction >= 70);

  return (
    <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, marginBottom: 24, overflow: "hidden" }}>
      <button onClick={() => setOuvert(o => !o)} style={{
        width: "100%", background: "none", border: "none", cursor: "pointer",
        display: "flex", alignItems: "center", justifyContent: "space-between",
        padding: "14px 20px",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Package size={18} color={CI.orange} />
          <span style={{ fontWeight: 800, fontSize: 14, color: CI.text }}>
            Performance par produit
          </span>
          {critiques.length > 0 && (
            <span style={{ background: CI.red, color: "#fff", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 800 }}>
              {critiques.length} critique{critiques.length > 1 ? "s" : ""}
            </span>
          )}
        </div>
        {ouvert ? <ChevronUp size={16} color={CI.muted} /> : <ChevronDown size={16} color={CI.muted} />}
      </button>

      {ouvert && (
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
            <thead>
              <tr style={{ background: CI.bg }}>
                {["Produit", "Total avis", "Positifs", "Négatifs", "Neutres", "Satisfaction", "Statut"].map(h => (
                  <th key={h} style={{ padding: "10px 16px", textAlign: "left", color: CI.muted, fontSize: 10, fontWeight: 800, textTransform: "uppercase", letterSpacing: ".8px" }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {produits.map((p, i) => {
                const satColor = p.satisfaction >= 70 ? CI.green : p.satisfaction >= 50 ? "#D97706" : CI.red;
                const statut   = p.satisfaction >= 70 ? { label: "Bon", bg: "#E8F8EF", color: "#1A6635" }
                               : p.satisfaction >= 50 ? { label: "À surveiller", bg: "#FFFBEB", color: "#92400E" }
                               : { label: "Critique", bg: "#FEF0F0", color: "#8B1A1A" };
                return (
                  <tr key={i} style={{ borderTop: `1px solid ${CI.border}`, background: p.satisfaction < 50 ? "#FFF8F8" : "transparent" }}>
                    <td style={{ padding: "10px 16px", fontWeight: 700, color: CI.text }}>{p.produit}</td>
                    <td style={{ padding: "10px 16px", color: CI.text }}>{p.total}</td>
                    <td style={{ padding: "10px 16px", color: CI.green, fontWeight: 600 }}>{p.positifs}</td>
                    <td style={{ padding: "10px 16px", color: CI.red, fontWeight: 600 }}>{p.negatifs}</td>
                    <td style={{ padding: "10px 16px", color: CI.orange }}>{p.neutres}</td>
                    <td style={{ padding: "10px 16px" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <div style={{ width: 60, height: 6, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                          <div style={{ width: `${p.satisfaction}%`, height: "100%", background: satColor, borderRadius: 99 }} />
                        </div>
                        <span style={{ fontWeight: 800, color: satColor, fontSize: 12 }}>{p.satisfaction.toFixed(0)}%</span>
                      </div>
                    </td>
                    <td style={{ padding: "10px 16px" }}>
                      <span style={{ background: statut.bg, color: statut.color, borderRadius: 99, padding: "3px 12px", fontSize: 11, fontWeight: 700 }}>
                        {statut.label}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>

          {/* Résumé sous le tableau */}
          <div style={{ display: "flex", gap: 12, padding: "12px 16px", borderTop: `1px solid ${CI.border}` }}>
            {[
              { label: "Bons (≥70%)",    count: bons.length,      color: CI.green },
              { label: "À surveiller",   count: attention.length, color: "#D97706" },
              { label: "Critiques (<50%)", count: critiques.length, color: CI.red },
            ].map(item => (
              <div key={item.label} style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 12 }}>
                <div style={{ width: 8, height: 8, borderRadius: 2, background: item.color }} />
                <span style={{ color: CI.muted }}>{item.label} :</span>
                <span style={{ fontWeight: 800, color: item.color }}>{item.count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Section Mots-clés négatifs ─────────────────────────────────────────────────
function ThemesSection() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [ouvert, setOuvert]   = useState(false);

  const charger = () => {
    if (data || loading) { setOuvert(o => !o); return; }
    setLoading(true); setOuvert(true);
    getThemesNegatifs()
      .then(r => setData(r.data))
      .catch(() => setData({ themes: [], nb_avis: 0, message: "Erreur de chargement." }))
      .finally(() => setLoading(false));
  };

  const CATEGORIE_COLOR = {
    "Livraison": "#1A4A7A", "Prix": "#7A4800", "Qualité produit": "#8B1A1A",
    "Service client": "#1A6635", "Application / UX": "#7C3AED", "Autre": CI.muted,
  };

  return (
    <div style={{ background: CI.card, border: `1.5px solid #F5AAAA`, borderRadius: 16, marginBottom: 24, overflow: "hidden" }}>
      <button onClick={charger} style={{ width: "100%", background: "none", border: "none", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "14px 20px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Hash size={18} color={CI.red} />
          <span style={{ fontWeight: 800, fontSize: 14, color: CI.text }}>Mots-clés récurrents dans les avis négatifs</span>
          {data && <span style={{ fontSize: 11, color: CI.muted }}>({data.nb_avis} avis analysés)</span>}
        </div>
        {ouvert ? <ChevronUp size={16} color={CI.muted} /> : <ChevronDown size={16} color={CI.muted} />}
      </button>

      {ouvert && (
        <div style={{ padding: "0 16px 16px" }}>
          {loading && (
            <div style={{ textAlign: "center", padding: 24, color: CI.muted }}>
              <Loader2 size={28} style={{ margin: "0 auto 8px", display: "block", animation: "spin .7s linear infinite" }} />
              Extraction des thèmes via LDA…
            </div>
          )}
          {data?.message && data.themes.length === 0 && (
            <div style={{ color: CI.muted, fontSize: 13, padding: "8px 0" }}>{data.message}</div>
          )}
          {data?.themes?.length > 0 && (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {data.themes.map((t, i) => {
                const col = CATEGORIE_COLOR[t.categorie] || CI.muted;
                return (
                  <div key={i} style={{ background: "#FEF0F0", border: "1px solid #F5AAAA", borderLeft: `4px solid ${col}`, borderRadius: 12, padding: "12px 16px" }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
                      <span style={{ fontWeight: 800, fontSize: 13, color: col }}>{t.categorie}</span>
                      <span style={{ fontSize: 10, color: CI.muted, background: "rgba(255,255,255,.7)", border: `1px solid #F5AAAA`, borderRadius: 99, padding: "2px 8px" }}>
                        poids {(t.poids * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {t.mots_cles.map((mot, j) => (
                        <span key={j} style={{ background: "rgba(255,255,255,.8)", border: `1px solid #F5AAAA`, borderRadius: 99, padding: "3px 10px", fontSize: 12, color: CI.text, fontWeight: 600 }}>
                          {mot}
                        </span>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── Dashboard principal ────────────────────────────────────────────────────────
function ModaleSuppression({ onConfirm, onCancel, loading }) {
  return (
    <>
      <div onClick={onCancel} style={{ position: "fixed", inset: 0, background: "rgba(20,20,30,.5)", backdropFilter: "blur(4px)", zIndex: 300 }} />
      <div style={{
        position: "fixed", top: "50%", left: "50%", transform: "translate(-50%,-50%)",
        background: "#fff", borderRadius: 20, padding: 32, width: 420, maxWidth: "90vw",
        boxShadow: "0 24px 80px rgba(0,0,0,.25)", zIndex: 301,
        animation: "fadeUp .2s cubic-bezier(.22,1,.36,1)",
      }}>
        <div style={{ width: 56, height: 56, borderRadius: 16, background: "#FEF0F0", display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 16px" }}>
          <Trash2 size={28} color="#8B1A1A" />
        </div>
        <h2 style={{ textAlign: "center", fontSize: 18, fontWeight: 900, color: "#1A141E", marginBottom: 10 }}>
          Supprimer toutes les données ?
        </h2>
        <p style={{ textAlign: "center", fontSize: 13, color: "#6B7280", lineHeight: 1.7, marginBottom: 24 }}>
          Cette action supprimera <strong>tous les avis et toutes les analyses</strong> de votre organisation.<br />
          <span style={{ color: "#8B1A1A", fontWeight: 700 }}>Cette action est irréversible.</span>
        </p>
        <div style={{ display: "flex", gap: 10 }}>
          <button onClick={onCancel} disabled={loading} style={{
            flex: 1, padding: "11px", borderRadius: 12, border: "1.5px solid #E5E7EB",
            background: "#fff", fontWeight: 700, fontSize: 14, cursor: "pointer", color: "#6B7280",
          }}>
            Annuler
          </button>
          <button onClick={onConfirm} disabled={loading} style={{
            flex: 1, padding: "11px", borderRadius: 12, border: "none",
            background: loading ? "#D1C4A8" : "linear-gradient(135deg,#8B1A1A,#C0392B)",
            color: "#fff", fontWeight: 800, fontSize: 14,
            cursor: loading ? "not-allowed" : "pointer",
            boxShadow: loading ? "none" : "0 4px 14px rgba(139,26,26,.35)",
            display: "flex", alignItems: "center", justifyContent: "center", gap: 8,
          }}>
            {loading
              ? <><Loader2 size={15} style={{ animation: "spin .7s linear infinite" }} /> Suppression…</>
              : <><Trash2 size={15} /> Supprimer tout</>
            }
          </button>
        </div>
      </div>
    </>
  );
}

export default function Dashboard() {
  const [stats, setStats]         = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading]     = useState(true);
  const [error, setError]         = useState(null);
  const [panneau, setPanneau]     = useState(null);
  const [pdfLoading, setPdfLoading]     = useState(false);
  const [showSupprModal, setShowSupprModal] = useState(false);
  const [supprLoading,  setSupprLoading]   = useState(false);

  const chargerStats = useCallback(() => {
    setLoading(true);
    Promise.all([
      getStatistiques(),
      getAnalyticsAvancees().catch(() => null),
    ])
      .then(([r, ra]) => {
        setStats(r.data);
        if (ra) setAnalytics(ra.data);
      })
      .catch(() => setError("Impossible de contacter l'API sur localhost:8004"))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { chargerStats(); }, [chargerStats]);

  const telechargerPdf = async () => {
    setPdfLoading(true);
    try {
      const res  = await downloadPdf();
      const url  = URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const a    = document.createElement("a");
      a.href     = url;
      a.download = `rapport_sentimentci_${new Date().toISOString().slice(0,10)}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert("Erreur lors de la génération du PDF.");
    } finally {
      setPdfLoading(false);
    }
  };

  const supprimerTout = async () => {
    setSupprLoading(true);
    try {
      await supprimerTousAvis();
      // Vide aussi le localStorage des pages d'analyse
      ["sentimentci_last_manuelle", "sentimentci_last_lot", "sentimentci_last_csv"].forEach(k => {
        try { localStorage.removeItem(k); } catch {}
      });
      setShowSupprModal(false);
      chargerStats();
    } catch (e) {
      alert("Erreur lors de la suppression : " + (e.response?.data?.detail || e.message));
    } finally {
      setSupprLoading(false);
    }
  };

  if (loading) return (
    <div className="page-content" style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: 300 }}>
      <div style={{ textAlign: "center", color: CI.muted }}>
        <Loader2 size={40} style={{ margin: "0 auto 12px", display: "block", animation: "spin .7s linear infinite" }} />
        <div style={{ fontWeight: 700 }}>Chargement du dashboard…</div>
      </div>
    </div>
  );

  if (error) return (
    <div className="page-content">
      <div style={{ color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20 }}>
        <div style={{ fontWeight: 800, marginBottom: 8, display: "flex", alignItems: "center", gap: 8 }}>
          <AlertOctagon size={18} /> Erreur de connexion
        </div>
        <div style={{ fontSize: 13 }}>{error}</div>
        <button onClick={chargerStats} style={{ marginTop: 12, background: CI.orange, color: "#fff", border: "none", borderRadius: 8, padding: "8px 18px", fontWeight: 700, cursor: "pointer" }}>
          Réessayer
        </button>
      </div>
    </div>
  );

  const pieData = [
    { name: "Positifs", value: stats.positifs, color: CI.green,   key: "Positif" },
    { name: "Négatifs", value: stats.negatifs, color: CI.red,     key: "Négatif" },
    { name: "Neutres",  value: stats.neutres,  color: CI.orange2, key: "Neutre" },
  ].filter(d => d.value > 0);

  const sat      = stats.satisfaction;
  const satColor = sat >= 70 ? CI.green : sat >= 50 ? CI.orange : CI.red;

  const LIGNES = [
    { key: "tous",    label: "Total avis",    icon: FileText,   value: stats.total,    pct: null,         color: CI.orange  },
    { key: "Positif", label: "Positifs",      icon: ThumbsUp,   value: stats.positifs, pct: stats.total ? (stats.positifs/stats.total*100).toFixed(1) : 0, color: CI.green   },
    { key: "Négatif", label: "Négatifs",      icon: ThumbsDown, value: stats.negatifs, pct: stats.total ? (stats.negatifs/stats.total*100).toFixed(1) : 0, color: CI.red     },
    { key: "Neutre",  label: "Neutres",       icon: Minus,      value: stats.neutres,  pct: stats.total ? (stats.neutres/stats.total*100).toFixed(1)  : 0, color: CI.orange2 },
  ];

  return (
    <div className="page-content">
      {/* En-tête */}
      <div className="page-header" style={{ marginBottom: 24, display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
            <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
              <FileText size={13} /> Vue d'ensemble
            </div>
          </div>
          <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Dashboard</h1>
          <p style={{ color: CI.muted, fontSize: 13 }}>Statistiques globales · Indicateurs décisionnels · Alertes automatiques</p>
        </div>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <button onClick={telechargerPdf} disabled={pdfLoading} style={{
            display: "flex", alignItems: "center", gap: 8,
            background: pdfLoading ? "#ccc" : "linear-gradient(135deg,#E8720A,#F89B30)",
            color: "#fff", border: "none", borderRadius: 11,
            padding: "10px 20px", fontWeight: 700, fontSize: 13,
            cursor: pdfLoading ? "not-allowed" : "pointer",
            boxShadow: "0 3px 12px rgba(232,114,10,.28)",
            transition: "all .2s",
          }}>
            {pdfLoading
              ? <><Loader2 size={15} style={{ animation: "spin .7s linear infinite" }} /> Génération…</>
              : <><Download size={15} /> Rapport PDF</>
            }
          </button>
          <button onClick={() => setShowSupprModal(true)} disabled={!stats || stats.total === 0} style={{
            display: "flex", alignItems: "center", gap: 8,
            background: (!stats || stats.total === 0) ? "#f5f5f5" : "#FEF0F0",
            color: (!stats || stats.total === 0) ? "#ccc" : "#8B1A1A",
            border: `1.5px solid ${(!stats || stats.total === 0) ? "#e5e7eb" : "#F5AAAA"}`,
            borderRadius: 11, padding: "10px 18px", fontWeight: 700, fontSize: 13,
            cursor: (!stats || stats.total === 0) ? "not-allowed" : "pointer",
            transition: "all .2s",
          }}
            onMouseEnter={e => { if (stats?.total > 0) e.currentTarget.style.background = "#FDE8E8"; }}
            onMouseLeave={e => { if (stats?.total > 0) e.currentTarget.style.background = "#FEF0F0"; }}
          >
            <Trash2 size={15} /> Supprimer tout
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="kpi-row" style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 24 }}>
        <KpiCard icon={FileText}   value={stats.total.toLocaleString()}    label="Total avis analysés"   sublabel="Cumulé"                                                            color={CI.orange} />
        <KpiCard icon={ThumbsUp}   value={stats.positifs.toLocaleString()} label="Avis positifs"         sublabel={`${stats.total ? (stats.positifs/stats.total*100).toFixed(1) : 0}%`} color={CI.green} />
        <KpiCard icon={ThumbsDown} value={stats.negatifs.toLocaleString()} label="Avis négatifs"         sublabel={`${stats.total ? (stats.negatifs/stats.total*100).toFixed(1) : 0}%`} color={CI.red} />
        <KpiCard icon={Minus}      value={stats.neutres.toLocaleString()}  label="Avis neutres"          sublabel={`${stats.total ? (stats.neutres/stats.total*100).toFixed(1)  : 0}%`} color={CI.orange2} />
        <KpiCard icon={Database}   value={stats.nb_analyses}              label="Analyses enregistrées" sublabel="En base"                                                           color="#7C3AED" />
        {analytics && (
          <KpiCard icon={Activity}
            value={`${analytics.nps > 0 ? "+" : ""}${analytics.nps}`}
            label="NPS"
            sublabel="Net Promoter Score"
            color={analytics.nps >= 30 ? CI.green : analytics.nps >= 0 ? CI.orange : CI.red} />
        )}
        {analytics && (
          <KpiCard icon={Star}
            value={`${analytics.score_reputation.toFixed(0)}/100`}
            label="Réputation"
            sublabel="Score global"
            color={analytics.score_reputation >= 70 ? CI.green : CI.orange} />
        )}
      </div>

      {/* Alertes automatiques */}
      <AlertesSection />

      {/* Satisfaction + Donut + API */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 24 }}>
        <div className="card" style={{ flex: "1 1 200px" }}>
          <SectionTitle>Score de satisfaction</SectionTitle>
          <div style={{ textAlign: "center", paddingTop: 8 }}>
            <div style={{ fontSize: 56, fontWeight: 900, color: satColor, lineHeight: 1 }}>
              {sat.toFixed(1)}<span style={{ fontSize: 22 }}>%</span>
            </div>
            <div style={{ marginTop: 14, height: 8, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
              <div style={{ width: `${sat}%`, height: "100%", borderRadius: 99, background: "linear-gradient(90deg,#E8720A,#009A44)", transition: "width .8s" }} />
            </div>
            <div style={{ marginTop: 10, fontWeight: 800, color: satColor, fontSize: 14, display: "flex", alignItems: "center", justifyContent: "center", gap: 6 }}>
              {sat >= 70 ? <><Trophy size={16} /> Excellente</> : sat >= 50 ? <><TrendingUp size={16} /> Correcte</> : <><TrendingDown size={16} /> Critique</>}
            </div>
            <div style={{ marginTop: 10, fontSize: 11, color: CI.muted }}>
              {sat >= 70 ? "Maintenir les standards actuels" : sat >= 50 ? "Des améliorations sont possibles" : "Action corrective urgente requise"}
            </div>
          </div>
        </div>

        {pieData.length > 0 && (
          <div className="card" style={{ flex: "1 1 260px" }}>
            <SectionTitle>Répartition des sentiments</SectionTitle>
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={75}
                  paddingAngle={3} dataKey="value"
                  onClick={d => setPanneau(d.key)}
                  style={{ cursor: "pointer" }}>
                  {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                </Pie>
                <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }}
                  formatter={(v, n) => [`${v} avis`, n]} />
              </PieChart>
            </ResponsiveContainer>
            <div style={{ display: "flex", justifyContent: "center", gap: 14, marginTop: 4 }}>
              {pieData.map(d => (
                <button key={d.name} onClick={() => setPanneau(d.key)}
                  style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 12, background: "none", border: "none", cursor: "pointer", padding: "4px 8px", borderRadius: 8 }}
                  onMouseEnter={e => e.currentTarget.style.background = "rgba(0,0,0,.05)"}
                  onMouseLeave={e => e.currentTarget.style.background = "none"}>
                  <div style={{ width: 10, height: 10, borderRadius: 2, background: d.color }} />
                  <span style={{ color: CI.text, fontWeight: 600 }}>{d.name}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="card" style={{ flex: "1 1 200px", background: "#E8F8EF", borderColor: "#7DD4A6" }}>
          <SectionTitle>API opérationnelle ✅</SectionTitle>
          <div style={{ fontSize: 13, color: CI.text, lineHeight: 2.1 }}>
            <div><span style={{ fontWeight: 800, color: CI.muted }}>Backend :</span> FastAPI · Python</div>
            <div><span style={{ fontWeight: 800, color: CI.muted }}>Modèle :</span> TF-IDF + SVM Linéaire</div>
            <div><span style={{ fontWeight: 800, color: CI.muted }}>Base :</span> SQLite / PostgreSQL</div>
            <div><span style={{ fontWeight: 800, color: CI.muted }}>NLP :</span> Pipeline + règles linguistiques</div>
          </div>
        </div>
      </div>

      {/* Récapitulatif cliquable */}
      <div className="card" style={{ padding: 0, overflow: "hidden", marginBottom: 24 }}>
        <div style={{ padding: "16px 20px 12px", borderBottom: `1px solid ${CI.border}` }}>
          <SectionTitle>Récapitulatif — cliquez pour consulter les avis</SectionTitle>
          <div style={{ fontSize: 11, color: CI.muted, marginTop: 2 }}>Les avis négatifs sont triés par urgence (mots critiques, majuscules, points d'exclamation)</div>
        </div>
        <div className="table-scroll">
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ background: CI.bg }}>
              {["Catégorie", "Nombre d'avis", "Part", "Barre", "Consulter"].map(h => (
                <th key={h} style={{ padding: "11px 20px", textAlign: "left", fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {LIGNES.map(({ key, label, icon: Icon, value, pct, color }) => (
              <tr key={key}
                onClick={() => stats.total > 0 && setPanneau(key)}
                className="tr-hover"
                style={{ borderTop: `1px solid ${CI.border}`, cursor: stats.total > 0 ? "pointer" : "default" }}>
                <td style={{ padding: "13px 20px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <div style={{ width: 34, height: 34, borderRadius: 10, background: `${color}18`, display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <Icon size={17} color={color} strokeWidth={2} />
                    </div>
                    <div>
                      <span style={{ fontWeight: 700, color: CI.text }}>{label}</span>
                      {key === "Négatif" && <div style={{ fontSize: 10, color: CI.muted }}>Classés par priorité d'urgence</div>}
                    </div>
                  </div>
                </td>
                <td style={{ padding: "13px 20px" }}>
                  <span style={{ fontSize: 22, fontWeight: 900, color }}>{value.toLocaleString()}</span>
                </td>
                <td style={{ padding: "13px 20px" }}>
                  {pct !== null ? (
                    <span style={{ fontSize: 14, fontWeight: 700, color }}>{pct}%</span>
                  ) : (
                    <span style={{ fontSize: 12, color: CI.muted }}>—</span>
                  )}
                </td>
                <td style={{ padding: "13px 20px", minWidth: 140 }}>
                  {pct !== null && (
                    <div style={{ width: "100%", height: 7, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                      <div style={{ width: `${pct}%`, height: "100%", background: color, borderRadius: 99, transition: "width .8s" }} />
                    </div>
                  )}
                </td>
                <td style={{ padding: "13px 20px" }}>
                  {stats.total > 0 && (
                    <div style={{
                      display: "inline-flex", alignItems: "center", gap: 5,
                      background: `${color}15`, border: `1px solid ${color}40`,
                      color, borderRadius: 99, padding: "5px 14px",
                      fontSize: 12, fontWeight: 700,
                    }}>
                      Voir les avis →
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      </div>

      {/* Produits critiques */}
      <ProduitsSection />

      {/* Mots-clés négatifs */}
      <ThemesSection />

      {/* Top mots-clés globaux */}
      {analytics?.keywords?.length > 0 && (
        <div className="card" style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <Hash size={16} color={CI.orange} />
              <SectionTitle>Mots-clés les plus fréquents</SectionTitle>
            </div>
            <span style={{ fontSize: 10, color: CI.muted, fontWeight: 600 }}>
              Tous sentiments confondus · {analytics.total} avis
            </span>
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {analytics.keywords.slice(0, 18).map((k, i) => {
              const max   = analytics.keywords[0]?.count || 1;
              const ratio = k.count / max;
              const size  = 11 + ratio * 7;
              const cols  = [CI.orange, CI.green, "#7C3AED", "#E8720A", "#009A44"];
              const color = cols[i % cols.length];
              return (
                <span key={k.mot} style={{
                  fontSize: size, fontWeight: ratio > 0.6 ? 800 : 600,
                  color, opacity: 0.5 + ratio * 0.5,
                  background: "rgba(255,255,255,.6)",
                  border: `1px solid ${CI.border}`,
                  borderRadius: 99, padding: "3px 11px",
                  cursor: "default", transition: "opacity .2s, transform .2s",
                }}
                  title={`${k.count} occurrence${k.count > 1 ? "s" : ""}`}
                  onMouseEnter={e => { e.currentTarget.style.opacity = "1"; e.currentTarget.style.transform = "scale(1.08)"; }}
                  onMouseLeave={e => { e.currentTarget.style.opacity = `${0.5 + ratio * 0.5}`; e.currentTarget.style.transform = "scale(1)"; }}>
                  {k.mot}
                  <span style={{ fontSize: 9, color: CI.muted, marginLeft: 4 }}>×{k.count}</span>
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* Lien rapide recommandations */}
      {analytics && (
        <div style={{ background: "linear-gradient(135deg,#F3EEFF,#EDE0C8)", border: "1.5px solid #C4B5FD", borderRadius: 16, padding: "20px 24px", marginBottom: 24, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, flexWrap: "wrap" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div style={{ width: 40, height: 40, borderRadius: 12, background: "linear-gradient(135deg,#7C3AED,#A855F7)", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Lightbulb size={20} color="#fff" />
            </div>
            <div>
              <div style={{ fontWeight: 900, fontSize: 15, color: "#4C1D95" }}>Recommandations IA disponibles</div>
              <div style={{ fontSize: 12, color: "#7C3AED" }}>
                Basées sur vos {analytics.total} avis · NPS {analytics.nps > 0 ? "+" : ""}{analytics.nps} · Satisfaction {analytics.satisfaction.toFixed(1)} %
              </div>
            </div>
          </div>
          <div style={{ fontSize: 12, color: "#7C3AED", fontWeight: 700, background: "rgba(124,58,237,.12)", border: "1px solid #C4B5FD", borderRadius: 10, padding: "8px 16px" }}>
            ← Menu "Recommandations IA"
          </div>
        </div>
      )}

      {panneau && <PanneauDetail filtre={panneau} onClose={() => setPanneau(null)} />}

      {showSupprModal && (
        <ModaleSuppression
          onConfirm={supprimerTout}
          onCancel={() => setShowSupprModal(false)}
          loading={supprLoading}
        />
      )}
    </div>
  );
}
