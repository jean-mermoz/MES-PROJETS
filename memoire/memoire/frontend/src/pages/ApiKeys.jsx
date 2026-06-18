import { useState, useEffect } from "react";
import { getApiKeys, creerApiKey, supprimerApiKey } from "../api";
import PageHeader from "../components/PageHeader";
import SectionTitle from "../components/SectionTitle";
import { CI } from "../theme";
import { Key, Plus, Copy, Trash2, Loader2, CheckCircle2, AlertCircle, Eye, EyeOff } from "lucide-react";

export default function ApiKeys() {
  const [keys,    setKeys]    = useState([]);
  const [loading, setLoading] = useState(true);
  const [nom,     setNom]     = useState("");
  const [creating,setCreating]= useState(false);
  const [error,   setError]   = useState(null);
  const [newKey,  setNewKey]  = useState(null);   // clé brute affichée une seule fois
  const [copied,  setCopied]  = useState(false);
  const [showKey, setShowKey] = useState(false);

  const charger = () => {
    setLoading(true);
    getApiKeys()
      .then(r => setKeys(r.data.api_keys || []))
      .catch(() => setKeys([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => { charger(); }, []);

  const creer = async () => {
    if (!nom.trim()) return setError("Donnez un nom à cette clé.");
    setCreating(true); setError(null); setNewKey(null);
    try {
      const r = await creerApiKey(nom.trim());
      setNewKey(r.data);
      setNom("");
      charger();
    } catch (e) {
      setError(e.response?.data?.detail || "Erreur création clé.");
    } finally { setCreating(false); }
  };

  const supprimer = async (id) => {
    if (!confirm("Désactiver cette clé ? Les applications utilisant cette clé perdront l'accès.")) return;
    await supprimerApiKey(id).catch(() => {});
    charger();
  };

  const copier = (txt) => {
    navigator.clipboard.writeText(txt).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  };

  return (
    <div className="page-content">
      <PageHeader badge="🔑 Développeurs" title="Clés API" subtitle="Intégrez SentimentCI dans vos applications via REST API" />

      {/* Alerte clé créée */}
      {newKey && (
        <div style={{ background: "#E8F8EF", border: "2px solid #7DD4A6", borderRadius: 16, padding: "20px 24px", marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
            <CheckCircle2 size={18} color="#1A6635" />
            <span style={{ fontWeight: 800, fontSize: 14, color: "#1A6635" }}>Clé "{newKey.nom}" créée avec succès !</span>
          </div>
          <div style={{ background: "rgba(255,255,255,.7)", border: "1px solid #7DD4A6", borderRadius: 12, padding: "12px 16px", marginBottom: 10 }}>
            <div style={{ fontSize: 10, fontWeight: 800, color: "#1A6635", textTransform: "uppercase", letterSpacing: "1px", marginBottom: 6 }}>Votre clé API (copiez-la maintenant, elle ne sera plus visible)</div>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <code style={{ flex: 1, fontSize: 12, fontFamily: "monospace", color: CI.dark, wordBreak: "break-all" }}>
                {showKey ? newKey.raw_key : "•".repeat(40)}
              </code>
              <button onClick={() => setShowKey(o => !o)} style={{ background: "none", border: "none", cursor: "pointer", padding: 4 }}>
                {showKey ? <EyeOff size={16} color="#1A6635" /> : <Eye size={16} color="#1A6635" />}
              </button>
              <button onClick={() => copier(newKey.raw_key)}
                style={{ background: copied ? "#1A6635" : "rgba(26,102,53,.15)", border: "none", borderRadius: 8, padding: "6px 14px", color: copied ? "#fff" : "#1A6635", fontWeight: 700, fontSize: 12, cursor: "pointer", display: "flex", alignItems: "center", gap: 6, transition: "all .2s", flexShrink: 0 }}>
                {copied ? <><CheckCircle2 size={13} /> Copié !</> : <><Copy size={13} /> Copier</>}
              </button>
            </div>
          </div>
          <div style={{ fontSize: 12, color: "#1A6635", display: "flex", alignItems: "center", gap: 6 }}>
            <AlertCircle size={13} /> Utilisez cette clé dans le header <code style={{ fontFamily: "monospace", background: "rgba(0,0,0,.07)", padding: "1px 6px", borderRadius: 4 }}>X-API-Key: {newKey.key_prefix}...</code>
          </div>
        </div>
      )}

      {/* Créer une clé */}
      <div className="card" style={{ marginBottom: 24 }}>
        <SectionTitle>Créer une nouvelle clé API</SectionTitle>
        <div style={{ display: "flex", gap: 12, marginTop: 12 }}>
          <input value={nom} onChange={e => setNom(e.target.value)} onKeyDown={e => e.key === "Enter" && creer()}
            placeholder="Nom de la clé (ex : Mon App Mobile, Webhook Prod…)"
            style={{ flex: 1, padding: "10px 14px", borderRadius: 10, border: `1.5px solid ${CI.border}`, fontSize: 14, outline: "none" }}
            onFocus={e => e.target.style.borderColor = CI.orange}
            onBlur={e => e.target.style.borderColor = CI.border} />
          <button onClick={creer} disabled={creating || !nom.trim()}
            style={{ background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 10, padding: "10px 20px", fontWeight: 700, fontSize: 14, cursor: creating || !nom.trim() ? "not-allowed" : "pointer", display: "flex", alignItems: "center", gap: 7, opacity: !nom.trim() ? 0.6 : 1 }}>
            {creating ? <Loader2 size={15} style={{ animation: "spin .7s linear infinite" }} /> : <Plus size={15} />}
            Créer
          </button>
        </div>
        {error && <div style={{ marginTop: 10, color: "#8B1A1A", fontSize: 13 }}>{error}</div>}
      </div>

      {/* Liste des clés */}
      <div className="card" style={{ padding: 0, overflow: "hidden" }}>
        <div style={{ padding: "16px 20px", borderBottom: `1px solid ${CI.border}` }}>
          <SectionTitle>Clés actives ({keys.length})</SectionTitle>
        </div>
        {loading ? (
          <div style={{ padding: 32, textAlign: "center", color: CI.muted }}>
            <Loader2 size={28} style={{ margin: "0 auto 8px", display: "block", animation: "spin .7s linear infinite" }} />
            Chargement…
          </div>
        ) : keys.length === 0 ? (
          <div style={{ padding: 32, textAlign: "center", color: CI.muted }}>
            <Key size={36} style={{ margin: "0 auto 10px", display: "block", opacity: .3 }} />
            <div style={{ fontWeight: 700, marginBottom: 4 }}>Aucune clé API</div>
            <div style={{ fontSize: 12 }}>Créez une clé pour intégrer SentimentCI dans vos applications.</div>
          </div>
        ) : (
          <div className="table-scroll">
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ background: CI.bg }}>
                  {["Nom", "Préfixe", "Requêtes", "Créée le", "Dernière utilisation", ""].map(h => (
                    <th key={h} style={{ padding: "10px 16px", textAlign: "left", color: CI.muted, fontSize: 9, fontWeight: 800, textTransform: "uppercase", letterSpacing: "1px" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {keys.map((k, i) => (
                  <tr key={k.id} style={{ borderTop: `1px solid ${CI.border}` }}>
                    <td style={{ padding: "12px 16px", fontWeight: 700, color: CI.text }}>{k.nom}</td>
                    <td style={{ padding: "12px 16px" }}>
                      <code style={{ fontFamily: "monospace", fontSize: 12, background: CI.bg, padding: "3px 8px", borderRadius: 6, color: CI.dark }}>{k.key_prefix}…</code>
                    </td>
                    <td style={{ padding: "12px 16px", color: CI.muted, fontWeight: 600 }}>{k.nb_requetes.toLocaleString()}</td>
                    <td style={{ padding: "12px 16px", color: CI.muted }}>{k.created_at || "—"}</td>
                    <td style={{ padding: "12px 16px", color: CI.muted }}>{k.derniere_utilisation || "Jamais"}</td>
                    <td style={{ padding: "12px 16px" }}>
                      <button onClick={() => supprimer(k.id)}
                        style={{ background: "#FEF0F0", border: "1px solid #F5AAAA", borderRadius: 8, padding: "5px 10px", color: "#8B1A1A", cursor: "pointer", display: "flex", alignItems: "center", gap: 5, fontSize: 12, fontWeight: 700 }}>
                        <Trash2 size={12} /> Supprimer
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Documentation rapide */}
      <div className="card" style={{ marginTop: 24, background: "#1E1E2E", color: "#E2E8F0" }}>
        <SectionTitle style={{ color: "#94A3B8" }}>Utilisation de l'API</SectionTitle>
        <div style={{ marginTop: 12, fontFamily: "monospace", fontSize: 12, lineHeight: 2 }}>
          <div style={{ color: "#94A3B8", marginBottom: 6 }}># Analyser un avis avec votre clé API</div>
          <div><span style={{ color: "#38BDF8" }}>curl</span> -X POST <span style={{ color: "#86EFAC" }}>"http://votre-api/analyser"</span> \</div>
          <div style={{ paddingLeft: 16 }}>-H <span style={{ color: "#86EFAC" }}>"X-API-Key: sci_votre_cle"</span> \</div>
          <div style={{ paddingLeft: 16 }}>-H <span style={{ color: "#86EFAC" }}>"Content-Type: application/json"</span> \</div>
          <div style={{ paddingLeft: 16 }}>-d <span style={{ color: "#86EFAC" }}>'&#123;"texte": "Très bon produit !"&#125;'</span></div>
        </div>
      </div>
    </div>
  );
}
