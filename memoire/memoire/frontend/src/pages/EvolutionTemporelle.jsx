import { useEffect, useState, useCallback } from "react";
import { getEvolutionFiltre } from "../api";
import KpiCard from "../components/KpiCard";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, AreaChart, Area, BarChart, Bar,
} from "recharts";
import { CI } from "../theme";
import {
  Calendar, Target, TrendingUp, TrendingDown, FileText,
  Activity, Map, Table2, GitCompare, Filter,
} from "lucide-react";

// ── Helpers ────────────────────────────────────────────────────────────────────
const moisCourant = () => new Date().toISOString().slice(0, 7);
const moisMoins   = (n) => {
  const d = new Date();
  d.setMonth(d.getMonth() - n);
  return d.toISOString().slice(0, 7);
};

// ── Composant principal ────────────────────────────────────────────────────────
export default function EvolutionTemporelle() {
  const [data, setData]         = useState(null);
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState(null);
  const [vue, setVue]           = useState("ligne");

  // Filtres période
  const [debut, setDebut]       = useState(moisMoins(11));
  const [fin, setFin]           = useState(moisCourant());
  const [filtrActif, setFiltrActif] = useState(false);

  // Mode comparaison avant/après
  const [modeComp, setModeComp] = useState(false);
  const [debutA, setDebutA]     = useState(moisMoins(11));
  const [finA, setFinA]         = useState(moisMoins(6));
  const [debutB, setDebutB]     = useState(moisMoins(5));
  const [finB, setFinB]         = useState(moisCourant());
  const [compA, setCompA]       = useState(null);
  const [compB, setCompB]       = useState(null);
  const [compLoading, setCompLoading] = useState(false);
  const [dateErreur, setDateErreur] = useState(null);

  const charger = useCallback((d, f) => {
    setLoading(true);
    getEvolutionFiltre(d || null, f || null)
      .then(r => setData(r.data))
      .catch(() => setError("Impossible de récupérer l'évolution. Vérifiez que l'API tourne sur :8004"))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { charger(null, null); }, [charger]);

  const appliquerFiltre = () => {
    if (fin < debut) { setDateErreur("La date de fin doit être après la date de début."); return; }
    setDateErreur(null);
    setFiltrActif(true);
    charger(debut, fin);
  };

  const reinitialiser = () => {
    setFiltrActif(false);
    setDebut(moisMoins(11));
    setFin(moisCourant());
    charger(null, null);
  };

  const lancerComparaison = async () => {
    if (finA < debutA) { setDateErreur("Période A : la date de fin doit être après le début."); return; }
    if (finB < debutB) { setDateErreur("Période B : la date de fin doit être après le début."); return; }
    setDateErreur(null);
    setCompLoading(true);
    try {
      const [rA, rB] = await Promise.all([
        getEvolutionFiltre(debutA, finA),
        getEvolutionFiltre(debutB, finB),
      ]);
      const agg = (evo) => evo.reduce(
        (acc, m) => ({
          total:    acc.total    + m.total,
          positifs: acc.positifs + m.positifs,
          negatifs: acc.negatifs + m.negatifs,
          neutres:  acc.neutres  + m.neutres,
        }),
        { total: 0, positifs: 0, negatifs: 0, neutres: 0 }
      );
      const aA = agg(rA.data.evolution || []);
      const aB = agg(rB.data.evolution || []);
      setCompA({ ...aA, satisfaction: aA.total ? (aA.positifs / aA.total * 100).toFixed(1) : 0, periode: `${debutA} → ${finA}`, mois: (rA.data.evolution || []).length });
      setCompB({ ...aB, satisfaction: aB.total ? (aB.positifs / aB.total * 100).toFixed(1) : 0, periode: `${debutB} → ${finB}`, mois: (rB.data.evolution || []).length });
    } catch { /* silencieux */ }
    finally { setCompLoading(false); }
  };

  if (loading) return <p style={{ padding: 32, color: CI.muted }}>Chargement…</p>;
  if (error)   return <div style={{ padding: 32, color: CI.red, background: "#FFF5F5", borderRadius: 12, margin: 24 }}>{error}</div>;

  const evolution = data?.evolution || [];

  if (evolution.length === 0 && !filtrActif) {
    return (
      <div style={{ padding: 32 }}>
        <PageHeader badge="Suivi dans le temps" title="Évolution Temporelle des Sentiments" subtitle="Filtrez par période ou comparez deux phases" />
        <FiltreSection
          debut={debut} setDebut={setDebut} fin={fin} setFin={setFin}
          filtrActif={filtrActif} onAppliquer={appliquerFiltre} onReset={reinitialiser}
        />
        {dateErreur && (
          <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 10, padding: "10px 16px", marginBottom: 16, fontSize: 13, color: "#8B1A1A", fontWeight: 600 }}>
            {dateErreur}
          </div>
        )}
        <div style={{
          marginTop: 24, background: `${CI.orange}10`, border: `1.5px solid ${CI.orange}40`,
          borderRadius: 16, padding: 32, textAlign: "center",
        }}>
          <Activity size={40} color={CI.orange} style={{ margin: "0 auto 12px", display: "block" }} />
          <div style={{ fontSize: 16, fontWeight: 700, color: CI.text, marginBottom: 8 }}>
            Aucune donnée d'évolution disponible
          </div>
          <div style={{ fontSize: 13, color: CI.muted, maxWidth: 480, margin: "0 auto" }}>
            Effectuez des analyses via les autres pages. Les données s'accumuleront en base et apparaîtront ici.
          </div>
        </div>
      </div>
    );
  }

  const dernier  = evolution[evolution.length - 1] || { satisfaction: 0, mois: "—" };
  const premier  = evolution[0] || { satisfaction: 0, mois: "—" };
  const tendance = dernier.satisfaction - premier.satisfaction;

  return (
    <div style={{ padding: 32 }}>
      <PageHeader
        badge="Suivi dans le temps"
        title="Évolution Temporelle des Sentiments"
        subtitle={`${evolution.length} période${evolution.length > 1 ? "s" : ""}${filtrActif ? " · filtrées" : " · données réelles"}`}
      />

      {/* Filtrage par période */}
      <FiltreSection
        debut={debut} setDebut={setDebut} fin={fin} setFin={setFin}
        filtrActif={filtrActif} onAppliquer={appliquerFiltre} onReset={reinitialiser}
      />
      {dateErreur && (
        <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 10, padding: "10px 16px", marginBottom: 16, fontSize: 13, color: "#8B1A1A", fontWeight: 600 }}>
          {dateErreur}
        </div>
      )}

      {/* KPIs */}
      {evolution.length > 0 && (
        <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginBottom: 28 }}>
          <KpiCard icon={Calendar}   value={evolution.length}  label="Périodes analysées" sublabel={filtrActif ? "Filtrées" : "Données réelles"} color={CI.orange} />
          <KpiCard icon={Target}     value={`${dernier.satisfaction.toFixed(1)}%`} label="Satisfaction actuelle" sublabel={dernier.mois}
            color={dernier.satisfaction >= 70 ? CI.green : dernier.satisfaction >= 50 ? CI.orange : CI.red} />
          <KpiCard
            icon={tendance >= 0 ? TrendingUp : TrendingDown}
            value={`${tendance >= 0 ? "+" : ""}${tendance.toFixed(1)}%`}
            label="Tendance sur la période"
            sublabel={`${premier.mois} → ${dernier.mois}`}
            color={tendance >= 0 ? CI.green : CI.red}
          />
          <KpiCard icon={FileText}   value={evolution.reduce((s, d) => s + d.total, 0).toLocaleString()} label="Total avis (période)" sublabel="Cumulé" color="#7C3AED" />
        </div>
      )}

      {/* Bouton comparaison */}
      <button onClick={() => setModeComp(m => !m)} style={{
        display: "inline-flex", alignItems: "center", gap: 8, marginBottom: 20,
        padding: "9px 18px", borderRadius: 10, fontWeight: 700, fontSize: 13,
        background: modeComp ? CI.orange : CI.bg,
        color: modeComp ? "#fff" : CI.text,
        border: `1.5px solid ${modeComp ? CI.orange : CI.border}`,
        cursor: "pointer",
      }}>
        <GitCompare size={15} />
        {modeComp ? "Masquer la comparaison" : "Comparer deux périodes (avant/après)"}
      </button>

      {/* Mode comparaison avant/après */}
      {modeComp && (
        <ComparaisonSection
          debutA={debutA} setDebutA={setDebutA} finA={finA} setFinA={setFinA}
          debutB={debutB} setDebutB={setDebutB} finB={finB} setFinB={setFinB}
          compA={compA} compB={compB}
          loading={compLoading} onLancer={lancerComparaison}
        />
      )}

      {/* Graphiques */}
      {evolution.length > 0 && (
        <>
          <div style={{ display: "flex", gap: 4, marginBottom: 20 }}>
            {[["ligne", TrendingUp, "Courbes"], ["aire", Map, "Aires"], ["table", Table2, "Tableau"]].map(([id, Icon, lbl]) => (
              <button key={id} onClick={() => setVue(id)} style={{
                padding: "8px 18px", borderRadius: 10, border: "none", cursor: "pointer", fontSize: 13, fontWeight: 600,
                background: vue === id ? CI.orange : CI.bg, color: vue === id ? "#fff" : CI.text,
                display: "inline-flex", alignItems: "center", gap: 6,
              }}><Icon size={14} /> {lbl}</button>
            ))}
          </div>

          {vue === "ligne" && (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 18, padding: 24 }}>
              <SectionTitle>Évolution des sentiments par mois</SectionTitle>
              <ResponsiveContainer width="100%" height={320}>
                <LineChart data={evolution}>
                  <CartesianGrid strokeDasharray="3 3" stroke={CI.border} />
                  <XAxis dataKey="mois" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v, n) => [v, n]} />
                  <Legend />
                  <Line type="monotone" dataKey="positifs" name="Positifs" stroke={CI.green}  strokeWidth={2.5} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="negatifs" name="Négatifs" stroke={CI.red}    strokeWidth={2.5} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="neutres"  name="Neutres"  stroke={CI.orange} strokeWidth={2}   dot={{ r: 3 }} strokeDasharray="4 3" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {vue === "aire" && (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 18, padding: 24 }}>
              <SectionTitle>Score de satisfaction mensuel (%)</SectionTitle>
              <ResponsiveContainer width="100%" height={320}>
                <AreaChart data={evolution}>
                  <defs>
                    <linearGradient id="gradSat" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%"  stopColor={CI.green} stopOpacity={0.3} />
                      <stop offset="95%" stopColor={CI.green} stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke={CI.border} />
                  <XAxis dataKey="mois" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                  <Tooltip formatter={v => [`${v}%`, "Satisfaction"]} />
                  <Area type="monotone" dataKey="satisfaction" name="Satisfaction" stroke={CI.green} fill="url(#gradSat)" strokeWidth={2.5} dot={{ r: 4 }} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}

          {vue === "table" && (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, overflow: "hidden" }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                <thead>
                  <tr style={{ background: CI.bg }}>
                    {["Période", "Total", "Positifs", "Négatifs", "Neutres", "Satisfaction", "Tendance"].map(h => (
                      <th key={h} style={{ padding: "12px 16px", textAlign: "left", color: CI.muted, fontSize: 11, textTransform: "uppercase" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {evolution.map((d, i) => {
                    const prev   = i > 0 ? evolution[i - 1] : null;
                    const delta  = prev ? d.satisfaction - prev.satisfaction : null;
                    return (
                      <tr key={i} style={{ borderTop: `1px solid ${CI.border}` }}>
                        <td style={{ padding: "10px 16px", fontWeight: 700, color: CI.text }}>{d.mois}</td>
                        <td style={{ padding: "10px 16px", color: CI.text }}>{d.total}</td>
                        <td style={{ padding: "10px 16px", color: CI.green, fontWeight: 600 }}>{d.positifs}</td>
                        <td style={{ padding: "10px 16px", color: CI.red, fontWeight: 600 }}>{d.negatifs}</td>
                        <td style={{ padding: "10px 16px", color: CI.orange }}>{d.neutres}</td>
                        <td style={{ padding: "10px 16px" }}>
                          <span style={{ fontWeight: 800, color: d.satisfaction >= 70 ? CI.green : d.satisfaction >= 50 ? CI.orange : CI.red }}>
                            {d.satisfaction.toFixed(1)}%
                          </span>
                        </td>
                        <td style={{ padding: "10px 16px" }}>
                          {delta !== null && (
                            <span style={{ fontWeight: 700, fontSize: 12, color: delta >= 0 ? CI.green : CI.red, display: "flex", alignItems: "center", gap: 3 }}>
                              {delta >= 0 ? <TrendingUp size={13} /> : <TrendingDown size={13} />}
                              {delta >= 0 ? "+" : ""}{delta.toFixed(1)}%
                            </span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}

// ── Sous-composant : filtre période ────────────────────────────────────────────
function FiltreSection({ debut, setDebut, fin, setFin, filtrActif, onAppliquer, onReset }) {
  return (
    <div style={{
      background: CI.card, border: `1.5px solid ${filtrActif ? CI.orange : CI.border}`,
      borderRadius: 14, padding: "14px 18px", marginBottom: 24,
      display: "flex", alignItems: "center", flexWrap: "wrap", gap: 14,
    }}>
      <div style={{ display: "flex", alignItems: "center", gap: 6, fontWeight: 800, fontSize: 13, color: CI.text }}>
        <Filter size={14} color={CI.orange} /> Filtrer par période
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <label style={{ fontSize: 11, color: CI.muted, fontWeight: 700 }}>De</label>
        <input type="month" value={debut} onChange={e => setDebut(e.target.value)}
          style={{ border: `1.5px solid ${CI.border}`, borderRadius: 8, padding: "5px 10px", fontSize: 12, background: CI.bg }} />
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <label style={{ fontSize: 11, color: CI.muted, fontWeight: 700 }}>À</label>
        <input type="month" value={fin} onChange={e => setFin(e.target.value)}
          style={{ border: `1.5px solid ${CI.border}`, borderRadius: 8, padding: "5px 10px", fontSize: 12, background: CI.bg }} />
      </div>
      <button onClick={onAppliquer} style={{
        background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff",
        border: "none", borderRadius: 8, padding: "7px 18px", fontWeight: 700, fontSize: 12, cursor: "pointer",
      }}>
        Appliquer
      </button>
      {filtrActif && (
        <button onClick={onReset} style={{
          background: CI.bg, color: CI.text, border: `1.5px solid ${CI.border}`,
          borderRadius: 8, padding: "6px 14px", fontWeight: 600, fontSize: 12, cursor: "pointer",
        }}>
          Réinitialiser
        </button>
      )}
      {filtrActif && (
        <span style={{ fontSize: 11, color: CI.orange, fontWeight: 700 }}>
          · Filtre actif : {debut} → {fin}
        </span>
      )}
    </div>
  );
}

// ── Sous-composant : comparaison deux périodes ─────────────────────────────────
function ComparaisonSection({ debutA, setDebutA, finA, setFinA, debutB, setDebutB, finB, setFinB, compA, compB, loading, onLancer }) {
  const diff = (a, b) => {
    if (!a || !b) return null;
    return (parseFloat(b) - parseFloat(a)).toFixed(1);
  };
  const satDiff = diff(compA?.satisfaction, compB?.satisfaction);

  return (
    <div style={{ background: CI.card, border: `1.5px solid ${CI.orange}40`, borderRadius: 14, padding: 20, marginBottom: 24 }}>
      <div style={{ fontWeight: 800, fontSize: 14, color: CI.text, marginBottom: 14, display: "flex", alignItems: "center", gap: 8 }}>
        <GitCompare size={16} color={CI.orange} /> Comparaison avant / après action corrective
      </div>

      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginBottom: 16 }}>
        {/* Période A */}
        <div style={{ flex: "1 1 220px", background: "#F0F9FF", border: "1.5px solid #BAE6FD", borderRadius: 12, padding: "12px 16px" }}>
          <div style={{ fontSize: 10, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: "#0369A1", marginBottom: 8 }}>
            Période A (avant)
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <input type="month" value={debutA} onChange={e => setDebutA(e.target.value)}
              style={{ border: "1.5px solid #BAE6FD", borderRadius: 8, padding: "5px 8px", fontSize: 12, background: "#fff" }} />
            <span style={{ fontSize: 11, color: "#0369A1" }}>→</span>
            <input type="month" value={finA} onChange={e => setFinA(e.target.value)}
              style={{ border: "1.5px solid #BAE6FD", borderRadius: 8, padding: "5px 8px", fontSize: 12, background: "#fff" }} />
          </div>
          {compA && <CompStats data={compA} color="#0369A1" />}
        </div>

        {/* Période B */}
        <div style={{ flex: "1 1 220px", background: "#F0FDF4", border: "1.5px solid #86EFAC", borderRadius: 12, padding: "12px 16px" }}>
          <div style={{ fontSize: 10, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: "#166534", marginBottom: 8 }}>
            Période B (après)
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <input type="month" value={debutB} onChange={e => setDebutB(e.target.value)}
              style={{ border: "1.5px solid #86EFAC", borderRadius: 8, padding: "5px 8px", fontSize: 12, background: "#fff" }} />
            <span style={{ fontSize: 11, color: "#166534" }}>→</span>
            <input type="month" value={finB} onChange={e => setFinB(e.target.value)}
              style={{ border: "1.5px solid #86EFAC", borderRadius: 8, padding: "5px 8px", fontSize: 12, background: "#fff" }} />
          </div>
          {compB && <CompStats data={compB} color="#166534" />}
        </div>

        {/* Résultat delta */}
        {compA && compB && satDiff !== null && (
          <div style={{ flex: "1 1 160px", background: parseFloat(satDiff) >= 0 ? "#E8F8EF" : "#FEF0F0", border: `1.5px solid ${parseFloat(satDiff) >= 0 ? "#7DD4A6" : "#F5AAAA"}`, borderRadius: 12, padding: "12px 16px", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontSize: 11, fontWeight: 700, color: CI.muted, marginBottom: 8 }}>Impact mesuré</div>
            <div style={{ fontSize: 36, fontWeight: 900, color: parseFloat(satDiff) >= 0 ? CI.green : CI.red }}>
              {parseFloat(satDiff) >= 0 ? "+" : ""}{satDiff}%
            </div>
            <div style={{ fontSize: 12, fontWeight: 700, color: CI.muted, marginTop: 4 }}>de satisfaction</div>
            <div style={{ marginTop: 8, fontSize: 11, color: CI.text, textAlign: "center" }}>
              {parseFloat(satDiff) >= 0
                ? "Action corrective efficace"
                : "Satisfaction en baisse sur la période B"}
            </div>
          </div>
        )}
      </div>

      <button onClick={onLancer} disabled={loading} style={{
        background: loading ? "#ccc" : "linear-gradient(135deg,#E8720A,#F89B30)",
        color: "#fff", border: "none", borderRadius: 9,
        padding: "9px 22px", fontWeight: 700, fontSize: 13, cursor: loading ? "not-allowed" : "pointer",
      }}>
        {loading ? "Comparaison…" : "Lancer la comparaison"}
      </button>
    </div>
  );
}

function CompStats({ data, color }) {
  return (
    <div style={{ marginTop: 12, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
      {[
        ["Total", data.total],
        ["Positifs", data.positifs],
        ["Négatifs", data.negatifs],
        ["Satisfaction", `${data.satisfaction}%`],
      ].map(([k, v]) => (
        <div key={k} style={{ background: "rgba(255,255,255,.7)", borderRadius: 8, padding: "5px 10px" }}>
          <div style={{ fontSize: 9, color: "#6B7280", textTransform: "uppercase", fontWeight: 700 }}>{k}</div>
          <div style={{ fontSize: 15, fontWeight: 900, color }}>{v}</div>
        </div>
      ))}
    </div>
  );
}
