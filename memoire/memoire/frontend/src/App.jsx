import { useState, useEffect, Component, useRef } from "react";
import { getMe } from "./api";
import Sidebar from "./components/Sidebar";
import BearLoading from "./components/BearLoading";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import AnalyseManuelle from "./pages/AnalyseManuelle";
import AnalyseLot from "./pages/AnalyseLot";
import AnalyseCsv from "./pages/AnalyseCsv";
import AnalyseScraping from "./pages/AnalyseScraping";
import EvolutionTemporelle from "./pages/EvolutionTemporelle";
import ComparaisonModeles from "./pages/ComparaisonModeles";
import Rapport from "./pages/Rapport";
import AnalyseProduitRegion from "./pages/AnalyseProduitRegion";
import OrgSetup from "./pages/OrgSetup";
import Onboarding from "./pages/Onboarding";
import ApiKeys from "./pages/ApiKeys";
import ParametresCompte from "./pages/ParametresCompte";
import Pricing from "./pages/Pricing";
import Integrations from "./pages/Integrations";
import Recommandations from "./pages/Recommandations";
import AnalyticsAvancees from "./pages/AnalyticsAvancees";
import Themes from "./pages/Themes";

class PageBoundary extends Component {
  constructor(props) { super(props); this.state = { error: null, info: null }; }
  static getDerivedStateFromError(e) { return { error: e }; }
  componentDidCatch(e, info) { this.setState({ info }); }
  componentDidUpdate(prev) { if (prev.pageKey !== this.props.pageKey) this.setState({ error: null, info: null }); }
  render() {
    if (this.state.error) return (
      <div style={{ padding: 32 }}>
        <div style={{ background: "#FEF0F0", border: "1.5px solid #F5AAAA", borderRadius: 14, padding: 24, color: "#8B1A1A" }}>
          <div style={{ fontWeight: 800, fontSize: 16, marginBottom: 8 }}>Erreur dans cette page</div>
          <pre style={{ fontSize: 12, whiteSpace: "pre-wrap", margin: 0 }}>{this.state.error.message}</pre>
        </div>
      </div>
    );
    return this.props.children;
  }
}

const PAGES = {
  dashboard:      Dashboard,
  manuelle:       AnalyseManuelle,
  lot:            AnalyseLot,
  csv:            AnalyseCsv,
  scraping:       AnalyseScraping,
  produit_region: AnalyseProduitRegion,
  evolution:      EvolutionTemporelle,
  comparaison:    ComparaisonModeles,
  rapport:        Rapport,
  api_keys:        ApiKeys,
  integrations:    Integrations,
  parametres:      ParametresCompte,
  recommandations: Recommandations,
  analytics:       AnalyticsAvancees,
  themes:          Themes,
};

function loadAuth() {
  try {
    const raw = localStorage.getItem("sentimentci_user");
    const tok = localStorage.getItem("sentimentci_token");
    const org = localStorage.getItem("sentimentci_org");
    return raw && tok ? { user: JSON.parse(raw), token: tok, org: org ? JSON.parse(org) : null } : null;
  } catch { return null; }
}

export default function App() {
  const [authPage, setAuthPage]   = useState("login");
  const [auth, setAuth]           = useState(loadAuth);
  const [page, setPage]           = useState("dashboard");
  const [loading, setLoading]     = useState(false);
  const [showPricing, setShowPricing] = useState(false);

  useEffect(() => {
    const handler = e => setLoading(e.detail.loading);
    window.addEventListener("apiLoading", handler);
    return () => window.removeEventListener("apiLoading", handler);
  }, []);

  // Synchroniser l'état avec la DB au démarrage (corrige les tokens périmés)
  const syncedRef = useRef(false);
  useEffect(() => {
    if (!auth || syncedRef.current) return;
    syncedRef.current = true;
    getMe()
      .then(r => {
        const fresh = r.data.user;
        const freshOrg = r.data.organisation;
        if (fresh.org_id !== auth.user.org_id || fresh.onboarding_done !== auth.user.onboarding_done) {
          const updatedUser = { ...auth.user, ...fresh };
          localStorage.setItem("sentimentci_user", JSON.stringify(updatedUser));
          if (freshOrg) localStorage.setItem("sentimentci_org", JSON.stringify(freshOrg));
          setAuth(prev => ({ ...prev, user: updatedUser, org: freshOrg || prev.org }));
        }
      })
      .catch(() => {});
  }, [auth]);

  useEffect(() => {
    const handler = () => {
      localStorage.removeItem("sentimentci_user");
      localStorage.removeItem("sentimentci_token");
      localStorage.removeItem("sentimentci_org");
      setAuth(null);
      setAuthPage("login");
    };
    window.addEventListener("sentimentci:logout", handler);
    return () => window.removeEventListener("sentimentci:logout", handler);
  }, []);

  const handleLogin = (user, token, org) => {
    localStorage.setItem("sentimentci_user",  JSON.stringify(user));
    localStorage.setItem("sentimentci_token", token);
    if (org) localStorage.setItem("sentimentci_org", JSON.stringify(org));
    setAuth({ user, token, org: org || null });
    setPage("dashboard");
  };

  const handleLogout = () => {
    localStorage.removeItem("sentimentci_user");
    localStorage.removeItem("sentimentci_token");
    localStorage.removeItem("sentimentci_org");
    setAuth(null);
    setAuthPage("login");
  };

  const handleOrgSetupDone = (org, newToken) => {
    const updatedUser = { ...auth.user, org_id: org.id, onboarding_done: false };
    localStorage.setItem("sentimentci_user", JSON.stringify(updatedUser));
    localStorage.setItem("sentimentci_org",  JSON.stringify(org));
    if (newToken) localStorage.setItem("sentimentci_token", newToken);
    setAuth(prev => ({ ...prev, user: updatedUser, org, token: newToken || prev.token }));
  };

  const handleOnboardingDone = () => {
    const updatedUser = { ...auth.user, onboarding_done: true };
    localStorage.setItem("sentimentci_user", JSON.stringify(updatedUser));
    setAuth(prev => ({ ...prev, user: updatedUser }));
  };

  const updateAuth = (updatedUser, newToken) => {
    localStorage.setItem("sentimentci_user", JSON.stringify(updatedUser));
    if (newToken) localStorage.setItem("sentimentci_token", newToken);
    setAuth(prev => ({ ...prev, user: updatedUser, token: newToken || prev.token }));
  };

  // Page pricing publique
  if (showPricing) return <Pricing onBack={() => setShowPricing(false)} />;

  // Authentification
  if (!auth) {
    return authPage === "login"
      ? <Login onLogin={handleLogin} onGoRegister={() => setAuthPage("register")} onPricing={() => setShowPricing(true)} />
      : <Register onLogin={handleLogin} onGoLogin={() => setAuthPage("login")} />;
  }

  // Setup organisation (si pas d'org après inscription)
  if (!auth.user.org_id) {
    return <OrgSetup onDone={handleOrgSetupDone} user={auth.user} />;
  }

  // Onboarding wizard (première connexion)
  if (!auth.user.onboarding_done) {
    return <Onboarding user={auth.user} org={auth.org} onDone={handleOnboardingDone} />;
  }

  const PageComponent = PAGES[page] || Dashboard;
  return (
    <div className="app-shell">
      <Sidebar
        page={page} setPage={setPage}
        user={auth.user} org={auth.org}
        onLogout={handleLogout}
      />
      <main className="app-main">
        <PageBoundary key={page} pageKey={page}>
          <PageComponent
            user={auth.user} org={auth.org}
            onUpdateAuth={updateAuth}
          />
        </PageBoundary>
      </main>
      <BearLoading visible={loading} />
    </div>
  );
}
