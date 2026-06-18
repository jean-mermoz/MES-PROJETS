import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login, usingFirebaseAuth, DEMO_EMAIL, DEMO_PASSWORD } from './auth';

export default function AdminLogin() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      await login(email, password);
      navigate('/admin', { replace: true });
    } catch (err) {
      setError(err?.message || 'Connexion impossible.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="adm-root">
      <div className="adm-login">
        <form className="adm-login-card" onSubmit={submit}>
          <div className="adm-login-brand">
            <div className="adm-brand">VILLA <span>LTJ</span></div>
            <p>Administration</p>
          </div>

          <h1>Connexion</h1>

          {error && <div className="adm-login-error">{error}</div>}

          <div className="adm-form-group">
            <label>Nom</label>
            <input
              type="text"
              autoComplete="username"
              placeholder="admin"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="adm-form-group">
            <label>Mot de passe</label>
            <input
              type="password"
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="adm-btn adm-btn-primary" disabled={busy}>
            {busy ? 'Connexion…' : 'Se connecter'}
          </button>

          {!usingFirebaseAuth() && (
            <div className="adm-login-demo">
              Mode démo (Firebase non configuré)<br />
              Identifiant : <code>{DEMO_EMAIL}</code><br />
              Mot de passe : <code>{DEMO_PASSWORD}</code>
            </div>
          )}
        </form>
      </div>
    </div>
  );
}
