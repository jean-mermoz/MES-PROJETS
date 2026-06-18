import { useState, useEffect } from 'react';
import { db, isFirebaseConfigured } from '../../firebase';
import { collection, getDocs, updateDoc, deleteDoc, doc, orderBy, query } from 'firebase/firestore';
import { getLocalOrders } from '../../utils/saveOrder';

const STATUS_COLORS = {
  nouveau:    { bg: '#fff8ec', color: '#C68A2E', label: 'Nouveau' },
  'en cours': { bg: '#eef4ff', color: '#1F3E6B', label: 'En cours' },
  livré:      { bg: '#edfaf1', color: '#27ae60', label: 'Livré' },
  annulé:     { bg: '#fef2f2', color: '#e74c3c', label: 'Annulé' },
};

const STATUSES = Object.keys(STATUS_COLORS);

function fmtDate(iso) {
  try {
    return new Date(iso).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' });
  } catch { return iso; }
}

function printOrder(o) {
  const items = Array.isArray(o.items)
    ? o.items.map(it => `
        <tr>
          <td>${it.name || '—'}</td>
          <td style="text-align:center">${it.qty || 1}</td>
          <td style="text-align:right;font-weight:700;color:#C68A2E">${it.price || '—'}</td>
        </tr>`).join('')
    : '';

  const win = window.open('', '_blank', 'width=640,height=820');
  win.document.write(`<!DOCTYPE html><html lang="fr"><head>
    <meta charset="UTF-8"/>
    <meta name="viewport" content="width=device-width,initial-scale=1"/>
    <title>Reçu — ${o.clientName}</title>
    <style>
      * { margin:0; padding:0; box-sizing:border-box; }
      body { font-family:'Segoe UI',Arial,sans-serif; color:#1a1a1a; padding:28px; font-size:14px; }
      .actions { display:flex; gap:10px; justify-content:center; margin-bottom:20px; padding-bottom:16px; border-bottom:1px solid #eee; }
      .btn-dl  { background:#C68A2E; color:#fff; border:none; padding:11px 26px; border-radius:8px; font-size:13px; font-weight:700; cursor:pointer; letter-spacing:.3px; }
      .btn-cl  { background:#f3f4f6; color:#374151; border:1px solid #e5e7eb; padding:11px 20px; border-radius:8px; font-size:13px; cursor:pointer; }
      .header { text-align:center; margin-bottom:24px; border-bottom:2px solid #C68A2E; padding-bottom:16px; }
      .logo { font-size:22px; font-weight:900; letter-spacing:4px; color:#1F3E6B; }
      .logo span { color:#C68A2E; }
      .sub { font-size:10px; letter-spacing:2px; color:#888; margin-top:2px; }
      .badge { display:inline-block; background:#C68A2E; color:#fff; font-size:10px; font-weight:700; letter-spacing:1px; padding:3px 12px; border-radius:20px; margin-top:8px; }
      .section { margin:16px 0; }
      .section-title { font-size:9px; font-weight:700; letter-spacing:2px; text-transform:uppercase; color:#888; border-bottom:1px solid #eee; padding-bottom:4px; margin-bottom:10px; }
      .row { display:flex; justify-content:space-between; margin-bottom:7px; gap:16px; }
      .row span { color:#555; flex-shrink:0; }
      .row strong { text-align:right; }
      table { width:100%; border-collapse:collapse; margin-top:6px; }
      th { font-size:9px; letter-spacing:1.5px; text-transform:uppercase; color:#888; border-bottom:1px solid #eee; padding:5px 0; text-align:left; }
      th:last-child, td:last-child { text-align:right; }
      th:nth-child(2), td:nth-child(2) { text-align:center; }
      td { padding:7px 0; border-bottom:1px solid #f3f3f3; font-size:13px; }
      .total-row { margin-top:14px; padding-top:12px; border-top:2px solid #C68A2E; display:flex; justify-content:space-between; font-size:17px; font-weight:900; }
      .total-row span { color:#1F3E6B; }
      .total-row strong { color:#C68A2E; }
      .footer { text-align:center; margin-top:28px; padding-top:16px; border-top:1px dashed #ccc; font-size:10px; color:#aaa; line-height:1.8; }
      @media print { .actions { display:none; } body { padding:16px; } }
    </style>
  </head><body>
    <div class="actions">
      <button class="btn-dl" onclick="window.print()">🖨️ Imprimer / Télécharger PDF</button>
      <button class="btn-cl" onclick="window.close()">✕ Fermer</button>
    </div>
    <div class="header">
      <div class="logo">VILLA <span>LTJ</span></div>
      <div class="sub">RESTAURANT &amp; HÔTEL · ABIDJAN</div>
      <div class="badge">${o.type || 'Commande'}</div>
    </div>

    <div class="section">
      <div class="section-title">Informations client</div>
      <div class="row"><span>Client</span><strong>${o.clientName || '—'}</strong></div>
      <div class="row"><span>Téléphone</span><strong>${o.clientPhone || '—'}</strong></div>
      ${o.clientEmail ? `<div class="row"><span>Email</span><strong>${o.clientEmail}</strong></div>` : ''}
      <div class="row"><span>Date</span><strong>${fmtDate(o.createdAt)}</strong></div>
      ${o.details ? `<div class="row"><span>Détails</span><strong>${o.details}</strong></div>` : ''}
    </div>

    ${items ? `
    <div class="section">
      <div class="section-title">Articles commandés</div>
      <table>
        <thead><tr><th>Plat</th><th>Qté</th><th>Prix</th></tr></thead>
        <tbody>${items}</tbody>
      </table>
    </div>` : ''}

    ${o.notes && o.notes !== '—' ? `
    <div class="section">
      <div class="section-title">Notes</div>
      <p style="color:#555;line-height:1.6">${o.notes}</p>
    </div>` : ''}

    <div class="total-row">
      <span>Total</span>
      <strong>${o.total || '—'}</strong>
    </div>

    <div class="footer">
      Merci de votre confiance !<br/>
      VILLA LTJ · contact@villaltj.com<br/>
      +225 07 00 00 00 00
    </div>
  </body></html>`);
  win.document.close();
  win.focus();
}

export default function OrdersAdmin() {
  const [orders,  setOrders]  = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter,  setFilter]  = useState('tous');
  const [detail,  setDetail]  = useState(null);

  const load = async () => {
    setLoading(true);
    if (isFirebaseConfigured && db) {
      try {
        const snap = await getDocs(query(collection(db, 'orders'), orderBy('createdAt', 'desc')));
        setOrders(snap.docs.map(d => ({ id: d.id, ...d.data() })));
      } catch { setOrders(getLocalOrders()); }
    } else {
      setOrders(getLocalOrders());
    }
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const changeStatus = async (id, status) => {
    if (isFirebaseConfigured && db) {
      try { await updateDoc(doc(db, 'orders', id), { status }); } catch { /* ignore */ }
    }
    setOrders(prev => prev.map(o => o.id === id ? { ...o, status } : o));
    if (detail?.id === id) setDetail(d => ({ ...d, status }));
    try {
      const ls = getLocalOrders();
      localStorage.setItem('villaltj_orders', JSON.stringify(ls.map(o => o.id === id ? { ...o, status } : o)));
    } catch { /* ignore */ }
    // sync statut dans l'historique aussi
    try {
      const hist = JSON.parse(localStorage.getItem('villaltj_history') || '[]');
      localStorage.setItem('villaltj_history', JSON.stringify(hist.map(h => h.id === id ? { ...h, status } : h)));
    } catch { /* ignore */ }
  };

  const remove = async (id) => {
    if (!window.confirm('Supprimer cette commande ?')) return;
    if (isFirebaseConfigured && db) {
      try { await deleteDoc(doc(db, 'orders', id)); } catch { /* ignore */ }
    }
    try {
      const ls = getLocalOrders();
      localStorage.setItem('villaltj_orders', JSON.stringify(ls.filter(o => o.id !== id)));
    } catch { /* ignore */ }
    setOrders(prev => prev.filter(o => o.id !== id));
    if (detail?.id === id) setDetail(null);
  };

  const visible = filter === 'tous' ? orders : orders.filter(o => o.status === filter);

  return (
    <>
      {/* Filtres */}
      <div className="adm-filter-bar">
        {['tous', ...STATUSES].map(f => (
          <button
            key={f}
            className={`adm-filter-btn${filter === f ? ' active' : ''}`}
            onClick={() => setFilter(f)}
          >
            {f === 'tous' ? `Toutes (${orders.length})` : `${STATUS_COLORS[f].label} (${orders.filter(o => o.status === f).length})`}
          </button>
        ))}
        <button className="adm-btn adm-btn-ghost" style={{ marginLeft: 'auto' }} onClick={load}>↻ Actualiser</button>
      </div>

      {loading ? (
        <div className="adm-loading"><div className="adm-spinner" /></div>
      ) : visible.length === 0 ? (
        <div className="adm-empty">
          <div className="adm-empty-icon">🛒</div>
          <p>Aucune commande {filter !== 'tous' ? `"${STATUS_COLORS[filter]?.label}"` : ''} pour le moment.</p>
        </div>
      ) : (
        <div className="adm-card" style={{ padding: 0 }}>
          <table className="adm-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Client</th>
                <th>Type</th>
                <th>Articles</th>
                <th>Total</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {visible.map(o => {
                const st = STATUS_COLORS[o.status] || STATUS_COLORS.nouveau;
                const itemCount = Array.isArray(o.items) ? o.items.reduce((s, it) => s + (it.qty || 1), 0) : '—';
                return (
                  <tr key={o.id}>
                    <td style={{ whiteSpace: 'nowrap', fontSize: '.8rem', color: '#6b7280' }}>{fmtDate(o.createdAt)}</td>
                    <td>
                      <div style={{ fontWeight: 600, fontSize: '.88rem' }}>{o.clientName}</div>
                      <div style={{ fontSize: '.75rem', color: '#6b7280' }}>{o.clientPhone}</div>
                    </td>
                    <td style={{ fontSize: '.82rem' }}>{o.type}</td>
                    <td style={{ fontSize: '.82rem' }}>{itemCount} article{itemCount > 1 ? 's' : ''}</td>
                    <td style={{ fontWeight: 700, color: '#C68A2E', whiteSpace: 'nowrap' }}>{o.total}</td>
                    <td>
                      <select
                        className="adm-status-select"
                        style={{ background: st.bg, color: st.color, borderColor: st.color + '44' }}
                        value={o.status || 'nouveau'}
                        onChange={e => changeStatus(o.id, e.target.value)}
                      >
                        {STATUSES.map(s => <option key={s} value={s}>{STATUS_COLORS[s].label}</option>)}
                      </select>
                    </td>
                    <td>
                      <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => setDetail(o)}>Voir</button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal détail commande */}
      {detail && (
        <div className="adm-modal-overlay" onClick={() => setDetail(null)}>
          <div className="adm-modal" style={{ maxWidth: 520 }} onClick={e => e.stopPropagation()}>
            <div className="adm-modal-header">
              <h3>Détail commande</h3>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => printOrder(detail)}>🖨️ Imprimer</button>
                <button className="adm-modal-close" onClick={() => setDetail(null)}>✕</button>
              </div>
            </div>
            <div className="adm-modal-body">
              <div className="adm-detail-grid">
                <div className="adm-detail-row"><span>Type</span><strong>{detail.type}</strong></div>
                <div className="adm-detail-row"><span>Date</span><strong>{fmtDate(detail.createdAt)}</strong></div>
                <div className="adm-detail-row"><span>Client</span><strong>{detail.clientName}</strong></div>
                <div className="adm-detail-row"><span>Téléphone</span><strong>{detail.clientPhone}</strong></div>
                {detail.clientEmail && <div className="adm-detail-row"><span>Email</span><strong>{detail.clientEmail}</strong></div>}
                <div className="adm-detail-row"><span>Détails</span><strong>{detail.details}</strong></div>
                {detail.notes && detail.notes !== '—' && <div className="adm-detail-row"><span>Notes</span><strong>{detail.notes}</strong></div>}
              </div>

              {Array.isArray(detail.items) && detail.items.length > 0 && (
                <>
                  <div className="adm-detail-sep">Articles commandés</div>
                  <table className="adm-table adm-table-sm">
                    <thead><tr><th>Plat</th><th>Qté</th><th>Prix unit.</th></tr></thead>
                    <tbody>
                      {detail.items.map((it, i) => (
                        <tr key={i}>
                          <td>{it.name}</td>
                          <td>{it.qty}</td>
                          <td style={{ color: '#C68A2E', fontWeight: 700 }}>{it.price}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </>
              )}

              <div className="adm-detail-total">
                Total : <strong>{detail.total}</strong>
              </div>

              <div className="adm-form-group" style={{ marginTop: 18 }}>
                <label>Statut</label>
                <select
                  value={detail.status || 'nouveau'}
                  onChange={e => changeStatus(detail.id, e.target.value)}
                >
                  {STATUSES.map(s => <option key={s} value={s}>{STATUS_COLORS[s].label}</option>)}
                </select>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
