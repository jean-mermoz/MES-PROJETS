import { createRoot } from 'react-dom/client'
import { Component } from 'react'
import './index.css'
import App from './App.jsx'

class RootBoundary extends Component {
  constructor(props) { super(props); this.state = { error: null }; }
  static getDerivedStateFromError(e) { return { error: e }; }
  render() {
    if (this.state.error) return (
      <div style={{ padding: 40, fontFamily: "monospace" }}>
        <div style={{ background: "#FEF0F0", border: "2px solid #F5AAAA", borderRadius: 14, padding: 24, color: "#8B1A1A", maxWidth: 700 }}>
          <div style={{ fontWeight: 900, fontSize: 18, marginBottom: 12 }}>Erreur critique — page blanche évitée</div>
          <pre style={{ fontSize: 12, whiteSpace: "pre-wrap", margin: 0, lineHeight: 1.6 }}>
            {this.state.error?.message}
            {"\n\n"}
            {this.state.error?.stack}
          </pre>
          <button onClick={() => window.location.reload()} style={{ marginTop: 16, background: "#E8720A", color: "#fff", border: "none", borderRadius: 8, padding: "10px 24px", fontWeight: 700, cursor: "pointer" }}>
            Recharger
          </button>
        </div>
      </div>
    );
    return this.props.children;
  }
}

createRoot(document.getElementById('root')).render(
  <RootBoundary>
    <App />
  </RootBoundary>
)
