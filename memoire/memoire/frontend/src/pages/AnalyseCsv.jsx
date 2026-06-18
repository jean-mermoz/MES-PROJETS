import { useState, useRef, useEffect } from "react";
import { analyserCsv, getModelesDispo } from "../api";

const LS_KEY = "sentimentci_last_csv";
import SentimentBadge from "../components/SentimentBadge";
import KpiCard from "../components/KpiCard";
import SectionTitle from "../components/SectionTitle";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { CI } from "../theme";
import { FolderOpen, FileText as FileIcon, ThumbsUp, ThumbsDown, Target, CheckCircle2, Zap, X, Cpu, Sparkles, Brain } from "lucide-react";

// Lit les en-têtes du fichier côté client (CSV ou Excel)
function lireColonnesCsv(file) {
  return new Promise((resolve) => {
    const nom = (file.name || "").toLowerCase();
    if (nom.endsWith(".xlsx") || nom.endsWith(".xls")) {
      // Pour Excel : on envoie directement au serveur, on lit les colonnes via la réponse
      // Ici on retourne un tableau vide temporaire — les colonnes seront lues après upload
      resolve(["(colonnes chargées après upload)"]);
      return;
    }
    const reader = new FileReader();
    reader.onload = (e) => {
      const texte = e.target.result;
      const premiereLigne = texte.split(/\r?\n/)[0] || "";
      const sep = premiereLigne.includes(";") ? ";" : ",";
      const cols = premiereLigne.split(sep).map(c => c.trim().replace(/^"|"$/g, ""));
      resolve(cols);
    };
    reader.readAsText(file, "utf-8");
  });
}

// Suggère automatiquement la colonne texte parmi la liste
function suggererColonne(cols) {
  const mots = ["texte","text","avis","content","review","comment","commentaire","message","description","body"];
  for (const m of mots) {
    const found = cols.find(c => c.toLowerCase().includes(m));
    if (found) return found;
  }
  return cols[0] || "";
}

export default function AnalyseCsv() {
  const [file, setFile]       = useState(null);
  const [colonnes, setColonnes] = useState([]);
  const [colonne, setColonne] = useState("");
  const [result, setResult]   = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);
  const [filtre, setFiltre]   = useState("Tous");
  const [modele, setModele]   = useState("auto");
  const [bertDispo, setBertDispo] = useState(false);
  const [afroDispo, setAfroDispo] = useState(false);
  const inputRef = useRef();

  useEffect(() => {
    getModelesDispo()
      .then(r => { setBertDispo(r.data.bert); setAfroDispo(r.data.afro); })
      .catch(() => {});
  }, []);

  // Restaure le dernier résultat au montage (pas le fichier, juste les données)
  useEffect(() => {
    try {
      const saved = localStorage.getItem(LS_KEY);
      if (saved) { setResult(JSON.parse(saved)); }
    } catch {}
  }, []);

  const handleFile = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    setFile(f); setResult(null); setError(null);
    const cols = await lireColonnesCsv(f);
    setColonnes(cols);
    setColonne(suggererColonne(cols));
  };

  const isExcel = file && (file.name.endsWith(".xlsx") || file.name.endsWith(".xls"));

  const analyser = async () => {
    if (!file) return;
    // Pour Excel sans colonne sélectionnée, on utilise "auto"
    const col = isExcel && colonnes[0] === "(colonnes chargées après upload)" ? "texte" : colonne;
    setLoading(true); setError(null);
    const form = new FormData();
    form.append("file", file);
    form.append("colonne", col);
    form.append("modele", modele);
    try {
      const r = await analyserCsv(form);
      setResult(r.data);
      // Pour Excel : mettre à jour les colonnes depuis la réponse
      if (isExcel && r.data.colonnes) {
        setColonnes(r.data.colonnes);
        setColonne(suggererColonne(r.data.colonnes));
      }
      try { localStorage.setItem(LS_KEY, JSON.stringify(r.data)); } catch {}
    } catch (e) {
      setError("Erreur : " + (e.response?.data?.detail || e.message));
    } finally { setLoading(false); }
  };

  const pieData = result ? [
    { name: "Positifs", value: result.statistiques.positifs, color: CI.green },
    { name: "Négatifs", value: result.statistiques.negatifs, color: CI.red },
    { name: "Neutres",  value: result.statistiques.neutres,  color: CI.orange },
  ].filter(d => d.value > 0) : [];

  const filtres = result?.resultats?.filter(r => filtre === "Tous" || r.sentiment === filtre) || [];

  return (
    <div className="page-content" translate="no">
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
          <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", display: "inline-flex", alignItems: "center", gap: 6 }}>
            <FolderOpen size={13} /> Import fichier
          </div>
        </div>
        <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Analyse CSV / Excel</h1>
        <p style={{ color: CI.muted, fontSize: 13 }}>Importez un fichier CSV ou Excel d'avis clients · Breakdown produit & région</p>
      </div>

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

      {/* Zone upload — dropzone dynamique */}
      <div style={{ marginBottom: 24 }}>
        <input ref={inputRef} type="file" accept=".csv,.xlsx,.xls" onChange={handleFile} style={{ display: "none" }} id="csv-input" />

        {/* Dropzone */}
        {!file ? (
          <label htmlFor="csv-input" style={{
            display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
            gap: 12, padding: "48px 32px", borderRadius: 20,
            border: `2.5px dashed ${CI.orange}`, background: "rgba(232,114,10,.04)",
            cursor: "pointer", transition: "background .2s, transform .2s",
          }}
            onMouseEnter={e => { e.currentTarget.style.background = "rgba(232,114,10,.09)"; e.currentTarget.style.transform = "scale(1.01)"; }}
            onMouseLeave={e => { e.currentTarget.style.background = "rgba(232,114,10,.04)"; e.currentTarget.style.transform = ""; }}>
            <FolderOpen size={48} color={CI.orange} strokeWidth={1.5} />
            <div style={{ fontSize: 18, fontWeight: 800, color: CI.text }}>Déposez votre fichier ici</div>
            <div style={{ fontSize: 13, color: CI.muted }}>ou cliquez pour sélectionner</div>
            <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", borderRadius: 99, padding: "9px 28px", fontWeight: 700, fontSize: 13, boxShadow: "0 4px 14px rgba(232,114,10,.35)" }}>
              Choisir un fichier CSV ou Excel
            </div>
            <div style={{ display: "flex", gap: 8, justifyContent: "center", flexWrap: "wrap" }}>
              {[".csv", ".xlsx", ".xls"].map(ext => (
                <span key={ext} style={{ background: CI.bg, border: `1px solid ${CI.border}`, borderRadius: 99, padding: "3px 10px", fontSize: 11, fontWeight: 700, color: CI.muted }}>{ext}</span>
              ))}
            </div>
          </label>
        ) : (
          /* Fichier chargé */
          <div style={{ background: CI.card, border: `2px solid ${CI.orange}`, borderRadius: 20, padding: 22, boxShadow: "0 4px 20px rgba(232,114,10,.12)" }}>
            {/* Fichier info */}
            <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 20, flexWrap: "wrap" }}>
              <FileIcon size={36} color={CI.orange} strokeWidth={1.5} />
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 800, fontSize: 15, color: CI.text, marginBottom: 2 }}>{file.name}</div>
                <div style={{ fontSize: 12, color: CI.muted }}>{(file.size / 1024).toFixed(1)} Ko · {colonnes.length} colonnes détectées</div>
              </div>
              <button onClick={() => { setFile(null); setColonnes([]); setColonne(""); setResult(null); inputRef.current.value = ""; }}
                style={{ background: "transparent", border: `1px solid ${CI.border}`, borderRadius: 8, padding: "6px 14px", fontSize: 12, color: CI.muted, cursor: "pointer", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: 5 }}>
                <X size={12} /> Changer
              </button>
            </div>

            {/* Sélection colonne — chips cliquables */}
            <div style={{ marginBottom: 18 }}>
              <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 10 }}>
                Colonne des avis — cliquez pour sélectionner
              </div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                {colonnes.map(c => (
                  <button key={c} onClick={() => setColonne(c)}
                    style={{
                      padding: "8px 18px", borderRadius: 99, fontWeight: 700, fontSize: 12,
                      border: `2px solid ${c === colonne ? CI.orange : CI.border}`,
                      background: c === colonne ? "linear-gradient(135deg,#E8720A,#F89B30)" : CI.bg,
                      color: c === colonne ? "#fff" : CI.text,
                      cursor: "pointer", transition: "all .2s",
                      boxShadow: c === colonne ? "0 3px 12px rgba(232,114,10,.3)" : "none",
                    }}>
                    {c === colonne ? "✓ " : ""}{c}
                  </button>
                ))}
              </div>
              {colonne && (
                <div style={{ marginTop: 10, fontSize: 12, color: "#1A6635", fontWeight: 600, display: "flex", alignItems: "center", gap: 6 }}>
                  <CheckCircle2 size={14} /> Colonne sélectionnée : <strong>{colonne}</strong>
                </div>
              )}
            </div>

            <button onClick={analyser} disabled={loading || !file} className="btn-primary" style={{ width: "100%", padding: "13px", fontSize: 14 }}>
              {loading ? (
                <span key="loading" style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 10 }}>
                  <span style={{ width: 16, height: 16, border: "2.5px solid rgba(255,255,255,.4)", borderTopColor: "#fff", borderRadius: "50%", animation: "spin .7s linear infinite", display: "inline-block" }} />
                  <span>Analyse en cours…</span>
                </span>
              ) : (
                <span key="idle" style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                  <Zap size={15} /><span>{colonne && colonnes[0] !== "(colonnes chargées après upload)" ? `Analyser — colonne "${colonne}"` : "Analyser le fichier"}</span>
                </span>
              )}
            </button>
          </div>
        )}
      </div>

      {error && (
        <div style={{ color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", padding: 14, borderRadius: 12, marginBottom: 16, fontSize: 13 }}>
          {error}
          {colonnes.length > 0 && (
            <div style={{ marginTop: 8 }}>
              <span style={{ fontWeight: 700 }}>Colonnes disponibles : </span>
              {colonnes.map(c => (
                <button key={c} onClick={() => setColonne(c)} style={{
                  marginRight: 6, padding: "2px 10px", borderRadius: 99, border: `1px solid #F5AAAA`,
                  background: c === colonne ? "#8B1A1A" : "#FEF0F0",
                  color: c === colonne ? "#fff" : "#8B1A1A",
                  fontSize: 11, fontWeight: 600, cursor: "pointer",
                }}>{c}</button>
              ))}
            </div>
          )}
        </div>
      )}

      {result && (
        <>
          {/* KPIs */}
          <div className="kpi-row" style={{ display: "flex", gap: 14, flexWrap: "wrap", marginBottom: 24 }}>
            <KpiCard icon={FileIcon}   value={result.statistiques.total}    label="Total analysés"  color={CI.orange} />
            <KpiCard icon={ThumbsUp}   value={result.statistiques.positifs} label="Positifs"        color={CI.green} sublabel={`${(result.statistiques.positifs/result.statistiques.total*100).toFixed(1)}%`} />
            <KpiCard icon={ThumbsDown} value={result.statistiques.negatifs} label="Négatifs"        color={CI.red}   sublabel={`${(result.statistiques.negatifs/result.statistiques.total*100).toFixed(1)}%`} />
            <KpiCard icon={Target}     value={`${result.statistiques.satisfaction.toFixed(1)}%`} label="Satisfaction"
              color={result.statistiques.satisfaction>=70?CI.green:result.statistiques.satisfaction>=50?CI.orange:CI.red} />
          </div>

          {/* Charts */}
          <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 24 }}>
            <div className="card" style={{ flex: "0 0 280px" }}>
              <SectionTitle>Répartition</SectionTitle>
              <ResponsiveContainer width="100%" height={180}>
                <PieChart>
                  <Pie data={pieData} innerRadius={50} outerRadius={75} paddingAngle={3} dataKey="value">
                    {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card" style={{ flex: 1, minWidth: 280 }}>
              <SectionTitle>Volume par sentiment</SectionTitle>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={pieData}>
                  <XAxis dataKey="name" tick={{ fontSize: 12, fill: CI.muted }} />
                  <YAxis tick={{ fontSize: 11, fill: CI.muted }} />
                  <Tooltip contentStyle={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 10, fontSize: 12 }} />
                  <Bar dataKey="value" radius={[6,6,0,0]}>
                    {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Breakdown produit */}
          {result.par_produit?.length > 0 && (
            <div className="card" style={{ marginBottom: 20 }}>
              <SectionTitle>Analyse par produit</SectionTitle>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead>
                    <tr style={{ background: CI.bg }}>
                      {["Produit","Total","Positifs","Négatifs","Satisfaction"].map(h => (
                        <th key={h} style={{ padding: "8px 14px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.par_produit.sort((a,b) => b.total-a.total).map((p, i) => (
                      <tr key={i} className="tr-hover" style={{ borderTop: `1px solid ${CI.border}` }}>
                        <td style={{ padding: "8px 14px", fontWeight: 700, color: CI.text }}>{p.produit}</td>
                        <td style={{ padding: "8px 14px", color: CI.text }}>{p.total}</td>
                        <td style={{ padding: "8px 14px", color: CI.green, fontWeight: 600 }}>{p.positifs}</td>
                        <td style={{ padding: "8px 14px", color: CI.red, fontWeight: 600 }}>{p.negatifs}</td>
                        <td style={{ padding: "8px 14px", fontWeight: 800, color: p.satisfaction>=70?CI.green:p.satisfaction>=50?CI.orange:CI.red }}>{p.satisfaction.toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Breakdown région */}
          {result.par_region?.length > 0 && (
            <div className="card" style={{ marginBottom: 20 }}>
              <SectionTitle>Analyse par région</SectionTitle>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead>
                    <tr style={{ background: CI.bg }}>
                      {["Région","Total","Positifs","Négatifs","Satisfaction"].map(h => (
                        <th key={h} style={{ padding: "8px 14px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.par_region.sort((a,b) => b.total-a.total).map((r, i) => (
                      <tr key={i} className="tr-hover" style={{ borderTop: `1px solid ${CI.border}` }}>
                        <td style={{ padding: "8px 14px", fontWeight: 700, color: CI.text }}>{r.region}</td>
                        <td style={{ padding: "8px 14px", color: CI.text }}>{r.total}</td>
                        <td style={{ padding: "8px 14px", color: CI.green, fontWeight: 600 }}>{r.positifs}</td>
                        <td style={{ padding: "8px 14px", color: CI.red, fontWeight: 600 }}>{r.negatifs}</td>
                        <td style={{ padding: "8px 14px", fontWeight: 800, color: r.satisfaction>=70?CI.green:r.satisfaction>=50?CI.orange:CI.red }}>{r.satisfaction.toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Filtre + tableau résultats */}
          <div style={{ display: "flex", gap: 6, marginBottom: 12, alignItems: "center" }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: CI.muted }}>Filtrer :</span>
            {["Tous","Positif","Négatif","Neutre"].map(f => (
              <button key={f} onClick={() => setFiltre(f)} className={`btn-filter${filtre===f?" active":""}`}
                style={{ border: `1px solid ${filtre===f?CI.orange:CI.border}`, background: filtre===f?CI.orange:CI.card, color: filtre===f?"#fff":CI.text }}>
                {f}
              </button>
            ))}
          </div>

          <div className="card" style={{ padding: 0, overflow: "auto", maxHeight: 420 }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ background: CI.bg, position: "sticky", top: 0 }}>
                  {["#","Avis","Sentiment"].map(h => (
                    <th key={h} style={{ padding: "10px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtres.slice(0, 200).map((r, i) => (
                  <tr key={i} className="tr-hover" style={{ borderTop: `1px solid ${CI.border}` }}>
                    <td style={{ padding: "8px 16px", color: CI.muted, fontSize: 11 }}>{i+1}</td>
                    <td style={{ padding: "8px 16px", color: CI.text, maxWidth: 500 }}>{r.texte.slice(0,120)}{r.texte.length>120?"…":""}</td>
                    <td style={{ padding: "8px 16px" }}><SentimentBadge sentiment={r.sentiment} confiance={r.confiance} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
