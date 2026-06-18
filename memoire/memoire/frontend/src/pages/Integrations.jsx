import { useState, useEffect, useCallback } from "react";
import { CI } from "../theme";
import { getIntegrations, creerIntegration, supprimerIntegration } from "../api";
import {
  Plug, Copy, Check, Trash2, Plus, ChevronDown, ChevronUp,
  Star, MessageCircle, Share2, Globe, Webhook, AlertTriangle,
  RefreshCw, ExternalLink,
} from "lucide-react";

const PLATFORMS = [
  {
    id: "google",
    label: "Google Reviews",
    icon: "🔍",
    color: "#4285F4",
    bg: "#EFF6FF",
    border: "#BFDBFE",
    desc: "Importez automatiquement les avis Google My Business.",
    steps: [
      "Activez l'intégration pour obtenir votre URL webhook.",
      "Dans Google My Business → Notifications → Webhook, collez l'URL.",
      "Chaque nouvel avis sera automatiquement analysé.",
    ],
  },
  {
    id: "whatsapp",
    label: "WhatsApp Business",
    icon: "💬",
    color: "#25D366",
    bg: "#F0FDF4",
    border: "#BBF7D0",
    desc: "Recevez et analysez les messages clients WhatsApp.",
    steps: [
      "Activez l'intégration pour obtenir votre URL webhook.",
      "Dans Meta for Developers → WhatsApp → Configuration, collez l'URL.",
      "Définissez les champs à souscrire : messages.",
    ],
  },
  {
    id: "facebook",
    label: "Facebook / Instagram",
    icon: "📘",
    color: "#1877F2",
    bg: "#EFF6FF",
    border: "#BFDBFE",
    desc: "Analysez les commentaires et avis Facebook & Instagram.",
    steps: [
      "Activez l'intégration pour obtenir votre URL webhook.",
      "Dans Meta for Developers → Webhooks, ajoutez l'URL.",
      "Souscrivez aux champs : feed, ratings.",
    ],
  },
  {
    id: "instagram",
    label: "Instagram Reviews",
    icon: "📸",
    color: "#E1306C",
    bg: "#FDF2F8",
    border: "#FBCFE8",
    desc: "Collectez les mentions et commentaires Instagram.",
    steps: [
      "Activez l'intégration pour obtenir votre URL webhook.",
      "Liez votre compte professionnel Instagram via Meta for Developers.",
      "Configurez l'abonnement webhook pour les mentions.",
    ],
  },
  {
    id: "custom",
    label: "Webhook personnalisé",
    icon: "🔗",
    color: CI.orange,
    bg: "#FDF6EC",
    border: "#E8C99A",
    desc: "Connectez n'importe quelle source via notre API webhook.",
    steps: [
      "Activez l'intégration pour obtenir votre URL webhook.",
      'Envoyez un POST JSON avec { "text": "Avis du client" }.',
      'Pour plusieurs avis : { "reviews": [{ "text": "..." }, ...] }.',
    ],
  },
];

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8004";

function useCopy() {
  const [copied, setCopied] = useState(null);
  const copy = (text, key) => {
    navigator.clipboard.writeText(text).then(() => {
      setCopied(key);
      setTimeout(() => setCopied(null), 2000);
    });
  };
  return { copied, copy };
}

function IntegrationCard({ platform, integration, onActivate, onDelete, loading }) {
  const [open, setOpen] = useState(false);
  const { copied, copy } = useCopy();
  const connected = !!integration;
  const webhookUrl = connected ? `${BASE_URL}/webhook/${integration.webhook_token}` : null;

  return (
    <div style={{
      background: "#fff",
      border: `2px solid ${connected ? platform.border : "#E5E7EB"}`,
      borderRadius: 20,
      overflow: "hidden",
      transition: "box-shadow .2s, transform .2s",
      boxShadow: connected ? `0 4px 24px ${platform.color}22` : "0 2px 8px rgba(0,0,0,.06)",
    }}>
      {/* Header */}
      <div style={{
        padding: "20px 24px",
        background: connected ? platform.bg : "transparent",
        display: "flex", alignItems: "center", gap: 16,
      }}>
        <div style={{
          width: 52, height: 52, borderRadius: 14, flexShrink: 0,
          background: connected ? platform.color : "#F3F4F6",
          display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: 24, boxShadow: connected ? `0 4px 16px ${platform.color}44` : "none",
          transition: "all .2s",
        }}>
          {platform.icon}
        </div>

        <div style={{ flex: 1 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 3 }}>
            <span style={{ fontWeight: 800, fontSize: 15, color: CI.dark }}>{platform.label}</span>
            {connected && (
              <span style={{
                fontSize: 10, fontWeight: 800, color: "#1A6635",
                background: "#D1FAE5", borderRadius: 99, padding: "2px 8px",
                display: "flex", alignItems: "center", gap: 4,
              }}>
                <span style={{ width: 6, height: 6, borderRadius: "50%", background: "#22C55E", display: "inline-block" }} />
                ACTIF
              </span>
            )}
          </div>
          <div style={{ fontSize: 12, color: CI.muted }}>{platform.desc}</div>
          {connected && (
            <div style={{ fontSize: 11, color: platform.color, fontWeight: 700, marginTop: 4 }}>
              {integration.nb_avis_recus} avis reçus
              {integration.derniere_synchro && ` · Dernière synchro : ${integration.derniere_synchro}`}
            </div>
          )}
        </div>

        <div style={{ display: "flex", gap: 8, flexShrink: 0 }}>
          {connected ? (
            <button onClick={() => onDelete(integration.id)} title="Désactiver"
              style={{
                width: 36, height: 36, borderRadius: 10, border: "1.5px solid #FCA5A5",
                background: "#FEF2F2", cursor: "pointer", color: "#DC2626",
                display: "flex", alignItems: "center", justifyContent: "center",
              }}>
              <Trash2 size={15} />
            </button>
          ) : (
            <button onClick={() => onActivate(platform.id)} disabled={loading}
              style={{
                padding: "8px 16px", borderRadius: 10, border: "none",
                background: platform.color, color: "#fff", cursor: loading ? "not-allowed" : "pointer",
                fontSize: 12, fontWeight: 800, display: "flex", alignItems: "center", gap: 6,
                opacity: loading ? 0.6 : 1, transition: "opacity .2s",
              }}>
              <Plus size={14} /> Activer
            </button>
          )}
          <button onClick={() => setOpen(o => !o)}
            style={{
              width: 36, height: 36, borderRadius: 10, border: `1.5px solid ${CI.border}`,
              background: "#fff", cursor: "pointer", color: CI.muted,
              display: "flex", alignItems: "center", justifyContent: "center",
            }}>
            {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
        </div>
      </div>

      {/* Webhook URL */}
      {connected && webhookUrl && (
        <div style={{ padding: "0 24px 16px" }}>
          <div style={{ fontSize: 11, fontWeight: 800, color: CI.muted, textTransform: "uppercase", letterSpacing: "1px", marginBottom: 6 }}>
            URL Webhook
          </div>
          <div style={{
            display: "flex", gap: 8, alignItems: "center",
            background: "#F9FAFB", border: `1.5px solid ${CI.border}`,
            borderRadius: 10, padding: "8px 12px",
          }}>
            <code style={{ flex: 1, fontSize: 11, color: CI.dark, wordBreak: "break-all", fontFamily: "monospace" }}>
              {webhookUrl}
            </code>
            <button onClick={() => copy(webhookUrl, integration.id)}
              style={{
                padding: "5px 10px", borderRadius: 8, border: "none",
                background: copied === integration.id ? "#D1FAE5" : platform.color,
                color: copied === integration.id ? "#1A6635" : "#fff",
                cursor: "pointer", fontSize: 11, fontWeight: 700, flexShrink: 0,
                display: "flex", alignItems: "center", gap: 5, transition: "background .2s",
              }}>
              {copied === integration.id ? <><Check size={12} /> Copié</> : <><Copy size={12} /> Copier</>}
            </button>
          </div>
        </div>
      )}

      {/* Guide d'installation */}
      {open && (
        <div style={{ padding: "0 24px 20px", borderTop: `1px dashed ${CI.border}`, paddingTop: 16 }}>
          <div style={{ fontSize: 12, fontWeight: 800, color: CI.dark, marginBottom: 12, display: "flex", alignItems: "center", gap: 6 }}>
            <Globe size={13} color={platform.color} /> Guide d'installation
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {platform.steps.map((step, i) => (
              <div key={i} style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                <div style={{
                  width: 24, height: 24, borderRadius: "50%", flexShrink: 0,
                  background: platform.color, color: "#fff",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  fontSize: 11, fontWeight: 900,
                }}>
                  {i + 1}
                </div>
                <div style={{ fontSize: 12, color: CI.text, lineHeight: 1.6, paddingTop: 3 }}>{step}</div>
              </div>
            ))}
          </div>

          {/* Format JSON exemple */}
          {platform.id === "custom" && (
            <div style={{ marginTop: 16 }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: CI.muted, marginBottom: 8 }}>Exemple de requête :</div>
              <pre style={{
                background: "#1E1E2E", color: "#CDD6F4", borderRadius: 10,
                padding: "12px 14px", fontSize: 11, overflowX: "auto", margin: 0,
                lineHeight: 1.7, fontFamily: "monospace",
              }}>
{`curl -X POST ${BASE_URL}/webhook/{VOTRE_TOKEN} \\
  -H "Content-Type: application/json" \\
  -d '{
    "reviews": [
      { "text": "Excellent service, très rapide !" },
      { "text": "Produit conforme à la description." },
      { "text": "Déçu, délai de livraison trop long." }
    ]
  }'`}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function Integrations() {
  const [integrations, setIntegrations] = useState([]);
  const [loading, setLoading]           = useState(true);
  const [activating, setActivating]     = useState(false);
  const [error, setError]               = useState(null);
  const [success, setSuccess]           = useState(null);

  const fetchIntegrations = useCallback(() => {
    setLoading(true);
    getIntegrations()
      .then(r => setIntegrations(r.data.integrations || []))
      .catch(() => setError("Impossible de charger les intégrations."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { fetchIntegrations(); }, [fetchIntegrations]);

  const handleActivate = async (platformId) => {
    const platform = PLATFORMS.find(p => p.id === platformId);
    setActivating(true); setError(null);
    try {
      const r = await creerIntegration({ platform: platformId, nom: platform.label });
      setIntegrations(prev => [...prev, r.data]);
      setSuccess(`Intégration ${platform.label} activée avec succès !`);
      setTimeout(() => setSuccess(null), 3000);
    } catch (e) {
      setError(e.response?.data?.detail || "Erreur lors de l'activation.");
    } finally { setActivating(false); }
  };

  const handleDelete = async (id) => {
    try {
      await supprimerIntegration(id);
      setIntegrations(prev => prev.filter(i => i.id !== id));
    } catch {
      setError("Erreur lors de la suppression.");
    }
  };

  const integrationByPlatform = (platformId) =>
    integrations.find(i => i.platform === platformId && i.actif);

  const nbActives = integrations.filter(i => i.actif).length;
  const totalAvis = integrations.reduce((s, i) => s + (i.nb_avis_recus || 0), 0);

  return (
    <div className="page-content">
      {/* En-tête */}
      <div className="page-header" style={{ marginBottom: 28 }}>
        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 4 }}>
              <div style={{
                width: 36, height: 36, borderRadius: 10,
                background: "linear-gradient(135deg,#E8720A,#F89B30)",
                display: "flex", alignItems: "center", justifyContent: "center",
                boxShadow: "0 4px 12px rgba(232,114,10,.3)",
              }}>
                <Plug size={18} color="#fff" />
              </div>
              <h1 style={{ margin: 0 }}>Intégrations</h1>
            </div>
            <p style={{ fontSize: 13, color: CI.muted, margin: 0 }}>
              Connectez vos plateformes pour importer automatiquement les avis clients.
            </p>
          </div>
          <button onClick={fetchIntegrations} disabled={loading}
            style={{
              display: "flex", alignItems: "center", gap: 6,
              padding: "9px 16px", borderRadius: 10, border: `1.5px solid ${CI.border}`,
              background: "#fff", cursor: "pointer", fontSize: 12, fontWeight: 700, color: CI.muted,
            }}>
            <RefreshCw size={13} style={{ animation: loading ? "spin .7s linear infinite" : "none" }} /> Actualiser
          </button>
        </div>
      </div>

      {/* KPI rapides */}
      <div className="kpi-row" style={{ display: "flex", gap: 16, marginBottom: 28, flexWrap: "wrap" }}>
        {[
          { label: "Intégrations actives", val: nbActives, icon: "🔗", color: CI.orange },
          { label: "Avis importés auto.", val: totalAvis, icon: "📥", color: "#009A44" },
          { label: "Plateformes disponibles", val: PLATFORMS.length, icon: "🌐", color: "#7C3AED" },
        ].map(k => (
          <div key={k.label} className="kpi-card" style={{ minWidth: 160 }}>
            <div style={{ fontSize: 24, marginBottom: 6 }}>{k.icon}</div>
            <div style={{ fontSize: 26, fontWeight: 900, color: k.color }}>{k.val}</div>
            <div style={{ fontSize: 11, color: CI.muted, fontWeight: 600 }}>{k.label}</div>
          </div>
        ))}
      </div>

      {/* Messages */}
      {error && (
        <div style={{
          background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 12,
          padding: "10px 16px", marginBottom: 20, fontSize: 13, color: "#8B1A1A",
          fontWeight: 600, display: "flex", alignItems: "center", gap: 8,
        }}>
          <AlertTriangle size={14} /> {error}
        </div>
      )}
      {success && (
        <div style={{
          background: "#E8F8EF", border: "1.5px solid #86EFAC", borderRadius: 12,
          padding: "10px 16px", marginBottom: 20, fontSize: 13, color: "#1A6635",
          fontWeight: 600, display: "flex", alignItems: "center", gap: 8,
        }}>
          <Check size={14} /> {success}
        </div>
      )}

      {/* Cartes intégrations */}
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {PLATFORMS.map(platform => (
          <IntegrationCard
            key={platform.id}
            platform={platform}
            integration={integrationByPlatform(platform.id)}
            onActivate={handleActivate}
            onDelete={handleDelete}
            loading={activating}
          />
        ))}
      </div>

      {/* Note informative */}
      <div style={{
        marginTop: 32, padding: "16px 20px", background: "rgba(232,114,10,.06)",
        border: `1.5px solid rgba(232,114,10,.2)`, borderRadius: 14,
        display: "flex", gap: 12, alignItems: "flex-start",
      }}>
        <Webhook size={18} color={CI.orange} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <div style={{ fontWeight: 800, fontSize: 13, color: CI.dark, marginBottom: 4 }}>
            Comment fonctionnent les webhooks ?
          </div>
          <div style={{ fontSize: 12, color: CI.muted, lineHeight: 1.7 }}>
            Chaque intégration génère une URL unique sécurisée. Lorsqu'un avis est publié sur la plateforme connectée,
            celle-ci envoie automatiquement les données à votre URL webhook. SentimentCI analyse instantanément
            le sentiment et vous envoie une notification en cas d'alerte.
          </div>
        </div>
      </div>
    </div>
  );
}
