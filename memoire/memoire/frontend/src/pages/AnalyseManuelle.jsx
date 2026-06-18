import { useState, useRef, useEffect, useCallback } from "react";
import { analyserAvis, annoterAvis, annoterLot, getAnnotations, reentrain as apiReentrain, reentrainAfroLancer, reentrainAfroStatut, reentrainAfroCsvInfo, reentrainAfroUploadCsv, reentrainAfroSupprimerCsv } from "../api";
import SentimentBadge from "../components/SentimentBadge";
import SectionTitle from "../components/SectionTitle";
import { CI, sentimentCfg } from "../theme";
import { Brain, Star, Zap, Save, Loader2, Tag, CheckCircle2, AlertTriangle, RefreshCw, Upload, Trash2, ChevronDown, History, GitMerge, FlaskConical } from "lucide-react";

const LS_KEY = "sentimentci_last_manuelle";

const EXEMPLES = [
  { label: "Très satisfait", texte: "Excellent produit, livraison ultra rapide et emballage parfait !" },
  { label: "Déçu", texte: "Service client catastrophique, aucune réponse après 3 jours d'attente." },
  { label: "Neutre", texte: "Qualité correcte pour le prix, rien d'exceptionnel mais ça fait le travail." },
  { label: "Produit abîmé", texte: "Produit endommagé à la réception, très déçu de cette expérience." },
  { label: "Recommande", texte: "Je recommande vivement, rapport qualité-prix imbattable et service impeccable." },
];

const STARS = [1, 2, 3, 4, 5];

function StarRating({ value, onChange }) {
  const [hovered, setHovered] = useState(0);
  return (
    <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
      {STARS.map(s => (
        <button key={s} onClick={() => onChange(s)}
          onMouseEnter={() => setHovered(s)} onMouseLeave={() => setHovered(0)}
          style={{
            background: "none", border: "none", cursor: "pointer", padding: 2,
            fontSize: 34, lineHeight: 1,
            color: s <= (hovered || value) ? "#F59E0B" : "#D1C4A8",
            transform: s <= (hovered || value) ? "scale(1.2)" : "scale(1)",
            transition: "color .15s, transform .15s",
            filter: s <= (hovered || value) ? "drop-shadow(0 2px 6px rgba(245,158,11,.5))" : "none",
          }}>★</button>
      ))}
      {value > 0 && (
        <span style={{ fontSize: 12, fontWeight: 700, color: CI.muted, marginLeft: 4 }}>
          {["", "Très mauvais", "Mauvais", "Moyen", "Bien", "Excellent"][value]}
        </span>
      )}
    </div>
  );
}

function ConfidenceBar({ value, color }) {
  const [width, setWidth] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setWidth(Math.min(value, 100)), 50);
    return () => clearTimeout(t);
  }, [value]);
  return (
    <div style={{ width: 140, height: 8, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
      <div style={{ width: `${width}%`, height: "100%", background: `linear-gradient(90deg,${CI.orange},${color})`, borderRadius: 99, transition: "width .9s cubic-bezier(.22,1,.36,1)" }} />
    </div>
  );
}

export default function AnalyseManuelle() {
  const [onglet, setOnglet]   = useState("sentiment");
  const [texte, setTexte]     = useState("");
  const [stars, setStars]     = useState(0);
  const [result, setResult]   = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);
  const [focused, setFocused] = useState(false);
  const taRef = useRef();

  // Restaure le dernier résultat au montage
  useEffect(() => {
    try {
      const saved = localStorage.getItem(LS_KEY);
      if (saved) {
        const { texte: t, result: r } = JSON.parse(saved);
        if (t) setTexte(t);
        if (r) setResult(r);
      }
    } catch {}
  }, []);

  // Sauvegarde le texte en temps réel (même sans analyser)
  useEffect(() => {
    try {
      const saved = localStorage.getItem(LS_KEY);
      const current = saved ? JSON.parse(saved) : {};
      localStorage.setItem(LS_KEY, JSON.stringify({ ...current, texte }));
    } catch {}
  }, [texte]);

  const cfg = result ? sentimentCfg(result.sentiment) : null;

  const analyser = async () => {
    if (!texte.trim()) return;
    setLoading(true); setError(null); setResult(null);
    try {
      const r = await analyserAvis(texte);
      setResult(r.data);
      try { localStorage.setItem(LS_KEY, JSON.stringify({ texte, result: r.data })); } catch {}
    }
    catch (e) { setError("Erreur API : " + (e.response?.data?.detail || e.message)); }
    finally { setLoading(false); }
  };

  const handleExemple = (ex) => {
    setTexte(ex.texte);
    setResult(null);
    setTimeout(() => taRef.current?.focus(), 50);
  };

  const charPct = Math.min((texte.length / 500) * 100, 100);
  const charColor = texte.length > 400 ? CI.red : texte.length > 200 ? CI.orange : CI.green;

  const starLabel = stars > 0
    ? ["", "1 ★ — Très mauvais", "2 ★ — Mauvais", "3 ★ — Moyen", "4 ★ — Bien", "5 ★ — Excellent"][stars]
    : "Aucune notation";

  // ── État notation manuelle ──
  const [annotTexte,   setAnnotTexte]   = useState("");
  const [annotStars,   setAnnotStars]   = useState(0);
  const [labelSelect,  setLabelSelect]  = useState(null); // "Positif" | "Négatif" | "Neutre"
  const [annotResult,  setAnnotResult]  = useState(null);
  const [annotLoading, setAnnotLoading] = useState(false);
  const [annotError,   setAnnotError]   = useState(null);
  const [annotations,    setAnnotations]    = useState([]);
  const [annotFocused,   setAnnotFocused]   = useState(false);
  const annotRef = useRef();

  const [retrainLoading, setRetrainLoading] = useState(false);
  const [retrainResult,  setRetrainResult]  = useState(null);
  const [retrainError,   setRetrainError]   = useState(null);

  // ── AfroXLMR réentraînement ──
  const [afroTrainLoading, setAfroTrainLoading] = useState(false);
  const [afroTrainStatut,  setAfroTrainStatut]  = useState(null);
  const afroPollerRef = useRef(null);
  const [afroCsvInfo,      setAfroCsvInfo]      = useState(null);
  const [afroCsvLoading,   setAfroCsvLoading]   = useState(false);
  const [afroCsvResult,    setAfroCsvResult]    = useState(null);
  const [afroCsvError,     setAfroCsvError]     = useState(null);
  const afroCsvRef = useRef();

  const lancerAfroTrain = async () => {
    setAfroTrainLoading(true); setAfroTrainStatut(null);
    try {
      await reentrainAfroLancer();
      setAfroTrainStatut({ en_cours: true, etape: "Démarrage...", termine: false, erreur: null, metrics: null });
      // Polling toutes les 30s
      afroPollerRef.current = setInterval(async () => {
        try {
          const r = await reentrainAfroStatut();
          setAfroTrainStatut(r.data);
          if (!r.data.en_cours) {
            clearInterval(afroPollerRef.current);
            setAfroTrainLoading(false);
          }
        } catch {}
      }, 30000);
    } catch (e) {
      setAfroTrainLoading(false);
      setAfroTrainStatut({ en_cours: false, erreur: e.response?.data?.detail || e.message, termine: false });
    }
  };

  // Charger les infos CSV au montage
  useEffect(() => {
    reentrainAfroCsvInfo().then(r => setAfroCsvInfo(r.data)).catch(() => {});
  }, []);

  const handleAfroCsvUpload = async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setAfroCsvLoading(true); setAfroCsvError(null); setAfroCsvResult(null);
    const form = new FormData();
    form.append("file", f);
    try {
      const r = await reentrainAfroUploadCsv(form);
      setAfroCsvResult(r.data);
      const info = await reentrainAfroCsvInfo();
      setAfroCsvInfo(info.data);
    } catch (e) {
      setAfroCsvError(e.response?.data?.detail || e.message);
    } finally { setAfroCsvLoading(false); e.target.value = ""; }
  };

  const supprimerAfroCsv = async () => {
    try {
      await reentrainAfroSupprimerCsv();
      setAfroCsvResult(null);
      const info = await reentrainAfroCsvInfo();
      setAfroCsvInfo(info.data);
    } catch {}
  };

  // Vérifier le statut au montage (entraînement déjà en cours ?)
  useEffect(() => {
    reentrainAfroStatut().then(r => {
      if (r.data.en_cours) {
        setAfroTrainLoading(true);
        setAfroTrainStatut(r.data);
        afroPollerRef.current = setInterval(async () => {
          try {
            const s = await reentrainAfroStatut();
            setAfroTrainStatut(s.data);
            if (!s.data.en_cours) { clearInterval(afroPollerRef.current); setAfroTrainLoading(false); }
          } catch {}
        }, 30000);
      } else if (r.data.termine || r.data.erreur) {
        setAfroTrainStatut(r.data);
      }
    }).catch(() => {});
    return () => { if (afroPollerRef.current) clearInterval(afroPollerRef.current); };
  }, []);

  const charPctA = Math.min((annotTexte.length / 500) * 100, 100);

  const fetchAnnotations = useCallback(async () => {
    try { const r = await getAnnotations(); setAnnotations(r.data?.annotations || r.data || []); } catch {}
  }, []);

  useEffect(() => { if (onglet === "notation") fetchAnnotations(); }, [onglet, fetchAnnotations]);

  // ── Import en masse ──────────────────────────────────────────────────────
  const [lotMode, setLotMode]           = useState("csv");   // "csv" | "texte"
  const [lotRows, setLotRows]           = useState([]);       // [{texte, label}]
  const [lotLabelDefault, setLotLabelDefault] = useState("Positif");
  const [lotTexteRaw, setLotTexteRaw]   = useState("");       // textarea multi-lignes
  const [lotLoading, setLotLoading]     = useState(false);
  const [lotResult, setLotResult]       = useState(null);
  const [lotError, setLotError]         = useState(null);
  const csvInputRef = useRef();

  const parseCsv = (text) => {
    const lines = text.split(/\r?\n/).filter(l => l.trim());
    if (!lines.length) return [];

    // Détecter le séparateur global depuis la 1ère ligne
    const sep = lines[0].includes(";") ? ";" : ",";

    // Splitter une ligne en respectant les champs entre guillemets
    const splitLine = (line) => {
      const res = []; let cur = ""; let inQ = false;
      for (let i = 0; i < line.length; i++) {
        const c = line[i];
        if (c === '"') { inQ = !inQ; }
        else if (c === sep && !inQ) { res.push(cur.trim()); cur = ""; }
        else { cur += c; }
      }
      res.push(cur.trim());
      return res;
    };

    const headers = splitLine(lines[0]).map(h => h.replace(/^"|"$/g, "").toLowerCase());
    const hasHeader = headers.some(h => ["texte","text","avis","content","review","label","sentiment","score","rating"].some(k => h.includes(k)));

    // Indices des colonnes texte et label
    const TEXT_KEYS  = ["texte","text","avis","content","review","commentaire","comment","description","body","message"];
    const LABEL_KEYS = ["label","sentiment","classe","category","score","rating","note"];
    let textIdx  = hasHeader ? headers.findIndex(h => TEXT_KEYS.some(k => h.includes(k)))  : 0;
    let labelIdx = hasHeader ? headers.findIndex(h => LABEL_KEYS.some(k => h.includes(k))) : 1;
    if (textIdx  < 0) textIdx  = 0;
    if (labelIdx < 0 || labelIdx === textIdx) labelIdx = textIdx === 0 ? 1 : 0;

    const normLabel = (raw) => {
      const s = String(raw).trim().toLowerCase();
      if (s.includes("pos") || s === "positif") return "Positif";
      if (s.includes("neg") || s.includes("gatif")) return "Négatif";
      // Scores numériques
      const n = parseFloat(s);
      if (!isNaN(n)) {
        if (n >= 4) return "Positif";
        if (n <= 2) return "Négatif";
        return "Neutre";
      }
      return "Neutre";
    };

    const dataLines = hasHeader ? lines.slice(1) : lines;
    return dataLines.map(line => {
      const parts = splitLine(line).map(p => p.replace(/^"|"$/g, ""));
      const texte = (parts[textIdx] || "").trim();
      const label = normLabel(parts[labelIdx] || "");
      return { texte, label };
    }).filter(r => r.texte.length >= 3);
  };

  const handleCsvFile = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const nom = file.name.toLowerCase();
    e.target.value = "";

    if (nom.endsWith(".xlsx") || nom.endsWith(".xls")) {
      // Lecture Excel via SheetJS
      import("xlsx").then(XLSX => {
        const reader = new FileReader();
        reader.onload = ev => {
          const wb = XLSX.read(ev.target.result, { type: "array" });
          const ws = wb.Sheets[wb.SheetNames[0]];
          const data = XLSX.utils.sheet_to_json(ws, { defval: "" });
          if (!data.length) { setLotError("Fichier Excel vide."); return; }
          const headers = Object.keys(data[0]).map(h => h.toLowerCase());
          const TEXT_KEYS  = ["texte","text","avis","content","review","commentaire","comment","description","body","message"];
          const LABEL_KEYS = ["label","sentiment","classe","category","score","rating","note"];
          const colT = Object.keys(data[0]).find(h => TEXT_KEYS.some(k => h.toLowerCase().includes(k)));
          const colL = Object.keys(data[0]).find(h => LABEL_KEYS.some(k => h.toLowerCase().includes(k)) && h !== colT);
          if (!colT || !colL) {
            setLotError(`Colonnes texte/label introuvables. Colonnes détectées : ${Object.keys(data[0]).join(", ")}`);
            return;
          }
          const normLabel = (raw) => {
            const s = String(raw).trim().toLowerCase();
            if (s.includes("pos") || s === "positif") return "Positif";
            if (s.includes("neg") || s.includes("gatif")) return "Négatif";
            const n = parseFloat(s);
            if (!isNaN(n)) { if (n >= 4) return "Positif"; if (n <= 2) return "Négatif"; return "Neutre"; }
            return "Neutre";
          };
          const rows = data
            .map(r => ({ texte: String(r[colT] || "").trim(), label: normLabel(r[colL]) }))
            .filter(r => r.texte.length >= 3);
          setLotRows(rows); setLotResult(null); setLotError(null);
        };
        reader.readAsArrayBuffer(file);
      }).catch(() => setLotError("Impossible de charger le lecteur Excel. Utilisez un fichier CSV."));
      return;
    }

    // CSV / TXT
    const reader = new FileReader();
    reader.onload = ev => {
      const rows = parseCsv(ev.target.result);
      setLotRows(rows);
      setLotResult(null);
      setLotError(null);
    };
    reader.readAsText(file, "utf-8");
  };

  const parseLotTexte = () => {
    const lines = lotTexteRaw.split(/\r?\n/).filter(l => l.trim());
    return lines.map(line => ({ texte: line.trim(), label: lotLabelDefault })).filter(r => r.texte);
  };

  const importerLot = async () => {
    const rows = lotMode === "csv" ? lotRows : parseLotTexte();
    if (!rows.length) { setLotError("Aucun texte à importer."); return; }
    setLotLoading(true); setLotResult(null); setLotError(null);
    try {
      const r = await annoterLot(rows);
      setLotResult(r.data);
      setLotRows([]);
      setLotTexteRaw("");
      await fetchAnnotations();
    } catch (e) {
      setLotError(e.response?.data?.detail || e.message);
    } finally { setLotLoading(false); }
  };

  const lancerReentrainement = async () => {
    setRetrainLoading(true); setRetrainError(null); setRetrainResult(null);
    try {
      const r = await apiReentrain();
      setRetrainResult(r.data);
    } catch (e) {
      setRetrainError(e.response?.data?.detail || e.message);
    } finally { setRetrainLoading(false); }
  };

  const annoter = async () => {
    if (!annotTexte.trim() || !labelSelect) return;
    setAnnotLoading(true); setAnnotError(null); setAnnotResult(null);
    try {
      const r = await annoterAvis({ texte: annotTexte, label: labelSelect, note: annotStars || null });
      setAnnotResult(r.data);
      await fetchAnnotations();
    } catch (e) {
      setAnnotError("Erreur : " + (e.response?.data?.detail || e.message));
    } finally { setAnnotLoading(false); }
  };

  const LABEL_CFG = {
    Positif: { color: "#1A6635", bg: "#D6F5E3", border: "#8FDAAC", emoji: "😊", hover: "#0e4d25" },
    Négatif: { color: "#7A0000", bg: "#FDECEA", border: "#F5A8A8", emoji: "😠", hover: "#5c0000" },
    Neutre:  { color: "#7A4800", bg: "#FEF3DE", border: "#F5CC80", emoji: "😐", hover: "#5c3600" },
  };

  return (
    <div className="page-content" translate="no">
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
          <div style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", borderRadius: 10, padding: "5px 12px", fontSize: 11, fontWeight: 800, color: "#fff", letterSpacing: ".5px" }}>
            <Brain size={13} style={{ display: "inline", marginRight: 4 }} /> Analyse en temps réel
          </div>
        </div>
        <h1 style={{ fontSize: 26, fontWeight: 900, letterSpacing: "-.5px", marginBottom: 4 }}>Analyse d'un Avis Client</h1>
        <p style={{ color: CI.muted, fontSize: 13 }}>Pipeline NLP · Résultat instantané · Score de confiance</p>
      </div>

      {/* Badge cascade */}
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 20, padding: "10px 18px", background: "linear-gradient(135deg,#FFF3E0,#F3EEFF)", border: "1.5px solid #E8720A40", borderRadius: 14 }}>
        <GitMerge size={18} color={CI.orange} />
        <div>
          <div style={{ fontWeight: 800, fontSize: 13, color: CI.text }}>Cascade automatique activée</div>
          <div style={{ fontSize: 11, color: CI.muted }}>SVM + CamemBERT tournent ensemble · AfroXLMR pour le nouchi ivoirien</div>
        </div>
      </div>

      {/* Onglets */}
      <div style={{ display: "flex", borderBottom: `2px solid ${CI.border}`, marginBottom: 24, gap: 4 }}>
        {[
          { key: "sentiment", icon: Brain, label: "Analyse sentiment" },
          { key: "notation",  icon: Star,  label: "Notation manuelle" },
        ].map(({ key, icon: Icon, label }) => (
          <button key={key} onClick={() => { setOnglet(key); setResult(null); setError(null); }}
            style={{
              padding: "10px 22px", border: "none", borderRadius: "10px 10px 0 0",
              fontFamily: "'Plus Jakarta Sans',sans-serif", fontWeight: 700, fontSize: 13,
              cursor: "pointer", transition: "all .2s",
              background: onglet === key ? "linear-gradient(135deg,#E8720A,#F89B30)" : "transparent",
              color: onglet === key ? "#fff" : CI.muted,
              boxShadow: onglet === key ? "0 -2px 12px rgba(232,114,10,.25)" : "none",
              borderBottom: onglet === key ? "2px solid #E8720A" : "2px solid transparent",
              marginBottom: "-2px",
              display: "inline-flex", alignItems: "center", gap: 7,
            }}>
            <Icon size={14} /> {label}
          </button>
        ))}
      </div>

      {/* ── ONGLET SENTIMENT ── */}
      {onglet === "sentiment" && (
        <div style={{ animation: "fadeUp .25s ease both" }}>
          {/* Exemples rapides — fond orange */}
          <div style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 10 }}>
              Ajouts rapides
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {EXEMPLES.map((ex, i) => (
                <button key={i} onClick={() => handleExemple(ex)}
                  style={{
                    background: "linear-gradient(135deg,#E8720A,#F89B30)",
                    color: "#fff", border: "none", borderRadius: 99,
                    padding: "7px 16px", fontSize: 12, fontWeight: 700,
                    cursor: "pointer", transition: "transform .15s, box-shadow .15s",
                    boxShadow: "0 3px 10px rgba(232,114,10,.3)",
                  }}
                  onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-2px)"; e.currentTarget.style.boxShadow = "0 6px 18px rgba(232,114,10,.45)"; }}
                  onMouseLeave={e => { e.currentTarget.style.transform = ""; e.currentTarget.style.boxShadow = "0 3px 10px rgba(232,114,10,.3)"; }}>
                  {ex.label}
                </button>
              ))}
            </div>
          </div>

          {/* Zone de saisie dynamique */}
          <div style={{
            position: "relative", borderRadius: 18,
            border: `2px solid ${focused ? CI.orange : CI.border}`,
            background: CI.card,
            boxShadow: focused ? "0 0 0 4px rgba(232,114,10,.12), 0 8px 32px rgba(232,114,10,.1)" : "0 2px 12px rgba(0,0,0,.04)",
            transition: "border-color .2s, box-shadow .2s",
            overflow: "hidden",
          }}>
            {/* Barre top */}
            <div style={{ background: focused ? "linear-gradient(90deg,rgba(232,114,10,.08),transparent)" : "transparent", padding: "12px 18px 0", transition: "background .3s" }}>
              <div style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", textTransform: "uppercase", color: focused ? CI.orange : CI.muted, transition: "color .2s" }}>
                {texte.length === 0 ? "Avis client" : "Votre avis"}
              </div>
            </div>
            <textarea ref={taRef}
              value={texte} onChange={e => setTexte(e.target.value)}
              onFocus={() => setFocused(true)} onKeyDown={e => e.key === "Enter" && e.ctrlKey && analyser()}
              onBlur={() => setFocused(false)}
              placeholder={"Rédigez ou collez ici l'avis client…\n\nEx : La livraison était rapide et le produit correspond parfaitement à la description !"}
              rows={6} style={{
                width: "100%", border: "none", background: "transparent",
                resize: "vertical", padding: "10px 18px 14px",
                fontSize: 14, lineHeight: 1.7, outline: "none",
                fontFamily: "'Plus Jakarta Sans',sans-serif", color: CI.text,
              }} />
            {/* Barre bas — compteur + bouton */}
            <div style={{ padding: "10px 16px 14px", display: "flex", alignItems: "center", justifyContent: "space-between", borderTop: `1px solid ${CI.border}`, background: "rgba(255,255,255,.5)" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                {/* Barre de progression */}
                <div style={{ width: 80, height: 5, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                  <div style={{ width: `${charPct}%`, height: "100%", background: `linear-gradient(90deg,${CI.green},${charColor})`, borderRadius: 99, transition: "width .3s, background .3s" }} />
                </div>
                <span style={{ fontSize: 11, color: charColor, fontWeight: 700, transition: "color .3s" }}>
                  {texte.length} car.
                </span>
                <span style={{ fontSize: 10, color: CI.muted }}>Ctrl+Entrée pour analyser</span>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                {texte.length > 0 && (
                  <button onClick={() => { setTexte(""); setResult(null); try { localStorage.removeItem(LS_KEY); } catch {} }}
                    style={{ background: "transparent", border: `1px solid ${CI.border}`, borderRadius: 8, padding: "7px 14px", fontSize: 12, color: CI.muted, cursor: "pointer", fontWeight: 600 }}>
                    Effacer
                  </button>
                )}
                <button onClick={analyser} disabled={loading || !texte.trim()}
                  className="btn-primary" style={{ padding: "8px 24px" }}>
                  {loading ? (
                    <span key="loading" style={{ display: "flex", alignItems: "center", gap: 7 }}>
                      <span style={{ width: 13, height: 13, border: "2px solid rgba(255,255,255,.4)", borderTopColor: "#fff", borderRadius: "50%", animation: "spin .7s linear infinite", display: "inline-block" }} />
                      <span>Analyse…</span>
                    </span>
                  ) : (
                    <span key="idle" style={{ display: "flex", alignItems: "center", gap: 7 }}>
                      <Zap size={14} /><span>Analyser</span>
                    </span>
                  )}
                </button>
              </div>
            </div>
          </div>

          {error && (
            <div style={{ marginTop: 16, color: "#8B1A1A", background: "#FEF0F0", border: "1.5px solid #F5AAAA", padding: 14, borderRadius: 12, fontSize: 13, animation: "fadeUp .2s ease" }}>
              {error}
            </div>
          )}

          {/* Résultat */}
          {result && cfg && (
            <div style={{ marginTop: 24, background: cfg.bg, border: `2px solid ${cfg.border}`, borderRadius: 20, padding: 26, boxShadow: "0 8px 32px rgba(0,0,0,.07)", animation: "fadeUp .35s cubic-bezier(.22,1,.36,1) both" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 4, flexWrap: "wrap", gap: 8 }}>
                <SectionTitle>Résultat de l'analyse</SectionTitle>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  {result.modele === "bert" ? (
                    <span style={{ fontSize: 10, fontWeight: 800, background: "linear-gradient(135deg,#7C3AED,#A855F7)", color: "#fff", borderRadius: 99, padding: "3px 10px", display: "inline-flex", alignItems: "center", gap: 5 }}>
                      <Sparkles size={10} /> CamemBERT IA
                    </span>
                  ) : result.modele === "afro" ? (
                    <span style={{ fontSize: 10, fontWeight: 800, background: "linear-gradient(135deg,#0F766E,#14B8A6)", color: "#fff", borderRadius: 99, padding: "3px 10px", display: "inline-flex", alignItems: "center", gap: 5 }}>
                      <Brain size={10} /> AfroXLMR
                    </span>
                  ) : (
                    <span style={{ fontSize: 10, fontWeight: 800, background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", borderRadius: 99, padding: "3px 10px", display: "inline-flex", alignItems: "center", gap: 5 }}>
                      <Cpu size={10} /> SVM + TF-IDF
                    </span>
                  )}
                  <span style={{ fontSize: 10, color: CI.muted, background: CI.bg, border: `1px solid ${CI.border}`, borderRadius: 99, padding: "3px 10px", display: "inline-flex", alignItems: "center", gap: 5 }}>
                    <History size={10} /> Conservé entre les pages
                  </span>
                </div>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr auto", gap: 20, alignItems: "start", marginTop: 16 }}>
                {/* Sentiment principal */}
                <div style={{ background: "rgba(255,255,255,.65)", border: `1px solid ${cfg.border}`, borderRadius: 16, padding: 20 }}>
                  <div style={{ fontSize: 48, marginBottom: 8, lineHeight: 1 }}>{cfg.emoji}</div>
                  <div style={{ fontSize: 28, fontWeight: 900, color: cfg.color, letterSpacing: "-.5px", marginBottom: 10 }}>
                    {result.sentiment}
                  </div>
                  <SentimentBadge sentiment={result.sentiment} confiance={result.confiance} />
                </div>
                {/* Score confiance */}
                {result.confiance != null && (
                  <div style={{ background: "rgba(255,255,255,.65)", border: `1px solid ${cfg.border}`, borderRadius: 16, padding: 20, textAlign: "center", minWidth: 160 }}>
                    <div style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 8 }}>
                      {result.modele === "bert" ? "Confiance BERT" : result.modele === "afro" ? "Confiance AfroXLMR" : "Confiance ML"}
                    </div>
                    <div style={{ fontSize: 42, fontWeight: 900, color: cfg.color, lineHeight: 1, marginBottom: 12 }}>
                      {result.confiance.toFixed(1)}<span style={{ fontSize: 18 }}>%</span>
                    </div>
                    <ConfidenceBar value={result.confiance} color={cfg.color} />
                  </div>
                )}
              </div>
              {/* Textes */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginTop: 16 }}>
                {[
                  { label: "Texte original", val: result.texte, italic: false },
                  { label: result.modele === "bert" ? "Traitement BERT (texte brut)" : "Texte nettoyé (NLP)", val: result.texte_nettoye || result.texte || "—", italic: result.modele !== "bert" },
                ].map(({ label, val, italic }) => (
                  <div key={label} style={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 12, padding: 14 }}>
                    <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 6 }}>{label}</div>
                    <div style={{ fontSize: 13, color: CI.text, lineHeight: 1.7, fontStyle: italic ? "italic" : "normal" }}>{val}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── ONGLET NOTATION MANUELLE ── */}
      {onglet === "notation" && (
        <div style={{ animation: "fadeUp .25s ease both" }}>

          {/* Description */}
          <div style={{ background: "linear-gradient(135deg,rgba(232,114,10,.08),rgba(0,154,68,.06))", border: `1px solid ${CI.border}`, borderRadius: 14, padding: "14px 18px", marginBottom: 22, display: "flex", gap: 12, alignItems: "flex-start" }}>
            <Tag size={22} color={CI.orange} />
            <div>
              <div style={{ fontWeight: 800, fontSize: 14, color: CI.dark, marginBottom: 3 }}>Annotation manuelle</div>
              <div style={{ fontSize: 12, color: CI.muted, lineHeight: 1.6 }}>
                Écrivez ou collez un avis, choisissez le bon sentiment, puis enregistrez. La base de données mémorise vos corrections pour améliorer le modèle.
              </div>
            </div>
          </div>

          {/* Ajouts rapides */}
          <div style={{ marginBottom: 18 }}>
            <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 10 }}>Ajouts rapides</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {EXEMPLES.map((ex, i) => (
                <button key={i}
                  onClick={() => { setAnnotTexte(ex.texte); setAnnotResult(null); setTimeout(() => annotRef.current?.focus(), 50); }}
                  style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 99, padding: "7px 16px", fontSize: 12, fontWeight: 700, cursor: "pointer", boxShadow: "0 3px 10px rgba(232,114,10,.3)", transition: "transform .15s, box-shadow .15s" }}
                  onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-2px)"; e.currentTarget.style.boxShadow = "0 6px 18px rgba(232,114,10,.45)"; }}
                  onMouseLeave={e => { e.currentTarget.style.transform = ""; e.currentTarget.style.boxShadow = "0 3px 10px rgba(232,114,10,.3)"; }}>
                  {ex.label}
                </button>
              ))}
            </div>
          </div>

          {/* Textarea */}
          <div style={{ position: "relative", borderRadius: 14, border: `2px solid ${annotFocused ? CI.orange : CI.border}`, background: "rgba(255,255,255,.6)", boxShadow: annotFocused ? "0 0 0 3px rgba(232,114,10,.1)" : "none", transition: "border-color .2s, box-shadow .2s", overflow: "hidden", marginBottom: 20 }}>
            <div style={{ padding: "10px 16px 0" }}>
              <div style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", textTransform: "uppercase", color: annotFocused ? CI.orange : CI.muted, transition: "color .2s" }}>Texte de l'avis</div>
            </div>
            <textarea ref={annotRef}
              value={annotTexte} onChange={e => { setAnnotTexte(e.target.value); setAnnotResult(null); }}
              onFocus={() => setAnnotFocused(true)} onBlur={() => setAnnotFocused(false)}
              placeholder="Collez ou tapez l'avis client à annoter…"
              rows={5} style={{ width: "100%", border: "none", background: "transparent", resize: "vertical", padding: "8px 16px 12px", fontSize: 14, lineHeight: 1.7, outline: "none", fontFamily: "'Plus Jakarta Sans',sans-serif", color: CI.text }} />
            <div style={{ padding: "6px 14px 10px", borderTop: `1px solid ${CI.border}`, display: "flex", justifyContent: "space-between", alignItems: "center", background: "rgba(255,255,255,.4)" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ width: 80, height: 4, background: "#EDE0C8", borderRadius: 99, overflow: "hidden" }}>
                  <div style={{ width: `${charPctA}%`, height: "100%", background: charPctA > 80 ? CI.red : CI.orange, borderRadius: 99, transition: "width .3s" }} />
                </div>
                <span style={{ fontSize: 10, color: CI.muted }}>{annotTexte.length} car.</span>
              </div>
              {annotTexte.length > 0 && (
                <button onClick={() => { setAnnotTexte(""); setAnnotResult(null); setLabelSelect(null); setAnnotStars(0); }}
                  style={{ background: "transparent", border: `1px solid ${CI.border}`, borderRadius: 8, padding: "5px 12px", fontSize: 11, color: CI.muted, cursor: "pointer", fontWeight: 600 }}>
                  Effacer
                </button>
              )}
            </div>
          </div>

          {/* Sélecteur de sentiment */}
          <div style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 12 }}>Choisir le vrai sentiment</div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12 }}>
              {Object.entries(LABEL_CFG).map(([label, c]) => {
                const sel = labelSelect === label;
                return (
                  <button key={label} onClick={() => setLabelSelect(label)}
                    style={{
                      border: `2.5px solid ${sel ? c.color : c.border}`,
                      borderRadius: 16, padding: "18px 12px", cursor: "pointer",
                      background: sel ? c.bg : "rgba(255,255,255,.5)",
                      transition: "all .2s cubic-bezier(.34,1.56,.64,1)",
                      transform: sel ? "scale(1.04)" : "scale(1)",
                      boxShadow: sel ? `0 6px 20px ${c.border}` : "none",
                      display: "flex", flexDirection: "column", alignItems: "center", gap: 8,
                    }}
                    onMouseEnter={e => { if (!sel) { e.currentTarget.style.background = c.bg; e.currentTarget.style.borderColor = c.color; } }}
                    onMouseLeave={e => { if (!sel) { e.currentTarget.style.background = "rgba(255,255,255,.5)"; e.currentTarget.style.borderColor = c.border; } }}>
                    <span style={{ fontSize: 32, lineHeight: 1 }}>{c.emoji}</span>
                    <span style={{ fontWeight: 900, fontSize: 15, color: sel ? c.color : CI.dark }}>{label}</span>
                    {sel && <div style={{ width: 8, height: 8, borderRadius: "50%", background: c.color, boxShadow: `0 0 8px ${c.color}` }} />}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Note optionnelle */}
          <div className="card" style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 12 }}>Note client (optionnel)</div>
            <StarRating value={annotStars} onChange={setAnnotStars} />
          </div>

          {/* Bouton enregistrer */}
          {annotError && <div style={{ background: "#FDECEA", border: "1px solid #F5A8A8", borderRadius: 10, padding: "10px 14px", color: "#7A0000", fontSize: 13, marginBottom: 14 }}>{annotError}</div>}
          <button onClick={annoter} disabled={annotLoading || !annotTexte.trim() || !labelSelect}
            className="btn-primary"
            style={{ width: "100%", padding: "14px", fontSize: 15, fontWeight: 800, marginBottom: 24, opacity: (!annotTexte.trim() || !labelSelect) ? 0.5 : 1 }}>
            {annotLoading
              ? <span key="saving" style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /><span>Enregistrement…</span></span>
              : <span key="save"   style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Save size={16} /><span>Enregistrer l'annotation</span></span>
            }
          </button>

          {/* Résultat annotation */}
          {annotResult && (() => {
            const lcfg = LABEL_CFG[annotResult.label_manuel] || LABEL_CFG.Neutre;
            const mlcfg = LABEL_CFG[annotResult.sentiment_ml] || LABEL_CFG.Neutre;
            const ok = annotResult.concordance;
            return (
              <div style={{ animation: "fadeUp .35s cubic-bezier(.22,1,.36,1) both", marginBottom: 24 }}>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, marginBottom: 14 }}>
                  {/* Label sauvegardé */}
                  <div style={{ background: lcfg.bg, border: `2px solid ${lcfg.border}`, borderRadius: 16, padding: 18, textAlign: "center" }}>
                    <div style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 10 }}>Label enregistré</div>
                    <div style={{ fontSize: 34 }}>{lcfg.emoji}</div>
                    <div style={{ fontWeight: 900, fontSize: 18, color: lcfg.color, marginTop: 6 }}>{annotResult.label_manuel}</div>
                    <div style={{ fontSize: 11, color: CI.muted, marginTop: 4, display: "flex", alignItems: "center", justifyContent: "center", gap: 4 }}><CheckCircle2 size={12} color={CI.green} /> Sauvegardé en base</div>
                  </div>
                  {/* ML prediction */}
                  <div style={{ background: mlcfg.bg, border: `2px solid ${mlcfg.border}`, borderRadius: 16, padding: 18, textAlign: "center" }}>
                    <div style={{ fontSize: 10, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 10 }}>Prédiction ML</div>
                    <div style={{ fontSize: 34 }}>{mlcfg.emoji}</div>
                    <div style={{ fontWeight: 900, fontSize: 18, color: mlcfg.color, marginTop: 6 }}>{annotResult.sentiment_ml}</div>
                    <div style={{ fontSize: 11, color: CI.muted, marginTop: 4 }}>Modèle TF-IDF + SVM</div>
                  </div>
                </div>
                {/* Concordance */}
                <div style={{ borderRadius: 12, padding: "12px 16px", fontWeight: 700, fontSize: 14, textAlign: "center", background: ok ? "#D6F5E3" : "#FEF3DE", color: ok ? "#1A6635" : "#7A4800", border: `1px solid ${ok ? "#8FDAAC" : "#F5CC80"}` }}>
                  <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 7 }}>
                    {ok ? <><CheckCircle2 size={15} /> Le modèle et vous êtes d'accord !</> : <><AlertTriangle size={15} /> Divergence — votre correction est enregistrée pour améliorer le modèle</>}
                  </span>
                </div>
              </div>
            );
          })()}

          {/* Historique */}
          {annotations.length > 0 && (
            <div>
              <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 12 }}>Historique des annotations ({annotations.length})</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {annotations.slice(0, 15).map(a => {
                  const c = LABEL_CFG[a.label] || LABEL_CFG.Neutre;
                  return (
                    <div key={a.id} style={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 12, padding: "10px 14px", display: "flex", alignItems: "center", gap: 12 }}>
                      <span style={{ fontSize: 20 }}>{c.emoji}</span>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ fontSize: 13, color: CI.text, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{a.texte}</div>
                        <div style={{ fontSize: 10, color: CI.muted, marginTop: 2 }}>{a.date || "—"} · {a.source || "annotation_manuelle"}</div>
                      </div>
                      <div style={{ background: c.bg, border: `1px solid ${c.border}`, borderRadius: 99, padding: "3px 10px", fontSize: 11, fontWeight: 700, color: c.color, flexShrink: 0 }}>{a.label}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* ── Réentraînement AfroXLMR ── */}
          <div style={{ marginTop: 24, background: "linear-gradient(135deg,rgba(15,118,110,.07),rgba(20,184,166,.05))", border: "1.5px solid #99F6E4", borderRadius: 18, padding: 24 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              <Brain size={20} color="#0F766E" />
              <span style={{ fontWeight: 900, fontSize: 16, color: "#0F766E" }}>Réentraîner AfroXLMR</span>
              {afroDispo && (
                <span style={{ marginLeft: "auto", background: "#CCFBF1", border: "1px solid #99F6E4", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 700, color: "#0F766E" }}>
                  Modèle disponible
                </span>
              )}
            </div>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7, marginBottom: 18 }}>
              Relance un fine-tuning complet sur le dataset Google Play + tes annotations nouchi.
              Durée : <b>~2h sur CPU</b>. Le modèle est rechargé automatiquement à la fin.
            </p>

            {/* ── Datasets disponibles ── */}
            {afroCsvInfo && (
              <div style={{ background: "rgba(255,255,255,.5)", border: `1px solid #99F6E4`, borderRadius: 12, padding: "12px 16px", marginBottom: 16 }}>
                <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: "#0F766E", marginBottom: 10 }}>
                  Datasets d'entraînement
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                  {[
                    { key: "google_play", nom: "Google Play FR", desc: "Dataset de base" },
                    { key: "nouchi",      nom: "Nouchi CI",      desc: "Expressions ivoiriennes" },
                    { key: "custom",      nom: "CSV personnalisé", desc: "Vos propres données" },
                  ].map(({ key, nom, desc }) => {
                    const d = afroCsvInfo[key];
                    return (
                      <div key={key} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                        <div style={{ width: 8, height: 8, borderRadius: "50%", background: d.existe ? "#0F766E" : "#D1C4A8", flexShrink: 0 }} />
                        <span style={{ fontWeight: 700, fontSize: 12, color: CI.text, minWidth: 140 }}>{nom}</span>
                        <span style={{ fontSize: 11, color: CI.muted }}>{desc}</span>
                        <span style={{ marginLeft: "auto", fontSize: 11, fontWeight: 700, color: d.existe ? "#0F766E" : CI.muted }}>
                          {d.existe ? `${d.lignes} lignes` : "absent"}
                        </span>
                        {key === "custom" && d.existe && (
                          <button onClick={supprimerAfroCsv}
                            style={{ background: "transparent", border: `1px solid #F5A8A8`, borderRadius: 6, padding: "2px 8px", fontSize: 10, color: "#7A0000", cursor: "pointer", fontWeight: 600 }}>
                            Supprimer
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* ── Upload CSV personnalisé ── */}
            <div style={{ marginBottom: 16 }}>
              <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1.5px", textTransform: "uppercase", color: CI.muted, marginBottom: 8 }}>
                Ajouter un fichier d'entraînement (CSV ou Excel Power BI)
              </div>
              <input ref={afroCsvRef} type="file" accept=".csv,.xlsx,.xls" onChange={handleAfroCsvUpload} style={{ display: "none" }} />
              <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
                <button onClick={() => afroCsvRef.current?.click()} disabled={afroCsvLoading}
                  style={{ display: "flex", alignItems: "center", gap: 7, padding: "9px 18px", background: "linear-gradient(135deg,#0F766E,#14B8A6)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 13, cursor: "pointer" }}>
                  {afroCsvLoading ? <Loader2 size={14} style={{ animation: "spin .7s linear infinite" }} /> : <Upload size={14} />}
                  {afroCsvLoading ? "Import…" : "Choisir un fichier"}
                </button>
                <span style={{ fontSize: 11, color: CI.muted }}>
                  Formats acceptés : <code style={{ background: CI.bg, padding: "1px 6px", borderRadius: 4 }}>.csv</code> <code style={{ background: CI.bg, padding: "1px 6px", borderRadius: 4 }}>.xlsx</code> <code style={{ background: CI.bg, padding: "1px 6px", borderRadius: 4 }}>.xls</code> — colonnes : texte + label/score
                </span>
              </div>
              {afroCsvError && <div style={{ marginTop: 8, fontSize: 12, color: "#7A0000", background: "#FDECEA", border: "1px solid #F5A8A8", borderRadius: 8, padding: "8px 12px" }}>{afroCsvError}</div>}
              {afroCsvResult && (
                <div style={{ marginTop: 8, fontSize: 12, color: "#1A6635", background: "#D6F5E3", border: "1px solid #8FDAAC", borderRadius: 8, padding: "8px 12px", display: "flex", alignItems: "center", gap: 6 }}>
                  <CheckCircle2 size={13} /> {afroCsvResult.message} — {JSON.stringify(afroCsvResult.repartition)}
                </div>
              )}
            </div>

            {afroTrainStatut?.erreur && (
              <div style={{ background: "#FDECEA", border: "1px solid #F5A8A8", borderRadius: 10, padding: "10px 14px", color: "#7A0000", fontSize: 13, marginBottom: 14 }}>
                {afroTrainStatut.erreur}
              </div>
            )}

            {/* Statut en cours */}
            {afroTrainStatut?.en_cours && (
              <div style={{ background: "#F0FDFA", border: "1px solid #99F6E4", borderRadius: 10, padding: "12px 16px", marginBottom: 14, display: "flex", alignItems: "center", gap: 10 }}>
                <Loader2 size={16} color="#0F766E" style={{ animation: "spin .7s linear infinite", flexShrink: 0 }} />
                <div>
                  <div style={{ fontWeight: 700, fontSize: 13, color: "#0F766E" }}>Entraînement en cours…</div>
                  <div style={{ fontSize: 11, color: CI.muted, marginTop: 2 }}>{afroTrainStatut.etape} — statut rafraîchi toutes les 30s</div>
                </div>
              </div>
            )}

            {/* Résultats */}
            {afroTrainStatut?.termine && afroTrainStatut?.metrics && (
              <div style={{ background: "#CCFBF1", border: "1px solid #5EEAD4", borderRadius: 10, padding: "12px 16px", marginBottom: 14 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 7, marginBottom: 10 }}>
                  <CheckCircle2 size={16} color="#0F766E" />
                  <span style={{ fontWeight: 800, fontSize: 13, color: "#0F766E" }}>AfroXLMR réentraîné avec succès !</span>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10 }}>
                  {[
                    { label: "Accuracy", value: afroTrainStatut.metrics.accuracy },
                    { label: "F1 Macro", value: afroTrainStatut.metrics.f1_macro },
                    { label: "F1 Best",  value: afroTrainStatut.metrics.best_f1 },
                  ].map(({ label, value }) => (
                    <div key={label} style={{ background: "rgba(255,255,255,.7)", borderRadius: 10, padding: "10px", textAlign: "center" }}>
                      <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 4 }}>{label}</div>
                      <div style={{ fontSize: 24, fontWeight: 900, color: "#0F766E" }}>{value != null ? `${(value * 100).toFixed(1)}%` : "—"}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <button onClick={lancerAfroTrain} disabled={afroTrainLoading}
              style={{
                width: "100%", padding: "13px", fontSize: 14, fontWeight: 800,
                border: "none", borderRadius: 12,
                cursor: afroTrainLoading ? "not-allowed" : "pointer",
                background: afroTrainLoading ? "#D1C4A8" : "linear-gradient(135deg,#0F766E,#14B8A6)",
                color: "#fff",
                boxShadow: afroTrainLoading ? "none" : "0 4px 16px rgba(15,118,110,.3)",
                transition: "all .2s",
              }}>
              {afroTrainLoading
                ? <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /> Entraînement en cours (~2h)…</span>
                : <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Brain size={15} /> Lancer le réentraînement AfroXLMR</span>
              }
            </button>
          </div>

          {/* ── Import en masse ── */}
          <div style={{ marginTop: 28, background: "linear-gradient(135deg,rgba(26,74,122,.06),rgba(124,58,237,.05))", border: `1.5px solid #A5B4C8`, borderRadius: 18, padding: 24 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 4 }}>
              <Upload size={20} color="#1A4A7A" />
              <span style={{ fontWeight: 900, fontSize: 16, color: "#1A4A7A" }}>Import en masse</span>
              <span style={{ marginLeft: "auto", background: "#E8EDF5", border: "1px solid #A5B4C8", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 700, color: "#1A4A7A" }}>
                Sans saisie individuelle
              </span>
            </div>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.6, marginBottom: 16 }}>
              Importez plusieurs avis d'un coup via un fichier CSV <b>(colonnes : texte ; label)</b> ou collez directement vos textes.
            </p>

            {/* Toggle CSV / Texte brut */}
            <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
              {[{ k: "csv", label: "Fichier CSV" }, { k: "texte", label: "Texte brut (un avis par ligne)" }].map(({ k, label }) => (
                <button key={k} onClick={() => { setLotMode(k); setLotRows([]); setLotResult(null); setLotError(null); }}
                  style={{ padding: "7px 18px", borderRadius: 99, border: `2px solid ${lotMode === k ? "#1A4A7A" : CI.border}`, background: lotMode === k ? "#1A4A7A" : "transparent", color: lotMode === k ? "#fff" : CI.muted, fontWeight: 700, fontSize: 12, cursor: "pointer", transition: "all .2s" }}>
                  {label}
                </button>
              ))}
            </div>

            {/* Mode CSV */}
            {lotMode === "csv" && (
              <div>
                <div style={{ display: "flex", gap: 10, alignItems: "center", marginBottom: 12 }}>
                  <input ref={csvInputRef} type="file" accept=".csv,.txt,.xlsx,.xls" onChange={handleCsvFile} style={{ display: "none" }} />
                  <button onClick={() => csvInputRef.current?.click()}
                    style={{ padding: "9px 20px", background: "linear-gradient(135deg,#1A4A7A,#2563EB)", color: "#fff", border: "none", borderRadius: 10, fontWeight: 700, fontSize: 13, cursor: "pointer", display: "flex", alignItems: "center", gap: 7 }}>
                    <Upload size={14} /> Choisir un fichier CSV ou Excel
                  </button>
                  {lotRows.length > 0 && (
                    <span style={{ fontSize: 13, fontWeight: 700, color: "#1A6635" }}>✓ {lotRows.length} ligne(s) détectée(s)</span>
                  )}
                </div>
                <div style={{ fontSize: 11, color: CI.muted, background: "#F5F7FA", borderRadius: 8, padding: "8px 12px", marginBottom: 12 }}>
                  <b>Formats acceptés :</b> CSV (<code>texte;label</code>) ou Excel Power BI (.xlsx/.xls) &nbsp;|&nbsp; Scores numériques (1-5) convertis automatiquement
                </div>
                {/* Prévisualisation */}
                {lotRows.length > 0 && (
                  <div style={{ maxHeight: 180, overflowY: "auto", border: `1px solid ${CI.border}`, borderRadius: 10, background: "#fff", marginBottom: 12 }}>
                    {lotRows.slice(0, 50).map((r, i) => {
                      const c = LABEL_CFG[r.label] || LABEL_CFG.Neutre;
                      return (
                        <div key={i} style={{ display: "flex", alignItems: "center", gap: 10, padding: "7px 12px", borderBottom: i < lotRows.length - 1 ? `1px solid ${CI.border}` : "none" }}>
                          <span style={{ fontSize: 11, color: CI.muted, minWidth: 24 }}>#{i + 1}</span>
                          <span style={{ flex: 1, fontSize: 12, color: CI.text, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{r.texte}</span>
                          <span style={{ background: c.bg, color: c.color, border: `1px solid ${c.border}`, borderRadius: 99, padding: "2px 8px", fontSize: 11, fontWeight: 700, flexShrink: 0 }}>{r.label}</span>
                          <button onClick={() => setLotRows(prev => prev.filter((_, j) => j !== i))} style={{ background: "none", border: "none", cursor: "pointer", color: "#ccc", padding: 2 }}>
                            <Trash2 size={12} />
                          </button>
                        </div>
                      );
                    })}
                    {lotRows.length > 50 && <div style={{ padding: "6px 12px", fontSize: 11, color: CI.muted, textAlign: "center" }}>… et {lotRows.length - 50} lignes de plus</div>}
                  </div>
                )}
              </div>
            )}

            {/* Mode Texte brut */}
            {lotMode === "texte" && (
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
                  <span style={{ fontSize: 12, fontWeight: 700, color: CI.muted }}>Sentiment pour tous :</span>
                  <div style={{ display: "flex", gap: 6 }}>
                    {Object.entries(LABEL_CFG).map(([label, c]) => (
                      <button key={label} onClick={() => setLotLabelDefault(label)}
                        style={{ padding: "5px 14px", borderRadius: 99, border: `2px solid ${lotLabelDefault === label ? c.color : c.border}`, background: lotLabelDefault === label ? c.bg : "transparent", color: lotLabelDefault === label ? c.color : CI.muted, fontWeight: 700, fontSize: 12, cursor: "pointer", transition: "all .15s" }}>
                        {c.emoji} {label}
                      </button>
                    ))}
                  </div>
                </div>
                <textarea
                  value={lotTexteRaw}
                  onChange={e => { setLotTexteRaw(e.target.value); setLotResult(null); }}
                  placeholder={"Un avis par ligne :\nService client rapide et efficace.\nProduit de mauvaise qualité.\nRien d'exceptionnel, correct dans l'ensemble."}
                  rows={7}
                  style={{ width: "100%", border: `2px solid ${CI.border}`, borderRadius: 10, padding: "10px 14px", fontSize: 13, lineHeight: 1.7, outline: "none", resize: "vertical", fontFamily: "'Plus Jakarta Sans',sans-serif", color: CI.text, boxSizing: "border-box" }}
                  onFocus={e => e.target.style.borderColor = "#1A4A7A"}
                  onBlur={e => e.target.style.borderColor = CI.border}
                />
                {lotTexteRaw.trim() && (
                  <div style={{ fontSize: 11, color: CI.muted, marginTop: 4 }}>
                    {lotTexteRaw.split(/\r?\n/).filter(l => l.trim()).length} ligne(s) · Tous labellisés : <b style={{ color: LABEL_CFG[lotLabelDefault]?.color }}>{lotLabelDefault}</b>
                  </div>
                )}
              </div>
            )}

            {/* Erreur / Résultat */}
            {lotError && (
              <div style={{ background: "#FDECEA", border: "1px solid #F5A8A8", borderRadius: 10, padding: "10px 14px", color: "#7A0000", fontSize: 13, marginTop: 12 }}>{lotError}</div>
            )}
            {lotResult && (
              <div style={{ background: "#D6F5E3", border: "1px solid #8FDAAC", borderRadius: 10, padding: "12px 16px", marginTop: 12, display: "flex", alignItems: "center", gap: 10 }}>
                <CheckCircle2 size={18} color="#1A6635" />
                <div>
                  <div style={{ fontWeight: 800, fontSize: 13, color: "#1A6635" }}>{lotResult.message}</div>
                  {lotResult.ignorees > 0 && <div style={{ fontSize: 11, color: "#7A4800", marginTop: 2 }}>{lotResult.ignorees} ligne(s) ignorée(s) (texte vide ou label invalide)</div>}
                </div>
              </div>
            )}

            {/* Bouton importer */}
            <button
              onClick={importerLot}
              disabled={lotLoading || (lotMode === "csv" ? lotRows.length === 0 : !lotTexteRaw.trim())}
              style={{
                width: "100%", marginTop: 14, padding: "12px", fontSize: 14, fontWeight: 800,
                border: "none", borderRadius: 12, cursor: "pointer",
                background: lotLoading ? "#D1C4A8" : "linear-gradient(135deg,#1A4A7A,#2563EB)",
                color: "#fff",
                boxShadow: lotLoading ? "none" : "0 4px 16px rgba(26,74,122,.3)",
                opacity: (lotMode === "csv" ? lotRows.length === 0 : !lotTexteRaw.trim()) ? 0.5 : 1,
                transition: "all .2s",
              }}>
              {lotLoading
                ? <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /> Import en cours…</span>
                : <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}><Upload size={15} /> Importer toutes les annotations</span>
              }
            </button>
          </div>

          {/* ── Boucle d'apprentissage ── */}
          <div style={{ marginTop: 32, background: "linear-gradient(135deg,rgba(26,102,53,.06),rgba(232,114,10,.05))", border: `1.5px solid #8FDAAC`, borderRadius: 18, padding: 24 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              <RefreshCw size={20} color="#1A6635" />
              <span style={{ fontWeight: 900, fontSize: 16, color: "#1A6635" }}>Boucle d'apprentissage</span>
              {annotations.length > 0 && (
                <span style={{ marginLeft: "auto", background: "#D6F5E3", border: "1px solid #8FDAAC", borderRadius: 99, padding: "2px 10px", fontSize: 11, fontWeight: 700, color: "#1A6635" }}>
                  {annotations.length} annotation{annotations.length > 1 ? "s" : ""} disponible{annotations.length > 1 ? "s" : ""}
                </span>
              )}
            </div>
            <p style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7, marginBottom: 18 }}>
              Réentraîne le modèle SVM en fusionnant vos annotations avec le dataset original (annotations pondérées ×8).
              Le nouveau modèle est rechargé en mémoire immédiatement — aucun redémarrage serveur nécessaire.
            </p>

            {retrainError && (
              <div style={{ background: "#FDECEA", border: "1px solid #F5A8A8", borderRadius: 10, padding: "10px 14px", color: "#7A0000", fontSize: 13, marginBottom: 14 }}>
                {retrainError}
              </div>
            )}

            <button onClick={lancerReentrainement} disabled={retrainLoading || false}
              style={{
                width: "100%", padding: "13px", fontSize: 14, fontWeight: 800,
                border: "none", borderRadius: 12, cursor: retrainLoading || false ? "not-allowed" : "pointer",
                background: retrainLoading || false
                  ? "#D1C4A8"
                  : "linear-gradient(135deg,#1A6635,#2E8B57)",
                color: "#fff",
                boxShadow: retrainLoading || false ? "none" : "0 4px 16px rgba(26,102,53,.3)",
                transition: "all .2s",
                opacity: false ? 0.6 : 1,
              }}>
              {retrainLoading
                ? <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                    <Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} />
                    Réentraînement en cours… (peut prendre 30–60 s)
                  </span>
                : <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                    <RefreshCw size={15} /> Réentraîner le modèle avec les annotations
                  </span>
              }
            </button>

            {/* Résultats du réentraînement */}
            {retrainResult && (
              <div style={{ marginTop: 22, animation: "fadeUp .35s cubic-bezier(.22,1,.36,1) both" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 7, marginBottom: 14 }}>
                  <CheckCircle2 size={16} color="#1A6635" />
                  <span style={{ fontWeight: 800, fontSize: 13, color: "#1A6635" }}>
                    Modèle mis à jour — {retrainResult.nb_annotations} annotations + {retrainResult.nb_total - retrainResult.nb_annotations * 8} exemples originaux
                  </span>
                </div>
                {/* Métriques globales */}
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10, marginBottom: 14 }}>
                  {[
                    { label: "F1-Macro", value: retrainResult.f1_macro, color: "#1A6635" },
                    { label: "F1-Weighted", value: retrainResult.f1_weighted, color: "#E8720A" },
                    { label: "Accuracy", value: retrainResult.accuracy, color: "#1A4A7A" },
                  ].map(({ label, value, color }) => (
                    <div key={label} style={{ background: CI.card, border: `1px solid ${CI.border}`, borderRadius: 12, padding: "12px 10px", textAlign: "center" }}>
                      <div style={{ fontSize: 9, fontWeight: 800, letterSpacing: "1px", color: CI.muted, textTransform: "uppercase", marginBottom: 4 }}>{label}</div>
                      <div style={{ fontSize: 26, fontWeight: 900, color, lineHeight: 1 }}>{value}<span style={{ fontSize: 13 }}>%</span></div>
                    </div>
                  ))}
                </div>
                {/* Par classe */}
                {retrainResult.par_classe && (
                  <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                    {Object.entries(retrainResult.par_classe).map(([cls, m]) => {
                      const c = LABEL_CFG[cls] || LABEL_CFG.Neutre;
                      return (
                        <div key={cls} style={{ background: c.bg, border: `1px solid ${c.border}`, borderRadius: 12, padding: "10px 14px", display: "flex", alignItems: "center", gap: 12 }}>
                          <span style={{ fontSize: 22 }}>{c.emoji}</span>
                          <span style={{ fontWeight: 800, fontSize: 13, color: c.color, minWidth: 70 }}>{cls}</span>
                          <div style={{ flex: 1, display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8, fontSize: 12, color: CI.muted }}>
                            <span>F1 <strong style={{ color: c.color }}>{m.f1}%</strong></span>
                            <span>Précision <strong>{m.precision}%</strong></span>
                            <span>Rappel <strong>{m.recall}%</strong></span>
                          </div>
                          <span style={{ fontSize: 10, color: CI.muted, flexShrink: 0 }}>{m.support} ex.</span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

    </div>
  );
}
