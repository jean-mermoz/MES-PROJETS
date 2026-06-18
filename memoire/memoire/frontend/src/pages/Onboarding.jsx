import { useState } from "react";
import { onboardingDone } from "../api";
import { CI } from "../theme";
import { Upload, Search, Users, Bell, ArrowRight, CheckCircle2, Loader2 } from "lucide-react";

const ETAPES = [
  {
    icon: "🎉",
    titre: "Bienvenue sur SentimentCI !",
    desc: "Votre plateforme d'analyse de sentiment est prête. Voici ce que vous pouvez faire en 4 étapes.",
    action: null,
  },
  {
    icon: "📂",
    titre: "Importer vos premiers avis",
    desc: "Uploadez un fichier CSV avec vos avis clients ou collez-en directement dans l'analyse manuelle. SentimentCI détectera automatiquement les colonnes.",
    action: { label: "Aller à Analyse CSV", page: "csv" },
    Icon: Upload,
  },
  {
    icon: "🔍",
    titre: "Analyser et comprendre",
    desc: "Consultez le Dashboard pour voir vos KPIs, les alertes automatiques et la répartition des sentiments en temps réel.",
    action: { label: "Voir le Dashboard", page: "dashboard" },
    Icon: Search,
  },
  {
    icon: "👥",
    titre: "Inviter votre équipe",
    desc: "Partagez votre code d'invitation pour que vos collègues rejoignent l'organisation et accèdent aux données.",
    action: null,
    Icon: Users,
  },
  {
    icon: "🔔",
    titre: "Configurer les alertes",
    desc: "SentimentCI surveille automatiquement votre satisfaction. Vous serez notifié dès qu'un problème est détecté.",
    action: null,
    Icon: Bell,
  },
];

export default function Onboarding({ user, org, onDone }) {
  const [etape,   setEtape]   = useState(0);
  const [loading, setLoading] = useState(false);

  const terminer = async () => {
    setLoading(true);
    try { await onboardingDone(); } catch {}
    onDone();
  };

  const e = ETAPES[etape];
  const isLast = etape === ETAPES.length - 1;

  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(135deg,#FDF6EC,#F5E4C5)", display: "flex", alignItems: "center", justifyContent: "center", padding: 24 }}>
      <div style={{ width: "100%", maxWidth: 520 }}>
        {/* Barre de progression */}
        <div style={{ display: "flex", gap: 8, marginBottom: 32 }}>
          {ETAPES.map((_, i) => (
            <div key={i} style={{ flex: 1, height: 4, borderRadius: 99, background: i <= etape ? CI.orange : "#EDE0C8", transition: "background .3s" }} />
          ))}
        </div>

        {/* Carte principale */}
        <div style={{ background: "#fff", borderRadius: 24, padding: "40px 36px", boxShadow: "0 12px 48px rgba(0,0,0,.1)", textAlign: "center" }}>
          <div style={{ fontSize: 56, marginBottom: 20, lineHeight: 1, animation: "fadeUp .4s ease both" }}>{e.icon}</div>
          <h2 style={{ fontSize: 24, fontWeight: 900, color: CI.dark, marginBottom: 12 }}>{e.titre}</h2>
          <p style={{ color: CI.muted, fontSize: 14, lineHeight: 1.8, marginBottom: 28 }}>{e.desc}</p>

          {etape === 3 && org?.invite_code && (
            <div style={{ background: "linear-gradient(135deg,rgba(232,114,10,.08),rgba(0,154,68,.06))", border: `1.5px solid ${CI.border}`, borderRadius: 16, padding: "16px 20px", marginBottom: 24 }}>
              <div style={{ fontSize: 12, color: CI.muted, marginBottom: 8, fontWeight: 700 }}>CODE D'INVITATION DE VOTRE ORGANISATION</div>
              <div style={{ fontSize: 28, fontWeight: 900, color: CI.orange, letterSpacing: 6 }}>{org.invite_code}</div>
              <div style={{ fontSize: 12, color: CI.muted, marginTop: 6 }}>Partagez ce code avec vos collègues</div>
            </div>
          )}

          <div style={{ display: "flex", gap: 12, justifyContent: "center" }}>
            {etape > 0 && (
              <button onClick={() => setEtape(e => e - 1)}
                style={{ padding: "12px 24px", border: `2px solid ${CI.border}`, borderRadius: 12, background: "transparent", color: CI.muted, fontWeight: 700, fontSize: 14, cursor: "pointer" }}>
                Retour
              </button>
            )}
            {isLast ? (
              <button onClick={terminer} disabled={loading}
                style={{ padding: "12px 32px", background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 12, fontWeight: 800, fontSize: 15, cursor: "pointer", display: "flex", alignItems: "center", gap: 8 }}>
                {loading
                  ? <><Loader2 size={16} style={{ animation: "spin .7s linear infinite" }} /> Chargement…</>
                  : <><CheckCircle2 size={16} /> Commencer à analyser</>}
              </button>
            ) : (
              <button onClick={() => setEtape(e => e + 1)}
                style={{ padding: "12px 28px", background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff", border: "none", borderRadius: 12, fontWeight: 800, fontSize: 15, cursor: "pointer", display: "flex", alignItems: "center", gap: 8 }}>
                Suivant <ArrowRight size={16} />
              </button>
            )}
          </div>
        </div>

        {/* Indicateurs */}
        <div style={{ display: "flex", justifyContent: "center", gap: 8, marginTop: 20 }}>
          {ETAPES.map((_, i) => (
            <button key={i} onClick={() => setEtape(i)}
              style={{ width: i === etape ? 24 : 8, height: 8, borderRadius: 99, background: i === etape ? CI.orange : "#EDE0C8", border: "none", cursor: "pointer", transition: "all .3s" }} />
          ))}
        </div>

        <div style={{ textAlign: "center", marginTop: 16 }}>
          <button onClick={terminer}
            style={{ background: "none", border: "none", cursor: "pointer", fontSize: 13, color: CI.muted, fontWeight: 600 }}>
            Passer l'introduction →
          </button>
        </div>
      </div>
    </div>
  );
}
