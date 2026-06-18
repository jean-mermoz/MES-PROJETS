import { useEffect, useState } from "react";
import { getStatParProduit, getStatParRegion, getStatCroise } from "../api";
import SectionTitle from "../components/SectionTitle";
import KpiCard from "../components/KpiCard";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { CI } from "../theme";
import { Package, MapPin, BarChart3, Trophy, Inbox, Loader2, AlertTriangle, Grid3x3 } from "lucide-react";

function Tableau({ data, cleNom }) {
  if (!data || data.length === 0)
    return (
      <div style={{ padding: "40px 20px", textAlign: "center", color: CI.muted }}>
        <Inbox size={40} color={CI.muted} style={{ margin: "0 auto 10px", display: "block", opacity: .5 }} />
        <div style={{ fontWeight: 700 }}>Aucune donnée disponible</div>
        <div style={{ fontSize: 12, marginTop: 6 }}>
          Importez un CSV avec une colonne « {cleNom === "produit" ? "produit" : "region"} » pour alimenter cette vue.
        </div>
      </div>
    );

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
        <thead>
          <tr style={{ background: CI.bg }}>
            {[cleNom === "produit" ? "Produit" : "Région", "Total", "Positifs", "Négatifs", "Neutres", "Satisfaction"].map(h => (
              <th key={h} style={{ padding: "10px 16px", textAlign: "left", fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted }}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, i) => {
            const sat = row.satisfaction;
            const satColor = sat >= 70 ? CI.green : sat >= 50 ? CI.orange : CI.red;
            return (
              <tr key={i} className="tr-hover" style={{ borderTop: `1px solid ${CI.border}` }}>
                <td style={{ padding: "10px 16px", fontWeight: 700, color: CI.text }}>
                  {cleNom === "produit"
                    ? <Package size={14} style={{ display: "inline", verticalAlign: "middle", marginRight: 5 }} />
                    : <MapPin   size={14} style={{ display: "inline", verticalAlign: "middle", marginRight: 5 }} />}
                  {row[cleNom]}
                </td>
                <td style={{ padding: "10px 16px", fontWeight: 800, color: CI.orange }}>{row.total}</td>
                <td style={{ padding: "10px 16px", color: CI.green,   fontWeight: 600 }}>{row.positifs}</td>
                <td style={{ padding: "10px 16px", color: CI.red,     fontWeight: 600 }}>{row.negatifs}</td>
                <td style={{ padding: "10px 16px", color: CI.orange2, fontWeight: 600 }}>{row.neutres}</td>
                <td style={{ padding: "10px 16px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div style={{ flex: 1, height: 7, background: "#EDE0C8", borderRadius: 99, overflow: "hidden", minWidth: 60 }}>
                      <div style={{ width: `${sat}%`, height: "100%", background: satColor, borderRadius: 99 }} />
                    </div>
                    <span style={{ fontWeight: 800, color: satColor, fontSize: 13, minWidth: 42 }}>{sat.toFixed(1)}%</span>
                  </div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function Graphique({ data, cleNom }) {
  if (!data || data.length === 0) return null;
  const top10 = data.slice(0, 10);
  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={top10} margin={{ top: 10, right: 10, left: 0, bottom: 40 }}>
        <XAxis dataKey={cleNom} tick={{ fontSize: 11, fill: CI.muted }} angle={-30} textAnchor="end" interval={0} />
        <YAxis tick={{ fontSize: 11, fill: CI.muted }} />
        <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} />
        <Bar dataKey="positifs" name="Positifs" stackId="a" fill={CI.green} />
        <Bar dataKey="negatifs" name="Négatifs" stackId="a" fill={CI.red} />
        <Bar dataKey="neutres"  name="Neutres"  stackId="a" fill={CI.orange2} radius={[4,4,0,0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

function TableauCroise({ croise, produits, regions }) {
  if (!croise || croise.length === 0)
    return (
      <div style={{ padding: "40px 20px", textAlign: "center", color: CI.muted }}>
        <Inbox size={40} color={CI.muted} style={{ margin: "0 auto 10px", display: "block", opacity: .5 }} />
        <div style={{ fontWeight: 700 }}>Aucune donnée croisée</div>
        <div style={{ fontSize: 12, marginTop: 6 }}>
          Importez un CSV avec les colonnes <code>produit</code> <em>et</em> <code>region</code>.
        </div>
      </div>
    );

  // Index pivot: croise[produit][region] = satisfaction
  const pivot = {};
  for (const row of croise) {
    if (!pivot[row.produit]) pivot[row.produit] = {};
    pivot[row.produit][row.region] = row;
  }

  const satColor = (v) => v === null ? "transparent" : v >= 70 ? CI.green : v >= 50 ? CI.orange : CI.red;
  const satBg    = (v) => v === null ? CI.bg : v >= 70 ? "rgba(26,102,53,.08)" : v >= 50 ? "rgba(232,114,10,.08)" : "rgba(139,26,26,.08)";

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
        <thead>
          <tr style={{ background: CI.bg }}>
            <th style={{ padding: "10px 14px", textAlign: "left", fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, whiteSpace: "nowrap" }}>
              Produit \ Région
            </th>
            {regions.map(r => (
              <th key={r} style={{ padding: "10px 10px", fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: ".8px", color: CI.muted, textAlign: "center", whiteSpace: "nowrap" }}>
                <MapPin size={10} style={{ display: "inline", verticalAlign: "middle", marginRight: 2 }} />
                {r}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {produits.map((p, i) => (
            <tr key={p} style={{ borderTop: `1px solid ${CI.border}` }}>
              <td style={{ padding: "10px 14px", fontWeight: 700, color: CI.text, whiteSpace: "nowrap" }}>
                <Package size={12} style={{ display: "inline", verticalAlign: "middle", marginRight: 4 }} />
                {p}
              </td>
              {regions.map(r => {
                const cell = pivot[p]?.[r];
                const sat  = cell ? cell.satisfaction : null;
                return (
                  <td key={r} style={{ padding: "8px 10px", textAlign: "center", background: satBg(sat) }}>
                    {sat !== null ? (
                      <div>
                        <div style={{ fontWeight: 800, fontSize: 13, color: satColor(sat) }}>{sat.toFixed(0)}%</div>
                        <div style={{ fontSize: 10, color: CI.muted }}>{cell.total} avis</div>
                      </div>
                    ) : (
                      <span style={{ color: CI.border, fontSize: 18 }}>—</span>
                    )}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function AnalyseProduitRegion() {
  const [onglet,   setOnglet]   = useState("produit");
  const [produits, setProduits] = useState(null);
  const [regions,  setRegions]  = useState(null);
  const [croise,   setCroise]   = useState(null);
  const [croiseP,  setCroiseP]  = useState([]);
  const [croiseR,  setCroiseR]  = useState([]);
  const [loading,  setLoading]  = useState(true);
  const [error,    setError]    = useState(null);

  useEffect(() => {
    setLoading(true);
    Promise.all([getStatParProduit(), getStatParRegion(), getStatCroise()])
      .then(([p, r, c]) => {
        setProduits(p.data.par_produit || []);
        setRegions(r.data.par_region   || []);
        setCroise(c.data.croise        || []);
        setCroiseP(c.data.produits     || []);
        setCroiseR(c.data.regions      || []);
      })
      .catch(() => setError("Impossible de charger les données."))
      .finally(() => setLoading(false));
  }, []);

  const data  = onglet === "produit" ? produits : onglet === "region" ? regions : null;
  const total = data?.reduce((s, r) => s + r.total, 0) || croise?.reduce((s, r) => s + r.total, 0) || 0;
  const meilleuresSat = data?.filter(r => r.total >= 2).sort((a, b) => b.satisfaction - a.satisfaction)[0];

  const ONGLETS = [
    { key: "produit", icon: Package,  label: "Par produit" },
    { key: "region",  icon: MapPin,   label: "Par région"  },
    { key: "croise",  icon: Grid3x3,  label: "Croisé P×R"  },
  ];

  return (
    <div className="page-content">
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
          <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
            <Package size={13} /> Analyse segmentée
          </div>
        </div>
        <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Produit & Région</h1>
        <p style={{ color: CI.muted, fontSize: 13 }}>Breakdown de la satisfaction par produit, région et analyse croisée</p>
      </div>

      {/* Onglets */}
      <div style={{ display: "flex", gap: 8, marginBottom: 24, flexWrap: "wrap" }}>
        {ONGLETS.map(t => (
          <button key={t.key} onClick={() => setOnglet(t.key)} style={{
            padding: "10px 22px", borderRadius: 12, fontWeight: 700, fontSize: 13,
            border: `2px solid ${onglet === t.key ? CI.orange : CI.border}`,
            background: onglet === t.key ? "linear-gradient(135deg,#E8720A,#F89B30)" : CI.card,
            color: onglet === t.key ? "#fff" : CI.text,
            cursor: "pointer", transition: "all .2s",
            boxShadow: onglet === t.key ? "0 4px 14px rgba(232,114,10,.3)" : "none",
            display: "inline-flex", alignItems: "center", gap: 7,
          }}>
            <t.icon size={15} /> {t.label}
          </button>
        ))}
      </div>

      {loading && (
        <div style={{ textAlign: "center", padding: 40, color: CI.muted }}>
          <Loader2 size={36} color={CI.muted} style={{ margin: "0 auto 10px", display: "block", animation: "spin .7s linear infinite" }} />
          <div style={{ fontWeight: 700 }}>Chargement…</div>
        </div>
      )}

      {error && (
        <div style={{ color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 20, fontSize: 13 }}>
          <span style={{ display: "flex", alignItems: "center", gap: 8 }}><AlertTriangle size={16} /> {error}</span>
        </div>
      )}

      {!loading && !error && (
        <>
          {/* KPIs */}
          <div className="kpi-row" style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 24 }}>
            {onglet !== "croise" ? (
              <>
                <KpiCard icon={onglet === "produit" ? Package : MapPin}
                  value={data?.length || 0}
                  label={onglet === "produit" ? "Produits distincts" : "Régions distinctes"}
                  color={CI.orange} />
                <KpiCard icon={BarChart3} value={total} label="Avis segmentés" color="#7C3AED" />
                {meilleuresSat && (
                  <KpiCard icon={Trophy}
                    value={`${meilleuresSat.satisfaction.toFixed(1)}%`}
                    label={`Meilleur(e) : ${meilleuresSat[onglet]}`}
                    color={CI.green} />
                )}
              </>
            ) : (
              <>
                <KpiCard icon={Package}  value={croiseP.length} label="Produits"    color={CI.orange} />
                <KpiCard icon={MapPin}   value={croiseR.length} label="Régions"     color="#7C3AED"   />
                <KpiCard icon={BarChart3} value={total}         label="Avis croisés" color={CI.green}  />
              </>
            )}
          </div>

          {/* Graphique (produit ou region seulement) */}
          {onglet !== "croise" && data && data.length > 0 && (
            <div className="card" style={{ marginBottom: 20 }}>
              <SectionTitle>
                {onglet === "produit" ? "Sentiments par produit (top 10)" : "Sentiments par région (top 10)"}
              </SectionTitle>
              <Graphique data={data} cleNom={onglet} />
            </div>
          )}

          {/* Tableau principal */}
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div style={{ padding: "16px 20px 12px", borderBottom: `1px solid ${CI.border}` }}>
              <SectionTitle>
                {onglet === "produit" ? "Détail par produit"
                  : onglet === "region" ? "Détail par région"
                  : "Satisfaction croisée Produit × Région"}
              </SectionTitle>
              {onglet === "croise" && (
                <p style={{ fontSize: 12, color: CI.muted, marginTop: 4 }}>
                  Chaque cellule = taux de satisfaction. <span style={{ color: CI.green, fontWeight: 700 }}>Vert ≥ 70%</span> · <span style={{ color: CI.orange, fontWeight: 700 }}>Orange 50-70%</span> · <span style={{ color: CI.red, fontWeight: 700 }}>Rouge &lt; 50%</span>
                </p>
              )}
            </div>
            {onglet === "croise"
              ? <TableauCroise croise={croise} produits={croiseP} regions={croiseR} />
              : <Tableau data={data} cleNom={onglet} />
            }
          </div>

          {/* Conseil si vide */}
          {onglet !== "croise" && (!data || data.length === 0) && (
            <div style={{ marginTop: 20, padding: 16, background: `${CI.orange}10`, border: `1px solid ${CI.orange}30`, borderRadius: 12, fontSize: 13, color: CI.text }}>
              💡 <strong>Comment alimenter cette vue ?</strong> Importez un CSV dans <em>Analyse CSV</em> avec une colonne nommée
              {onglet === "produit"
                ? <> <code>produit</code>, <code>product</code> ou <code>article</code></>
                : <> <code>region</code>, <code>ville</code> ou <code>pays</code></>}.
            </div>
          )}

          {onglet === "croise" && croise && croise.length === 0 && (
            <div style={{ marginTop: 20, padding: 16, background: `${CI.orange}10`, border: `1px solid ${CI.orange}30`, borderRadius: 12, fontSize: 13, color: CI.text }}>
              💡 <strong>Comment alimenter cette vue ?</strong> Importez un CSV avec <em>à la fois</em> les colonnes <code>produit</code> et <code>region</code>.
            </div>
          )}
        </>
      )}
    </div>
  );
}
