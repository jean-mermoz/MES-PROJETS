import axios from "axios";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8004";
const API  = axios.create({ baseURL: BASE });

let _pending = 0;
const emit = () => window.dispatchEvent(new CustomEvent("apiLoading", { detail: { loading: _pending > 0 } }));

API.interceptors.request.use(cfg => {
  if (!cfg._silent) { _pending++; emit(); }
  const token = localStorage.getItem("sentimentci_token");
  if (token) cfg.headers["Authorization"] = `Bearer ${token}`;
  return cfg;
});
let _loggingOut  = false;
let _lastLogout  = 0;

// Ces endpoints sont "silencieux" : un 401 n'entraîne PAS de déconnexion
const SOFT_ENDPOINTS = [
  "/notifications", "/analytics/avancees", "/recommandations",
  "/statistiques", "/alertes", "/themes-negatifs", "/avis",
  "/evolution", "/comparaison-modeles", "/organisations/quota",
];

API.interceptors.response.use(
  res => {
    if (!res.config._silent) { _pending = Math.max(0, _pending - 1); emit(); }
    return res;
  },
  err => {
    if (!err.config?._silent) { _pending = Math.max(0, _pending - 1); emit(); }
    if (err.response?.status === 401 && !_loggingOut) {
      const url = err.config?.url || "";
      const isSoft = SOFT_ENDPOINTS.some(ep => url.includes(ep));
      const cooldownOk = Date.now() - _lastLogout > 8000;
      if (!isSoft && cooldownOk) {
        _loggingOut  = true;
        _lastLogout  = Date.now();
        localStorage.removeItem("sentimentci_token");
        localStorage.removeItem("sentimentci_user");
        localStorage.removeItem("sentimentci_org");
        window.dispatchEvent(new CustomEvent("sentimentci:logout"));
      }
    }
    return Promise.reject(err);
  }
);

// ── Analyse ─────────────────────────────────────────────────────────────────
export const analyserAvis    = (texte, modele = "auto") => API.post("/analyser",     { texte, modele });
export const analyserLot     = (textes, modele = "auto") => API.post("/analyser-lot", { textes, modele });
export const analyserCsv     = (formData) => API.post("/analyser-csv", formData);
export const scraperUrl      = (payload)  => API.post("/scraper-url",  payload);
export const getModelesDispo = ()         => API.get("/modeles/disponibles");

// ── Statistiques ─────────────────────────────────────────────────────────────
export const getStatistiques    = ()                    => API.get("/statistiques",          { _silent: true });
export const getComparaison     = ()                    => API.get("/comparaison-modeles",   { _silent: true });
export const getEvolution       = ()                    => API.get("/evolution",             { _silent: true });
export const getEvolutionFiltre = (debut, fin)          => API.get("/evolution",             { _silent: true, params: { debut, fin } });
export const getAvis            = (sentiment, page = 1, limit = 50) =>
  API.get("/avis", { _silent: true, params: { ...(sentiment && sentiment !== "tous" ? { sentiment } : {}), page, limit } });
export const getAvisUrgents     = (limit = 30)          => API.get("/avis/urgents",          { _silent: true, params: { limit } });
export const supprimerTousAvis  = ()                    => API.delete("/avis");
export const getStatParProduit  = ()                    => API.get("/statistiques/par-produit",        { _silent: true });
export const getStatParRegion   = ()                    => API.get("/statistiques/par-region",         { _silent: true });
export const getStatCroise      = ()                    => API.get("/statistiques/par-produit-region", { _silent: true });
export const getThemesNegatifs  = ()                    => API.get("/themes-negatifs",                 { _silent: true });
export const getAlertes         = ()                    => API.get("/alertes",               { _silent: true });

// ── Annotation & Modèles ─────────────────────────────────────────────────────
export const annoterAvis     = (body)        => API.post("/annoter",      body);
export const annoterLot      = (annotations) => API.post("/annoter-lot",  { annotations });
export const getAnnotations  = ()            => API.get("/annotations");
export const reentrain            = ()  => API.post("/reentrain");
export const reentrainAfroLancer     = ()       => API.post("/reentrain-afro/lancer");
export const reentrainAfroStatut     = ()       => API.get("/reentrain-afro/statut");
export const reentrainAfroCsvInfo    = ()       => API.get("/reentrain-afro/csv-info");
export const reentrainAfroUploadCsv  = (form)  => API.post("/reentrain-afro/upload-csv", form);
export const reentrainAfroSupprimerCsv = ()    => API.delete("/reentrain-afro/upload-csv");

// ── Export & Rapport ─────────────────────────────────────────────────────────
export const downloadPdf        = ()           => API.get("/rapport/pdf",   { responseType: "blob" });
export const exporterExcel      = (sentiment)  => API.get("/export/excel",  { params: sentiment ? { sentiment } : {}, responseType: "blob" });
export const envoyerAlertesEmail = (body)      => API.post("/alertes/envoyer-email", body);

// ── Auth ─────────────────────────────────────────────────────────────────────
export const register = (body) => API.post("/auth/register", body);
export const login    = (body) => { _loggingOut = false; return API.post("/auth/login", body); };
export const getMe    = ()     => API.get("/auth/me");

// ── Organisation ─────────────────────────────────────────────────────────────
export const creerOrganisation  = (nom)          => API.post("/organisations",          { nom });
export const getMonOrg          = ()             => API.get("/organisations/me");
export const rejoindreOrg       = (invite_code)  => API.post("/organisations/rejoindre", { invite_code });
export const getMembres         = ()             => API.get("/organisations/membres");
export const changerRoleMembre  = (userId, role) => API.patch(`/organisations/membres/${userId}`, { role });
export const retirerMembre      = (userId)       => API.delete(`/organisations/membres/${userId}`);
export const onboardingDone     = ()             => API.post("/organisations/onboarding-done");
export const updateOrg          = (nom)          => API.patch("/organisations/me", { nom });

// ── Compte ───────────────────────────────────────────────────────────────────
export const modifierCompte     = (body) => API.patch("/compte",                    body);
export const changerMotDePasse  = (body) => API.post("/compte/changer-mot-de-passe", body);

// ── Clés API ─────────────────────────────────────────────────────────────────
export const getApiKeys       = ()        => API.get("/api-keys");
export const creerApiKey      = (nom)     => API.post("/api-keys", { nom });
export const supprimerApiKey  = (id)      => API.delete(`/api-keys/${id}`);

// ── Notifications ─────────────────────────────────────────────────────────────
export const getNotifications  = ()    => API.get("/notifications",  { _silent: true });
export const lireNotification  = (id)  => API.post(`/notifications/${id}/lire`);
export const lireToutNotif     = ()    => API.post("/notifications/lire-tout");

// ── Intégrations ──────────────────────────────────────────────────────────────
export const getIntegrations       = ()     => API.get("/integrations");
export const creerIntegration      = (body) => API.post("/integrations", body);
export const supprimerIntegration  = (id)   => API.delete(`/integrations/${id}`);

// ── Config alertes & Quota ────────────────────────────────────────────────────
export const getConfigAlertes  = ()     => API.get("/organisations/config-alertes");
export const saveConfigAlertes = (body) => API.patch("/organisations/config-alertes", body);
export const getQuota          = ()     => API.get("/organisations/quota", { _silent: true });

// ── Analytics avancées & Recommandations IA ───────────────────────────────────
export const getAnalyticsAvancees = () => API.get("/analytics/avancees", { _silent: true });
export const getRecommandations   = () => API.get("/recommandations",    { _silent: true });
