import { useEffect, useState } from "react";
import {
  RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip, Cell,
} from "recharts";
import { getAnalyticsAvancees } from "../api";
import SectionTitle from "../components/SectionTitle";
import { CI } from "../theme";
import {
  BarChart3, Loader2, AlertOctagon, ThumbsUp, ThumbsDown,
  Minus, Trophy, TrendingUp, TrendingDown, Hash, RefreshCw,
  Star, Activity,
} from "lucide-react";

function ScoreReputation({ score }) {
  const color = score >= 70 ? CI.green : score >= 50 ? CI.orange : CI.red;
  const label = score >= 80 ? "Excellente" : score >= 60 ? "Bonne" : score >= 40 ? "Correcte" : "Faible";
  const LIcon = score >= 70 ? Trophy : score >= 50 ? TrendingUp : TrendingDown;
  const stars = Math.round((score / 100) * 5);

  return (
    <div style={{ textAlign: "center" }}>
      <div style={{ fontSize: 11, fontWeight: 800, letterSpacing: "1.2px", textTransform: "uppercase", color: CI.muted, marginBottom: 8 }}>
        Score de réputation
      </div>
      <div style={{ fontSize: 58, fontWeight: 900, color, lineHeight: 1 }}>
        {score.toFixed(0)}<span style={{ fontSize: 22 }}>/100</span>
      </div>
      <div style={{ display: "flex", justifyContent: "center", gap: 3, margin: "10px 0 6px" }}>
        {Array.from({ length: 5 }, (_, i) => (
          <Star key={i} size={16} fill={i < stars ? "#F89B30" : "none"} color={i < stars ? "#F89B30" : "#D0B898"} />
        ))}
      </div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 6, fontWeight: 800, color, fontSize: 14 }}>
        <LIcon size={15} /> {label}
      </div>
      <div style={{ fontSize: 11, color: CI.muted, marginTop: 6 }}>
        Satisfaction (70 %) + NPS normalisé (30 %)
      </div>
    </div>
  );
}

function NpsZone({ nps }) {
  const zones = [
    { min: -100, max: -20, label: "Critique",  color: "#C00000", bg: "#FEF0F0" },
    { min: -20,  max:   0, label: "Faible",    color: "#E8720A", bg: "#FFF7ED" },
    { min:   0,  max:  30, label: "Passable",  color: "#F59E0B", bg: "#FFFBEB" },
    { min:  30,  max:  50, label: "Bon",       color: "#16A34A", bg: "#E8F8EF" },
    { min:  50,  max: 100, label: "Excellent", color: "#009A44", bg: "#DCFCE7" },
  ];
  const zone = zones.find(z => nps >= z.min && nps < z.max) || zones[zones.length - 1];
  const pct  = ((nps + 100) / 200) * 100;

  return (
    <div>
      <div style={{ fontSize: 11, fontWeight: 800, letterSpacing: "1px", textTransform: "uppercase", color: CI.muted, marginBottom: 10 }}>
        Positionnement NPS
      </div>
      <div style={{ position: "relative", height: 18, borderRadius: 99, overflow: "hidden", background: "linear-gradient(90deg,#C00000 0%,#E8720A 25%,#F59E0B 50%,#16A34A 75%,#009A44 100%)", marginBottom: 8 }}>
        <div style={{ position: "absolute", top: "50%", left: `${pct}%`, transform: "translate(-50%,-50%)", width: 18, height: 18, background: "#fff", border: `3px solid ${zone.color}`, borderRadius: "50%", boxShadow: "0 2px 8px rgba(0,0,0,.25)" }} />
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 9, color: CI.muted, fontWeight: 700 }}>
        <span>-100</span><span>-20</span><span>0</span><span>+30</span><span>+50</span><span>+100</span>
      </div>
      <div style={{ marginTop: 10, background: zone.bg, border: `1px solid ${zone.color}`, borderRadius: 10, padding: "8px 14px", display: "flex", alignItems: "center", gap: 8 }}>
        <div style={{ width: 10, height: 10, borderRadius: "50%", background: zone.color, flexShrink: 0 }} />
        <span style={{ fontWeight: 800, fontSize: 13, color: zone.color }}>Zone {zone.label} — NPS {nps > 0 ? "+" : ""}{nps}</span>
      </div>
    </div>
  );
}

function KeywordCloud({ keywords }) {
  if (!keywords || keywords.length === 0) return (
    <div style={{ color: CI.muted, fontSize: 13, padding: "12px 0" }}>Aucun mot-clé détecté.</div>
  );
  const max = keywords[0]?.count || 1;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 12 }}>
      {keywords.map((k, i) => {
        const ratio    = k.count / max;
        const size     = 11 + ratio * 8;
        const opacity  = 0.45 + ratio * 0.55;
        const colors   = [CI.orange, CI.green, "#7C3AED", "#E8720A", "#009A44"];
        const color    = colors[i % colors.length];
        return (
          <span key={k.mot} style={{
            fontSize: size, fontWeight: ratio > 0.6 ? 800 : 600,
            color, opacity,
            background: "rgba(255,255,255,.6)",
            border: `1px solid ${CI.border}`,
            borderRadius: 99, padding: "3px 12px",
            transition: "opacity .2s, transform .2s",
            cursor: "default",
          }}
            onMouseEnter={e => { e.currentTarget.style.opacity = "1"; e.currentTarget.style.transform = "scale(1.08)"; }}
            onMouseLeave={e => { e.currentTarget.style.opacity = `${opacity}`; e.currentTarget.style.transform = "scale(1)"; }}
            title={`${k.count} occurrence${k.count > 1 ? "s" : ""}`}>
            {k.mot}
            <span style={{ fontSize: 9, color: CI.muted, marginLeft: 4 }}>×{k.count}</span>
          </span>
        );
      })}
    </div>
  );
}

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, padding: "8px 14px", fontSize: 12 }}>
      <div style={{ fontWeight: 800, marginBottom: 4 }}>{payload[0].payload.name}</div>
      <div style={{ color: payload[0].fill }}>{payload[0].value} avis ({payload[0].payload.pct} %)</div>
    </div>
  );
};

export default function AnalyticsAvancees() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  const charger = () => {
    setLoading(true); setError(null);
    getAnalyticsAvancees()
      .then(r => setData(r.data))
      .catch(() => setError("Impossible de charger les analytics."))
      .finally(() => setLoading(false));
  };

  useEffect(() => { charger(); }, []);

  if (loading) return (
    <div className="page-content" style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: 320 }}>
      <div style={{ textAlign: "center", color: CI.muted }}>
        <Loader2 size={40} style={{ margin: "0 auto 12px", display: "block", animation: "spin .7s linear infinite" }} />
        <div style={{ fontWeight: 700 }}>Chargement des analytics…</div>
      </div>
    </div>
  );

  if (error) return (
    <div className="page-content">
      <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20, color: "#8B1A1A" }}>
        <div style={{ fontWeight: 800, display: "flex", alignItems: "center", gap: 8 }}>
          <AlertOctagon size={18} /> {error}
        </div>
        <button onClick={charger} className="btn-primary" style={{ marginTop: 12 }}>Réessayer</button>
      </div>
    </div>
  );

  const {
    nps = 0, score_reputation = 0, satisfaction = 0, total = 0,
    promoteurs = 0, passifs = 0, detracteurs = 0,
    pct_promoteurs = 0, pct_passifs = 0, pct_detracteurs = 0,
    keywords = [],
  } = data || {};

  const barData = [
    { name: "Promoteurs", value: promoteurs,   pct: pct_promoteurs,  color: CI.green  },
    { name: "Passifs",    value: passifs,       pct: pct_passifs,     color: CI.orange2 },
    { name: "Détracteurs",value: detracteurs,  pct: pct_detracteurs, color: CI.red    },
  ];

  const radarData = [
    { subject: "Satisfaction",  A: satisfaction },
    { subject: "NPS norm.",     A: Math.max(0, (nps + 100) / 2) },
    { subject: "Promoteurs",    A: pct_promoteurs },
    { subject: "Réputation",    A: score_reputation },
    { subject: "Fidélité",      A: Math.min(100, satisfaction * 0.9 + pct_promoteurs * 0.1) },
  ];

  return (
    <div className="page-content">
      {/* En-tête */}
      <div className="page-header" style={{ marginBottom: 24, display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
            <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
              <BarChart3 size={13} /> Analyse avancée
            </div>
          </div>
          <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Analytics avancées</h1>
          <p style={{ color: CI.muted, fontSize: 13 }}>NPS · Score réputation · Mots-clés · Radar de performance</p>
        </div>
        <button onClick={charger} style={{ display: "flex", alignItems: "center", gap: 7, background: "none", border: `1.5px solid ${CI.border}`, borderRadius: 10, padding: "8px 16px", fontSize: 12, fontWeight: 700, color: CI.muted, cursor: "pointer" }}
          onMouseEnter={e => { e.currentTarget.style.borderColor = CI.orange; e.currentTarget.style.color = CI.orange; }}
          onMouseLeave={e => { e.currentTarget.style.borderColor = CI.border; e.currentTarget.style.color = CI.muted; }}>
          <RefreshCw size={13} /> Actualiser
        </button>
      </div>

      {/* KPI row */}
      <div className="kpi-row" style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 24 }}>
        {[
          { icon: Activity,   value: `${nps > 0 ? "+" : ""}${nps}`,          label: "NPS",              sub: "Net Promoter Score", color: nps >= 0 ? CI.green : CI.red },
          { icon: Star,       value: `${score_reputation.toFixed(0)}/100`,   label: "Score réputation", sub: "Performance globale", color: score_reputation >= 70 ? CI.green : CI.orange },
          { icon: ThumbsUp,   value: promoteurs,                             label: "Promoteurs",       sub: `${pct_promoteurs} %`, color: CI.green },
          { icon: Minus,      value: passifs,                                label: "Passifs",          sub: `${pct_passifs} %`,    color: CI.orange2 },
          { icon: ThumbsDown, value: detracteurs,                            label: "Détracteurs",      sub: `${pct_detracteurs} %`,color: CI.red },
        ].map((k, i) => (
          <div key={i} className="kpi-card" style={{ animationDelay: `${i * 0.05}s` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
              <div style={{ width: 30, height: 30, borderRadius: 8, background: `${k.color}18`, display: "flex", alignItems: "center", justifyContent: "center" }}>
                <k.icon size={15} color={k.color} />
              </div>
              <span style={{ fontSize: 10, fontWeight: 800, textTransform: "uppercase", letterSpacing: ".8px", color: CI.muted }}>{k.label}</span>
            </div>
            <div style={{ fontSize: 26, fontWeight: 900, color: k.color, lineHeight: 1 }}>{k.value}</div>
            <div style={{ fontSize: 11, color: CI.muted, marginTop: 4 }}>{k.sub}</div>
          </div>
        ))}
      </div>

      {/* NPS gauge + Score réputation */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 24 }}>
        <div className="card" style={{ flex: "1 1 260px" }}>
          <SectionTitle>Net Promoter Score</SectionTitle>
          <div style={{ marginTop: 16 }}>
            <NpsZone nps={nps} />
          </div>
        </div>

        <div className="card" style={{ flex: "1 1 200px", textAlign: "center" }}>
          <SectionTitle>Réputation</SectionTitle>
          <div style={{ marginTop: 8 }}>
            <ScoreReputation score={score_reputation} />
          </div>
        </div>

        {/* Radar */}
        <div className="card" style={{ flex: "1 1 240px" }}>
          <SectionTitle>Radar de performance</SectionTitle>
          <ResponsiveContainer width="100%" height={200}>
            <RadarChart data={radarData}>
              <PolarGrid stroke={CI.border} />
              <PolarAngleAxis dataKey="subject" tick={{ fontSize: 10, fill: CI.muted, fontWeight: 700 }} />
              <Radar name="Score" dataKey="A" stroke={CI.orange} fill={CI.orange} fillOpacity={0.22} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Répartition promoteurs/passifs/détracteurs */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 24 }}>
        <div className="card" style={{ flex: "1 1 280px" }}>
          <SectionTitle>Promoteurs · Passifs · Détracteurs</SectionTitle>
          <div style={{ fontSize: 11, color: CI.muted, marginBottom: 12 }}>Total : {total} avis analysés</div>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={barData} barCategoryGap="35%">
              <XAxis dataKey="name" tick={{ fontSize: 11, fontWeight: 700, fill: CI.text }} axisLine={false} tickLine={false} />
              <YAxis hide />
              <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(232,114,10,.06)" }} />
              <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                {barData.map((d, i) => <Cell key={i} fill={d.color} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 8 }}>
            {barData.map(d => (
              <div key={d.name} style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11 }}>
                <div style={{ width: 10, height: 10, borderRadius: 2, background: d.color }} />
                <span style={{ color: CI.text, fontWeight: 700 }}>{d.name}</span>
                <span style={{ color: CI.muted }}>{d.pct} %</span>
              </div>
            ))}
          </div>
        </div>

        {/* Méthode de calcul */}
        <div className="card" style={{ flex: "1 1 240px", background: "#F9F5FF", borderColor: "#C4B5FD" }}>
          <SectionTitle>Comment c'est calculé ?</SectionTitle>
          <div style={{ marginTop: 12, fontSize: 12, color: CI.text, lineHeight: 2 }}>
            <div><span style={{ fontWeight: 800, color: "#7C3AED" }}>NPS</span> = % Positifs − % Négatifs</div>
            <div><span style={{ fontWeight: 800, color: "#7C3AED" }}>Réputation</span> = Satisfaction × 70 % + NPS_norm × 30 %</div>
            <div><span style={{ fontWeight: 800, color: CI.green }}>Promoteurs</span> = Avis positifs (bouche-à-oreille)</div>
            <div><span style={{ fontWeight: 800, color: CI.orange2 }}>Passifs</span> = Avis neutres (indifférents)</div>
            <div><span style={{ fontWeight: 800, color: CI.red }}>Détracteurs</span> = Avis négatifs (risque réputation)</div>
          </div>
          <div style={{ marginTop: 14, background: "rgba(124,58,237,.08)", border: "1px solid #C4B5FD", borderRadius: 10, padding: "10px 14px", fontSize: 11, color: "#7C3AED", fontWeight: 600, lineHeight: 1.6 }}>
            Un NPS supérieur à +30 est considéré comme excellent dans la plupart des secteurs.
          </div>
        </div>
      </div>

      {/* Nuage de mots-clés */}
      <div className="card" style={{ marginBottom: 24 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
          <Hash size={16} color={CI.orange} />
          <SectionTitle>Mots-clés les plus fréquents</SectionTitle>
        </div>
        <div style={{ fontSize: 11, color: CI.muted, marginBottom: 4 }}>Extraits automatiquement de tous vos avis — hors mots grammaticaux</div>
        <KeywordCloud keywords={keywords} />
      </div>
    </div>
  );
}
