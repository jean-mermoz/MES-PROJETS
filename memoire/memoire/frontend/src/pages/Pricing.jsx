import { CI } from "../theme";
import { CheckCircle2, ArrowLeft, Zap } from "lucide-react";

const PLANS = [
  {
    nom: "Gratuit",
    prix: "0",
    devise: "FCFA",
    periode: "/mois",
    desc: "Pour découvrir SentimentCI",
    color: CI.muted,
    gradient: "linear-gradient(135deg,#F5F5F5,#E8E8E8)",
    border: "#D1D5DB",
    features: [
      "100 analyses / mois",
      "1 utilisateur",
      "Dashboard basique",
      "Export CSV",
      "Support communautaire",
    ],
    nonInclus: ["API publique", "Intégrations", "Alertes email", "Support prioritaire"],
    cta: "Commencer gratuitement",
    ctaStyle: { background: "#374151", color: "#fff" },
  },
  {
    nom: "Pro",
    prix: "25 000",
    devise: "FCFA",
    periode: "/mois",
    desc: "Pour les PME en croissance",
    color: "#7C3AED",
    gradient: "linear-gradient(135deg,#7C3AED,#9333EA)",
    border: "#7C3AED",
    featured: true,
    features: [
      "5 000 analyses / mois",
      "5 utilisateurs",
      "Dashboard complet",
      "Export CSV & Excel",
      "API publique + clés API",
      "Alertes email automatiques",
      "Rapport PDF personnalisé",
      "Support prioritaire 24h",
    ],
    nonInclus: ["Utilisateurs illimités", "SLA garanti"],
    cta: "Essayer 14 jours gratuits",
    ctaStyle: { background: "linear-gradient(135deg,#7C3AED,#9333EA)", color: "#fff" },
  },
  {
    nom: "Entreprise",
    prix: "Sur devis",
    devise: "",
    periode: "",
    desc: "Pour les grandes organisations",
    color: CI.orange,
    gradient: "linear-gradient(135deg,#E8720A,#F89B30)",
    border: CI.orange,
    features: [
      "Analyses illimitées",
      "Utilisateurs illimités",
      "Toutes les fonctionnalités Pro",
      "Intégrations personnalisées",
      "SLA 99.9% garanti",
      "Onboarding dédié",
      "Compte manager attitré",
      "Formation équipe incluse",
    ],
    nonInclus: [],
    cta: "Contacter l'équipe",
    ctaStyle: { background: "linear-gradient(135deg,#E8720A,#F89B30)", color: "#fff" },
  },
];

const FAQ = [
  { q: "Puis-je changer de plan à tout moment ?", r: "Oui, vous pouvez upgrader ou downgrader votre plan à tout moment depuis les paramètres de votre compte." },
  { q: "Que se passe-t-il si je dépasse ma limite ?", r: "Sur le plan Gratuit, les analyses sont temporairement suspendues. Sur Pro, nous vous prévenons et vous pouvez acheter des analyses supplémentaires." },
  { q: "L'API est-elle incluse dans le plan Pro ?", r: "Oui, le plan Pro inclut l'accès complet à l'API REST avec la gestion des clés API." },
  { q: "Comment fonctionne l'essai gratuit de 14 jours ?", r: "Aucune carte bancaire requise. Vous avez 14 jours pour tester toutes les fonctionnalités Pro. À la fin, vous pouvez souscrire ou basculer sur le plan Gratuit." },
];

export default function Pricing({ onBack }) {
  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(175deg,#FDF6EC,#F5E4C5)", padding: "40px 24px" }}>
      <div style={{ maxWidth: 1100, margin: "0 auto" }}>

        {/* Bouton retour */}
        {onBack && (
          <button onClick={onBack}
            style={{ display: "flex", alignItems: "center", gap: 7, background: "none", border: "none", cursor: "pointer", color: CI.muted, fontWeight: 700, fontSize: 14, marginBottom: 32 }}>
            <ArrowLeft size={16} /> Retour à la connexion
          </button>
        )}

        {/* En-tête */}
        <div style={{ textAlign: "center", marginBottom: 48 }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: "rgba(232,114,10,.1)", border: "1px solid rgba(232,114,10,.3)", borderRadius: 99, padding: "6px 16px", marginBottom: 16 }}>
            <Zap size={14} color={CI.orange} />
            <span style={{ fontSize: 12, fontWeight: 800, color: CI.orange }}>TARIFS SIMPLES ET TRANSPARENTS</span>
          </div>
          <h1 style={{ fontSize: 36, fontWeight: 900, color: CI.dark, marginBottom: 12 }}>
            Analysez vos avis clients<br />à votre rythme
          </h1>
          <p style={{ color: CI.muted, fontSize: 16, maxWidth: 500, margin: "0 auto" }}>
            SentimentCI s'adapte à votre taille. Commencez gratuitement, montez en puissance selon vos besoins.
          </p>
        </div>

        {/* Cartes de plans */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: 24, marginBottom: 64 }}>
          {PLANS.map((plan) => (
            <div key={plan.nom} style={{
              background: "#fff",
              border: `2px solid ${plan.featured ? plan.border : "#E5E7EB"}`,
              borderRadius: 24,
              padding: "32px 28px",
              position: "relative",
              boxShadow: plan.featured ? `0 20px 60px rgba(124,58,237,.2)` : "0 4px 16px rgba(0,0,0,.06)",
              transform: plan.featured ? "scale(1.03)" : "scale(1)",
              transition: "transform .2s",
            }}>
              {plan.featured && (
                <div style={{ position: "absolute", top: -14, left: "50%", transform: "translateX(-50%)", background: plan.gradient, color: "#fff", borderRadius: 99, padding: "5px 20px", fontSize: 11, fontWeight: 900, letterSpacing: "1px", whiteSpace: "nowrap" }}>
                  LE PLUS POPULAIRE
                </div>
              )}

              {/* Header plan */}
              <div style={{ marginBottom: 24 }}>
                <div style={{ fontSize: 13, fontWeight: 800, color: plan.color, textTransform: "uppercase", letterSpacing: "1px", marginBottom: 8 }}>{plan.nom}</div>
                <div style={{ display: "flex", alignItems: "baseline", gap: 4, marginBottom: 6 }}>
                  <span style={{ fontSize: plan.prix === "Sur devis" ? 24 : 36, fontWeight: 900, color: CI.dark }}>{plan.prix}</span>
                  {plan.devise && <span style={{ fontSize: 14, color: CI.muted, fontWeight: 600 }}>{plan.devise}{plan.periode}</span>}
                </div>
                <div style={{ fontSize: 13, color: CI.muted }}>{plan.desc}</div>
              </div>

              {/* CTA */}
              <button style={{ width: "100%", padding: "13px", border: "none", borderRadius: 12, fontWeight: 800, fontSize: 14, cursor: "pointer", marginBottom: 24, ...plan.ctaStyle, boxShadow: plan.featured ? `0 6px 20px rgba(124,58,237,.35)` : "none" }}>
                {plan.cta}
              </button>

              {/* Features */}
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {plan.features.map(f => (
                  <div key={f} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 13, color: CI.text }}>
                    <CheckCircle2 size={15} color={plan.color} style={{ flexShrink: 0 }} />
                    {f}
                  </div>
                ))}
                {plan.nonInclus.map(f => (
                  <div key={f} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 13, color: "#9CA3AF", textDecoration: "line-through" }}>
                    <div style={{ width: 15, height: 15, borderRadius: "50%", border: "2px solid #D1D5DB", flexShrink: 0 }} />
                    {f}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* FAQ */}
        <div style={{ maxWidth: 700, margin: "0 auto" }}>
          <h2 style={{ fontSize: 24, fontWeight: 900, color: CI.dark, textAlign: "center", marginBottom: 32 }}>Questions fréquentes</h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {FAQ.map(({ q, r }) => (
              <div key={q} style={{ background: "#fff", borderRadius: 16, padding: "20px 24px", border: `1px solid ${CI.border}` }}>
                <div style={{ fontWeight: 800, fontSize: 14, color: CI.dark, marginBottom: 8 }}>{q}</div>
                <div style={{ fontSize: 13, color: CI.muted, lineHeight: 1.7 }}>{r}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div style={{ textAlign: "center", marginTop: 48, color: CI.muted, fontSize: 12 }}>
          SentimentCI · Plateforme NLP & ML · Côte d'Ivoire 🇨🇮
        </div>
      </div>
    </div>
  );
}
