import { useEffect, useState } from "react";
import { getRecommandations } from "../api";
import SectionTitle from "../components/SectionTitle";
import { CI } from "../theme";
import {
  Lightbulb, AlertOctagon, AlertTriangle, CheckCircle2,
  Loader2, Target, Clock, Zap, TrendingUp, TrendingDown, Trophy,
  RefreshCw,
} from "lucide-react";

const PRIORITE = {
  haute:   { bg: "#FEF0F0", border: "#F5AAAA", color: "#8B1A1A", label: "Priorité haute",   Icon: AlertOctagon },
  moyenne: { bg: "#FFFBEB", border: "#FDE68A", color: "#92400E", label: "Priorité moyenne", Icon: AlertTriangle },
  normale: { bg: "#E8F8EF", border: "#7DD4A6", color: "#1A6635", label: "Normale",          Icon: CheckCircle2 },
};

const IMPACT_COLOR = { "Élevé": CI.red, "Moyen": CI.orange, "Faible": CI.green };
const EFFORT_COLOR = { "Élevé": CI.red, "Moyen": CI.orange, "Faible": CI.green };

function NpsGauge({ nps }) {
  const pct     = ((nps + 100) / 200) * 100;
  const color   = nps >= 30 ? CI.green : nps >= 0 ? CI.orange : CI.red;
  const label   = nps >= 50 ? "Excellent" : nps >= 30 ? "Bon" : nps >= 0 ? "Passable" : nps >= -20 ? "Faible" : "Critique";
  const LabelIcon = nps >= 30 ? Trophy : nps >= 0 ? TrendingUp : TrendingDown;

  return (
    <div style={{ textAlign: "center" }}>
      <div style={{ fontSize: 11, fontWeight: 800, letterSpacing: "1.2px", textTransform: "uppercase", color: CI.muted, marginBottom: 8 }}>
        Net Promoter Score (NPS)
      </div>
      <div style={{ fontSize: 58, fontWeight: 900, color, lineHeight: 1 }}>
        {nps > 0 ? "+" : ""}{nps}
      </div>
      <div style={{ margin: "12px auto 8px", height: 8, background: "#EDE0C8", borderRadius: 99, overflow: "hidden", maxWidth: 220 }}>
        <div style={{ width: `${pct}%`, height: "100%", borderRadius: 99, background: `linear-gradient(90deg,${CI.red},${CI.orange},${CI.green})`, transition: "width .8s" }} />
      </div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 6, fontWeight: 800, color, fontSize: 14 }}>
        <LabelIcon size={15} /> {label}
      </div>
      <div style={{ fontSize: 11, color: CI.muted, marginTop: 6 }}>
        Promoteurs − Détracteurs × 100
      </div>
    </div>
  );
}

function ScoreBar({ label, value, max = 100, color }) {
  return (
    <div style={{ marginBottom: 10 }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, fontWeight: 700, marginBottom: 4 }}>
        <span style={{ color: CI.text }}>{label}</span>
        <span style={{ color }}>{value.toFixed(1)} %</span>
      </div>
      <div style={{ height: 7, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
        <div style={{ width: `${Math.min(value / max * 100, 100)}%`, height: "100%", background: color, borderRadius: 99, transition: "width .6s" }} />
      </div>
    </div>
  );
}

function RecoCard({ reco, idx }) {
  const cfg = PRIORITE[reco.priorite] || PRIORITE.normale;
  return (
    <div style={{
      background: cfg.bg, border: `1.5px solid ${cfg.border}`,
      borderLeft: `4px solid ${cfg.color}`,
      borderRadius: 14, padding: "16px 20px",
      animation: `fadeUp .3s cubic-bezier(.22,1,.36,1) ${idx * 0.06}s both`,
    }}>
      <div style={{ display: "flex", alignItems: "flex-start", gap: 12 }}>
        <cfg.Icon size={18} color={cfg.color} style={{ marginTop: 2, flexShrink: 0 }} />
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 8, marginBottom: 6 }}>
            <span style={{ fontWeight: 900, fontSize: 14, color: cfg.color }}>{reco.titre}</span>
            <span style={{ fontSize: 10, fontWeight: 700, background: "rgba(255,255,255,.7)", border: `1px solid ${cfg.border}`, borderRadius: 99, padding: "2px 9px", color: cfg.color }}>
              {reco.categorie}
            </span>
          </div>
          <p style={{ fontSize: 13, color: CI.text, lineHeight: 1.65, marginBottom: 12 }}>{reco.description}</p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 11, fontWeight: 700, color: IMPACT_COLOR[reco.impact] || CI.muted, background: "rgba(255,255,255,.6)", border: `1px solid ${cfg.border}`, borderRadius: 8, padding: "3px 10px" }}>
              <Target size={11} /> Impact : {reco.impact}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 11, fontWeight: 700, color: EFFORT_COLOR[reco.effort] || CI.muted, background: "rgba(255,255,255,.6)", border: `1px solid ${cfg.border}`, borderRadius: 8, padding: "3px 10px" }}>
              <Zap size={11} /> Effort : {reco.effort}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 11, fontWeight: 700, color: CI.muted, background: "rgba(255,255,255,.6)", border: `1px solid ${cfg.border}`, borderRadius: 8, padding: "3px 10px" }}>
              <Clock size={11} /> Délai : {reco.delai}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function Recommandations() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  const charger = () => {
    setLoading(true); setError(null);
    getRecommandations()
      .then(r => setData(r.data))
      .catch(() => setError("Impossible de charger les recommandations."))
      .finally(() => setLoading(false));
  };

  useEffect(() => { charger(); }, []);

  if (loading) return (
    <div className="page-content" style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: 320 }}>
      <div style={{ textAlign: "center", color: CI.muted }}>
        <Loader2 size={40} style={{ margin: "0 auto 12px", display: "block", animation: "spin .7s linear infinite" }} />
        <div style={{ fontWeight: 700 }}>Analyse en cours…</div>
      </div>
    </div>
  );

  if (error) return (
    <div className="page-content">
      <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20, color: "#8B1A1A" }}>
        <div style={{ fontWeight: 800, marginBottom: 8, display: "flex", alignItems: "center", gap: 8 }}>
          <AlertOctagon size={18} /> {error}
        </div>
        <button onClick={charger} className="btn-primary" style={{ marginTop: 8 }}>Réessayer</button>
      </div>
    </div>
  );

  const { recommandations = [], contexte = {} } = data || {};
  const hautes  = recommandations.filter(r => r.priorite === "haute");
  const moyennes = recommandations.filter(r => r.priorite === "moyenne");
  const normales = recommandations.filter(r => r.priorite === "normale");

  const satColor = contexte.satisfaction >= 70 ? CI.green : contexte.satisfaction >= 50 ? CI.orange : CI.red;
  const npsColor = contexte.nps >= 30 ? CI.green : contexte.nps >= 0 ? CI.orange : CI.red;

  return (
    <div className="page-content">
      {/* En-tête */}
      <div className="page-header" style={{ marginBottom: 24, display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
            <div style={{ background: "linear-gradient(135deg,#7C3AED,#A855F7)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
              <Lightbulb size={13} /> Intelligence artificielle
            </div>
          </div>
          <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Recommandations IA</h1>
          <p style={{ color: CI.muted, fontSize: 13 }}>Actions prioritaires générées automatiquement · Basées sur vos données réelles</p>
        </div>
        <button onClick={charger} style={{ display: "flex", alignItems: "center", gap: 7, background: "none", border: `1.5px solid ${CI.border}`, borderRadius: 10, padding: "8px 16px", fontSize: 12, fontWeight: 700, color: CI.muted, cursor: "pointer" }}
          onMouseEnter={e => { e.currentTarget.style.borderColor = CI.orange; e.currentTarget.style.color = CI.orange; }}
          onMouseLeave={e => { e.currentTarget.style.borderColor = CI.border; e.currentTarget.style.color = CI.muted; }}>
          <RefreshCw size={13} /> Recalculer
        </button>
      </div>

      {/* Contexte chiffré */}
      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginBottom: 24 }}>
        {/* NPS */}
        <div className="card" style={{ flex: "1 1 200px", textAlign: "center" }}>
          <NpsGauge nps={contexte.nps ?? 0} />
        </div>

        {/* Score satisfaction + répartition */}
        <div className="card" style={{ flex: "1 1 220px" }}>
          <SectionTitle>Indicateurs clés</SectionTitle>
          <div style={{ marginTop: 14 }}>
            <ScoreBar label="Satisfaction globale" value={contexte.satisfaction ?? 0} color={satColor} />
            <ScoreBar label="Promoteurs (positifs)"  value={contexte.pct_positifs ?? 0} color={CI.green} />
            <ScoreBar label="Détracteurs (négatifs)" value={contexte.pct_negatifs ?? 0} color={CI.red} />
          </div>
          <div style={{ marginTop: 12, fontSize: 11, color: CI.muted }}>
            Basé sur {contexte.total ?? 0} avis analysés
          </div>
        </div>

        {/* Résumé */}
        <div className="card" style={{ flex: "1 1 200px", background: "#F3EEFF", borderColor: "#C4B5FD" }}>
          <SectionTitle>Plan d'action</SectionTitle>
          <div style={{ marginTop: 14, display: "flex", flexDirection: "column", gap: 10 }}>
            {hautes.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 10, background: "#FEF0F0", border: "1px solid #F5AAAA", borderRadius: 10, padding: "10px 14px" }}>
                <AlertOctagon size={16} color="#8B1A1A" />
                <div>
                  <div style={{ fontWeight: 800, fontSize: 13, color: "#8B1A1A" }}>{hautes.length} action{hautes.length > 1 ? "s" : ""} urgente{hautes.length > 1 ? "s" : ""}</div>
                  <div style={{ fontSize: 11, color: CI.muted }}>À traiter immédiatement</div>
                </div>
              </div>
            )}
            {moyennes.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 10, background: "#FFFBEB", border: "1px solid #FDE68A", borderRadius: 10, padding: "10px 14px" }}>
                <AlertTriangle size={16} color="#92400E" />
                <div>
                  <div style={{ fontWeight: 800, fontSize: 13, color: "#92400E" }}>{moyennes.length} action{moyennes.length > 1 ? "s" : ""} importante{moyennes.length > 1 ? "s" : ""}</div>
                  <div style={{ fontSize: 11, color: CI.muted }}>Dans les 30 prochains jours</div>
                </div>
              </div>
            )}
            {normales.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 10, background: "#E8F8EF", border: "1px solid #7DD4A6", borderRadius: 10, padding: "10px 14px" }}>
                <CheckCircle2 size={16} color="#1A6635" />
                <div>
                  <div style={{ fontWeight: 800, fontSize: 13, color: "#1A6635" }}>{normales.length} optimisation{normales.length > 1 ? "s" : ""}</div>
                  <div style={{ fontSize: 11, color: CI.muted }}>Pour aller encore plus loin</div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Actions urgentes */}
      {hautes.length > 0 && (
        <div style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
            <AlertOctagon size={16} color="#8B1A1A" />
            <h2 style={{ color: "#8B1A1A", margin: 0 }}>Actions urgentes</h2>
            <span style={{ background: "#8B1A1A", color: "#fff", borderRadius: 99, padding: "1px 10px", fontSize: 11, fontWeight: 800 }}>{hautes.length}</span>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {hautes.map((r, i) => <RecoCard key={i} reco={r} idx={i} />)}
          </div>
        </div>
      )}

      {/* Actions importantes */}
      {moyennes.length > 0 && (
        <div style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
            <AlertTriangle size={16} color="#92400E" />
            <h2 style={{ color: "#92400E", margin: 0 }}>Actions importantes</h2>
            <span style={{ background: "#F59E0B", color: "#fff", borderRadius: 99, padding: "1px 10px", fontSize: 11, fontWeight: 800 }}>{moyennes.length}</span>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {moyennes.map((r, i) => <RecoCard key={i} reco={r} idx={i} />)}
          </div>
        </div>
      )}

      {/* Optimisations */}
      {normales.length > 0 && (
        <div style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
            <CheckCircle2 size={16} color="#1A6635" />
            <h2 style={{ color: "#1A6635", margin: 0 }}>Optimisations</h2>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {normales.map((r, i) => <RecoCard key={i} reco={r} idx={i} />)}
          </div>
        </div>
      )}

      {recommandations.length === 0 && (
        <div style={{ textAlign: "center", padding: 60, color: CI.muted }}>
          <Lightbulb size={40} style={{ margin: "0 auto 12px", display: "block", opacity: .4 }} />
          <div style={{ fontWeight: 700, fontSize: 15 }}>Aucune recommandation générée</div>
          <div style={{ fontSize: 13, marginTop: 4 }}>Analysez d'abord des avis clients pour obtenir des recommandations personnalisées.</div>
        </div>
      )}
    </div>
  );
}
