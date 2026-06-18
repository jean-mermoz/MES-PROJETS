import { useState, useEffect } from "react";
import { scraperUrl, getModelesDispo } from "../api";
import SentimentBadge from "../components/SentimentBadge";
import KpiCard from "../components/KpiCard";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { CI } from "../theme";
import { ShoppingCart, Star, Smartphone, Globe, Share2, Link2, ThumbsUp, ThumbsDown, Minus, Target, Search, Loader2, CheckCircle2, Cpu, Sparkles, Brain } from "lucide-react";

const PLATEFORMES = [
  { icon: ShoppingCart, nom: "Amazon",         exemple: "https://www.amazon.fr/product-reviews/B08N5WRWNW/",        selector: "[data-hook='review-body']" },
  { icon: Star,         nom: "Google Reviews",  exemple: "https://www.google.com/maps/place/",                       selector: "" },
  { icon: Smartphone,   nom: "Jumia CI",        exemple: "https://www.jumia.ci/jumia-express-phones/?rating=1",      selector: ".stars-rating" },
  { icon: Globe,        nom: "Trustpilot",     exemple: "https://fr.trustpilot.com/review/example.com",             selector: "[data-service-review-text-typography]" },
  { icon: Share2,       nom: "Facebook",        exemple: "https://www.facebook.com/",                                selector: "" },
];

export default function AnalyseScraping() {
  const [url, setUrl]           = useState("");
  const [selector, setSelector] = useState("");
  const [limit, setLimit]       = useState(50);
  const [maxPages, setMaxPages] = useState(3);
  const [result, setResult]     = useState(null);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);
  const [filtre, setFiltre]     = useState("Tous");
  const [modele, setModele]     = useState("auto");
  const [bertDispo, setBertDispo] = useState(false);
  const [afroDispo, setAfroDispo] = useState(false);

  useEffect(() => {
    getModelesDispo()
      .then(r => { setBertDispo(r.data.bert); setAfroDispo(r.data.afro); })
      .catch(() => {});
  }, []);

  const lancer = async () => {
    if (!url.trim()) return;
    setLoading(true); setError(null); setResult(null); setFiltre("Tous");
    try {
      const payload = { url, limit, max_pages: maxPages, modele };
      if (selector.trim()) payload.selector = selector;
      const r = await scraperUrl(payload);
      setResult(r.data);
    } catch (e) {
      setError("Erreur : " + (e.response?.data?.detail || e.message));
    } finally { setLoading(false); }
  };

  const pieData = result ? [
    { name: "Positifs", value: result.statistiques.positifs, color: CI.green },
    { name: "Négatifs", value: result.statistiques.negatifs, color: CI.red },
    { name: "Neutres",  value: result.statistiques.neutres,  color: CI.orange },
  ].filter(d => d.value > 0) : [];

  const filtres = result?.resultats.filter(r => {
    if (filtre === "Tous") return true;
    const s = (r.sentiment || "").toLowerCase().trim();
    if (filtre === "Positif") return s === "positif";
    if (filtre === "Négatif") return s === "négatif";
    if (filtre === "Neutre")  return s === "neutre";
    return false;
  }) || [];

  return (
    <div className="page-content" translate="no">
      <PageHeader badge="Collecte automatique" title="Scraping URL" subtitle="Extrayez et analysez les avis depuis n'importe quelle page web" />

      {/* Sélecteur de modèle */}
      <div style={{ display: "flex", gap: 10, marginBottom: 20, flexWrap: "wrap" }}>
        {[
          { key: "auto", label: "ML Rapide",  desc: "SVM + TF-IDF",      Icon: Cpu,      color: CI.orange,  bg: "linear-gradient(135deg,#FFF3E0,#FFE0B2)", border: "#F77F00",  locked: false },
          { key: "bert", label: "IA Avancée", desc: "CamemBERT",          Icon: Sparkles, color: "#7C3AED",  bg: "linear-gradient(135deg,#F3EEFF,#E9D5FF)", border: "#7C3AED",  locked: !bertDispo },
          { key: "afro", label: "AfroXLMR",   desc: "Spécialisé CI/FR",   Icon: Brain,    color: "#0F766E",  bg: "linear-gradient(135deg,#F0FDFA,#CCFBF1)", border: "#0F766E",  locked: !afroDispo },
        ].map(({ key, label, desc, Icon, color, bg, border, locked }) => (
          <button key={key} onClick={() => !locked && setModele(key)}
            title={locked ? `${label} indisponible` : undefined}
            style={{
              display: "flex", alignItems: "center", gap: 10, padding: "10px 18px", borderRadius: 12,
              border: `2px solid ${modele === key ? border : CI.border}`,
              background: modele === key ? bg : "#fff",
              cursor: locked ? "not-allowed" : "pointer", opacity: locked ? 0.5 : 1,
              transition: "all .2s", boxShadow: modele === key ? `0 0 0 3px ${border}25` : undefined,
            }}>
            <Icon size={18} color={modele === key ? color : CI.muted} />
            <div style={{ textAlign: "left" }}>
              <div style={{ fontWeight: 800, fontSize: 13, color: modele === key ? color : CI.text }}>{label}</div>
              <div style={{ fontSize: 10, color: CI.muted }}>{desc}{locked ? " · Non disponible" : ""}</div>
            </div>
            {modele === key && <div style={{ width: 8, height: 8, borderRadius: "50%", background: color, marginLeft: 4 }} />}
          </button>
        ))}
      </div>

      {/* Plateformes — boutons presets cliquables */}
      <div style={{
        background: `${CI.orange}10`, border: `1px solid ${CI.orange}30`,
        borderRadius: 12, padding: "12px 16px", marginBottom: 20,
      }}>
        <div style={{ fontSize: 9, fontWeight: 800, color: CI.orange, textTransform: "uppercase", letterSpacing: "1px", marginBottom: 10 }}>
          Plateformes — cliquez pour pré-remplir :
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          {PLATEFORMES.map(p => (
            <button key={p.nom} onClick={() => { setUrl(p.exemple); if (p.selector) setSelector(p.selector); }}
              style={{
                display: "flex", alignItems: "center", gap: 6,
                padding: "7px 16px", borderRadius: 99,
                border: `1.5px solid ${CI.orange}40`,
                background: CI.card, color: CI.text,
                fontSize: 12, fontWeight: 600, cursor: "pointer",
                transition: "all .2s",
              }}
              onMouseEnter={e => { e.currentTarget.style.background = CI.orange; e.currentTarget.style.color = "#fff"; }}
              onMouseLeave={e => { e.currentTarget.style.background = CI.card;   e.currentTarget.style.color = CI.text; }}>
              <p.icon size={14} /> {p.nom}
            </button>
          ))}
          <span style={{ fontSize: 11, color: CI.muted, alignSelf: "center" }}>et toute page HTML publique</span>
        </div>
      </div>

      {/* Formulaire */}
      <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: 24, marginBottom: 20 }}>
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 14, alignItems: "flex-end" }}>
          <div style={{ flex: "1 1 300px" }}>
            <label style={{ fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, display: "block", marginBottom: 6 }}>URL de la page *</label>
            <input value={url} onChange={e => setUrl(e.target.value)}
              placeholder="https://www.amazon.fr/product-reviews/..." style={{ width: "100%" }} />
          </div>
          <div style={{ flex: "0 0 80px" }}>
            <label style={{ fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, display: "block", marginBottom: 6 }}>Avis max</label>
            <input type="number" value={limit} min={5} max={500} step={5}
              onChange={e => setLimit(+e.target.value || 50)} style={{ width: "100%" }} />
          </div>
          <div style={{ flex: "0 0 100px" }}>
            <label style={{ fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px", color: CI.muted, display: "block", marginBottom: 6 }}>Pages max</label>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input type="number" min={1} max={500} value={maxPages} onChange={e => setMaxPages(+e.target.value || 3)}
                style={{ width: 64, accentColor: "#E8720A" }} />
              <span style={{ fontSize: 11, color: CI.muted }}>max</span>
            </div>
          </div>
          <button onClick={lancer} disabled={loading || !url.trim()} style={{
            background: loading || !url.trim() ? "#D0B898" : "linear-gradient(135deg, #E8720A, #F89B30)",
            color: "#fff", border: "none", borderRadius: 11,
            padding: "10px 24px", fontWeight: 700, fontSize: 13, height: 40,
            cursor: loading || !url.trim() ? "not-allowed" : "pointer",
            boxShadow: "0 3px 12px rgba(232,114,10,.28)",
          }}>
            {loading
              ? <span key="loading" style={{ display: "flex", alignItems: "center", gap: 6 }}><Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /><span>Scraping…</span></span>
              : <span key="idle"    style={{ display: "flex", alignItems: "center", gap: 6 }}><Search size={14} /><span>Lancer</span></span>
            }
          </button>
        </div>
        <details>
          <summary style={{ fontSize: 12, color: CI.muted, cursor: "pointer" }}>⚙️ Sélecteur CSS avancé (optionnel)</summary>
          <div style={{ marginTop: 10 }}>
            <input value={selector} onChange={e => setSelector(e.target.value)}
              placeholder="ex: .review-text, [data-hook='review-body']" style={{ width: "100%" }} />
            <p style={{ fontSize: 11, color: CI.muted, marginTop: 6 }}>Laissez vide pour la détection automatique.</p>
          </div>
        </details>
      </div>

      {error && <div style={{ color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", padding: 14, borderRadius: 12, marginBottom: 16, fontSize: 13 }}>{error}</div>}

      {result && !loading && (
        <>
          <div style={{ marginBottom: 16, padding: "10px 16px", background: "#E8F8EF", border: "1px solid #7DD4A6", borderRadius: 10, fontSize: 13 }}>
            <CheckCircle2 size={14} color={CI.green} style={{ display: "inline", verticalAlign: "middle", marginRight: 4 }} />
            <b>{result.nb_extraits}</b> avis extraits sur <b>{result.nb_pages}</b> page{result.nb_pages > 1 ? "s" : ""} —{" "}
            <code style={{ fontSize: 11, background: CI.bg, padding: "2px 6px", borderRadius: 4 }}>{result.url}</code>
            {result.pages?.length > 1 && (
              <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 6 }}>
                {result.pages.map(p => (
                  <span key={p.page} style={{ background: "#D6F5E3", border: "1px solid #8FDAAC", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 700, color: "#1A6635" }}>
                    Page {p.page} · {p.extraits} avis
                  </span>
                ))}
              </div>
            )}
          </div>
          <div style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 20 }}>
            <KpiCard icon={Link2}      value={result.statistiques.total}    label="Total extraits"  color={CI.orange} />
            <KpiCard icon={ThumbsUp}   value={result.statistiques.positifs} label="Positifs" color={CI.green} sublabel={`${result.statistiques.total ? (result.statistiques.positifs/result.statistiques.total*100).toFixed(1) : 0}%`} />
            <KpiCard icon={ThumbsDown} value={result.statistiques.negatifs} label="Négatifs" color={CI.red}   sublabel={`${result.statistiques.total ? (result.statistiques.negatifs/result.statistiques.total*100).toFixed(1) : 0}%`} />
            <KpiCard icon={Minus}      value={result.statistiques.neutres}  label="Neutres"  color={CI.orange} sublabel={`${result.statistiques.total ? (result.statistiques.neutres/result.statistiques.total*100).toFixed(1) : 0}%`} />
            <KpiCard icon={Target}     value={`${result.statistiques.satisfaction.toFixed(1)}%`} label="Satisfaction"
              color={result.statistiques.satisfaction>=70?CI.green:result.statistiques.satisfaction>=50?CI.orange:CI.red} />
          </div>

          {pieData.length > 0 && (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: 20, marginBottom: 20, display: "inline-block", minWidth: 260 }}>
              <SectionTitle>Répartition</SectionTitle>
              <ResponsiveContainer width={260} height={150}>
                <PieChart>
                  <Pie data={pieData} innerRadius={45} outerRadius={65} paddingAngle={3} dataKey="value">
                    {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} formatter={(v, n) => [`${v} avis`, n]} />
                </PieChart>
              </ResponsiveContainer>
              <div style={{ display: "flex", justifyContent: "center", gap: 12 }}>
                {pieData.map(d => (
                  <div key={d.name} style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 11 }}>
                    <div style={{ width: 8, height: 8, borderRadius: 2, background: d.color }} />
                    <span style={{ color: CI.text, fontWeight: 600 }}>{d.name}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div style={{ display: "flex", gap: 6, marginBottom: 12, alignItems: "center" }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: CI.muted }}>Filtrer :</span>
            {["Tous","Positif","Négatif","Neutre"].map(f => (
              <button key={f} onClick={() => setFiltre(f)} style={{
                padding: "5px 14px", borderRadius: 99,
                border: `1px solid ${filtre === f ? CI.orange : CI.border}`,
                fontSize: 12, fontWeight: 600,
                background: filtre === f ? CI.orange : CI.card,
                color: filtre === f ? "#fff" : CI.text, cursor: "pointer",
              }}>{f}</button>
            ))}
          </div>

          {filtres.length === 0 ? (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 14, padding: "40px 20px", textAlign: "center" }}>
              <Search size={32} color={CI.muted} style={{ margin: "0 auto 10px", display: "block" }} />
              <div style={{ fontWeight: 700, color: CI.dark, marginBottom: 4 }}>Aucun avis {filtre !== "Tous" ? filtre.toLowerCase() : ""} trouvé</div>
              <div style={{ fontSize: 12, color: CI.muted }}>Essaie un autre filtre ou relance le scraping avec plus de pages.</div>
            </div>
          ) : (
            <div style={{ background: CI.card, border: `1.5px solid ${CI.border}`, borderRadius: 14, overflow: "auto", maxHeight: 420 }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                <thead>
                  <tr style={{ background: CI.bg, position: "sticky", top: 0 }}>
                    {["#", "Texte extrait", "Sentiment"].map(h => (
                      <th key={h} style={{ padding: "10px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {filtres.slice(0, 200).map((r, i) => (
                    <tr key={i} style={{ borderTop: `1px solid ${CI.border}` }}>
                      <td style={{ padding: "8px 16px", color: CI.muted, fontSize: 11 }}>{i + 1}</td>
                      <td style={{ padding: "8px 16px", color: CI.text, maxWidth: 520 }}>{r.texte.slice(0, 130)}{r.texte.length > 130 ? "…" : ""}</td>
                      <td style={{ padding: "8px 16px" }}><SentimentBadge sentiment={r.sentiment} confiance={r.confiance} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}
