import { useState, useEffect } from 'react';
import { db, isFirebaseConfigured } from '../../firebase';
import { collection, getDocs, updateDoc, deleteDoc, doc, orderBy, query } from 'firebase/firestore';
import { getLocalReservations } from '../../utils/saveOrder';

const STATUS_COLORS = {
  nouveau:   { bg: '#fff8ec', color: '#C68A2E', label: 'Nouveau' },
  confirmé:  { bg: '#edfaf1', color: '#27ae60', label: 'Confirmé' },
  annulé:    { bg: '#fef2f2', color: '#e74c3c', label: 'Annulé' },
};

const STATUSES = Object.keys(STATUS_COLORS);

const TYPE_ICONS = {
  'Réservation Table Restaurant': '🍽️',
  'Réservation Chambre Hôtel':    '🏨',
  'Réservation Événement (acompte payé)': '🎉',
  'Demande de devis Événement':   '📋',
};

function fmtDate(iso) {
  try {
    return new Date(iso).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' });
  } catch { return iso; }
}

function printReservation(r) {
  const icon = TYPE_ICONS[r.type] || '📌';
  const win = window.open('', '_blank', 'width=480,height=640');
  win.document.write(`<!DOCTYPE html><html lang="fr"><head>
    <meta charset="UTF-8"/>
    <title>Réservation — ${r.clientName}</title>
    <style>
      * { margin:0; padding:0; box-sizing:border-box; }
      body { font-family:'Segoe UI',Arial,sans-serif; color:#1a1a1a; padding:32px 28px; font-size:13px; }
      .header { text-align:center; margin-bottom:24px; border-bottom:2px solid #1F3E6B; padding-bottom:16px; }
      .logo { font-size:22px; font-weight:900; letter-spacing:4px; color:#1F3E6B; }
      .logo span { color:#C68A2E; }
      .sub { font-size:10px; letter-spacing:2px; color:#888; margin-top:2px; }
      .badge { display:inline-block; background:#1F3E6B; color:#fff; font-size:10px; font-weight:700;
               letter-spacing:1px; padding:3px 12px; border-radius:20px; margin-top:8px; }
      .section { margin:16px 0; }
      .section-title { font-size:9px; font-weight:700; letter-spacing:2px; text-transform:uppercase;
                       color:#888; border-bottom:1px solid #eee; padding-bottom:4px; margin-bottom:10px; }
      .row { display:flex; justify-content:space-between; margin-bottom:7px; gap:16px; }
      .row span { color:#555; flex-shrink:0; }
      .row strong { color:#1a1a1a; text-align:right; }
      .total-row { margin-top:14px; padding-top:12px; border-top:2px solid #1F3E6B;
                   display:flex; justify-content:space-between; font-size:15px; font-weight:900; }
      .total-row span { color:#1F3E6B; }
      .total-row strong { color:#C68A2E; }
      .footer { text-align:center; margin-top:28px; padding-top:16px; border-top:1px dashed #ccc;
                font-size:10px; color:#aaa; line-height:1.8; }
      @media print { body { padding:16px; } }
    </style>
  </head><body>
    <div class="header">
      <div class="logo">VILLA <span>LTJ</span></div>
      <div class="sub">RESTAURANT &amp; HÔTEL · ABIDJAN</div>
      <div class="badge">${icon} ${r.type || 'Réservation'}</div>
    </div>

    <div class="section">
      <div class="section-title">Informations client</div>
      <div class="row"><span>Client</span><strong>${r.clientName || '—'}</strong></div>
      <div class="row"><span>Téléphone</span><strong>${r.clientPhone || '—'}</strong></div>
      ${r.clientEmail ? `<div class="row"><span>Email</span><strong>${r.clientEmail}</strong></div>` : ''}
      <div class="row"><span>Reçue le</span><strong>${fmtDate(r.createdAt)}</strong></div>
    </div>

    <div class="section">
      <div class="section-title">Détails de la réservation</div>
      <div class="row"><span>Détails</span><strong>${r.details || '—'}</strong></div>
      ${r.notes && r.notes !== '—' ? `<div class="row"><span>Notes</span><strong>${r.notes}</strong></div>` : ''}
    </div>

    ${r.total ? `<div class="total-row"><span>Montant</span><strong>${r.total}</strong></div>` : ''}

    <div class="footer">
      Merci de votre confiance !<br/>
      VILLA LTJ · contact@villaltj.com<br/>
      +225 07 00 00 00 00
    </div>
  </body></html>`);
  win.document.close();
  win.focus();
  setTimeout(() => win.print(), 400);
}

export default function ReservationsAdmin() {
  const [items,   setItems]   = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter,  setFilter]  = useState('tous');
  const [detail,  setDetail]  = useState(null);

  const load = async () => {
    setLoading(true);
    if (isFirebaseConfigured && db) {
      try {
        const snap = await getDocs(query(collection(db, 'reservations'), orderBy('createdAt', 'desc')));
        setItems(snap.docs.map(d => ({ id: d.id, ...d.data() })));
      } catch { setItems(getLocalReservations()); }
    } else {
      setItems(getLocalReservations());
    }
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const changeStatus = async (id, status) => {
    if (isFirebaseConfigured && db) {
      try { await updateDoc(doc(db, 'reservations', id), { status }); } catch { /* ignore */ }
    }
    setItems(prev => prev.map(r => r.id === id ? { ...r, status } : r));
    if (detail?.id === id) setDetail(d => ({ ...d, status }));
    try {
      const ls = getLocalReservations();
      localStorage.setItem('villaltj_reservations', JSON.stringify(ls.map(r => r.id === id ? { ...r, status } : r)));
    } catch { /* ignore */ }
  };

  const remove = async (id) => {
    if (!window.confirm('Supprimer cette réservation ?')) return;
    if (isFirebaseConfigured && db) {
      try { await deleteDoc(doc(db, 'reservations', id)); } catch { /* ignore */ }
    }
    try {
      const ls = getLocalReservations();
      localStorage.setItem('villaltj_reservations', JSON.stringify(ls.filter(r => r.id !== id)));
    } catch { /* ignore */ }
    setItems(prev => prev.filter(r => r.id !== id));
    if (detail?.id === id) setDetail(null);
  };

  const visible = filter === 'tous' ? items : items.filter(r => r.status === filter);

  return (
    <>
      <div className="adm-filter-bar">
        {['tous', ...STATUSES].map(f => (
          <button
            key={f}
            className={`adm-filter-btn${filter === f ? ' active' : ''}`}
            onClick={() => setFilter(f)}
          >
            {f === 'tous' ? `Toutes (${items.length})` : `${STATUS_COLORS[f].label} (${items.filter(r => r.status === f).length})`}
          </button>
        ))}
        <button className="adm-btn adm-btn-ghost" style={{ marginLeft: 'auto' }} onClick={load}>↻ Actualiser</button>
      </div>

      {loading ? (
        <div className="adm-loading"><div className="adm-spinner" /></div>
      ) : visible.length === 0 ? (
        <div className="adm-empty">
          <div className="adm-empty-icon">📅</div>
          <p>Aucune réservation pour le moment.</p>
        </div>
      ) : (
        <div className="adm-card" style={{ padding: 0 }}>
          <table className="adm-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Client</th>
                <th>Type</th>
                <th>Détails</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {visible.map(r => {
                const st = STATUS_COLORS[r.status] || STATUS_COLORS.nouveau;
                const icon = TYPE_ICONS[r.type] || '📌';
                return (
                  <tr key={r.id}>
                    <td style={{ whiteSpace: 'nowrap', fontSize: '.8rem', color: '#6b7280' }}>{fmtDate(r.createdAt)}</td>
                    <td>
                      <div style={{ fontWeight: 600, fontSize: '.88rem' }}>{r.clientName}</div>
                      <div style={{ fontSize: '.75rem', color: '#6b7280' }}>{r.clientPhone}</div>
                    </td>
                    <td style={{ fontSize: '.82rem' }}>{icon} {r.type}</td>
                    <td style={{ fontSize: '.78rem', color: '#6b7280', maxWidth: 220 }}>
                      <div style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{r.details}</div>
                    </td>
                    <td>
                      <select
                        className="adm-status-select"
                        style={{ background: st.bg, color: st.color, borderColor: st.color + '44' }}
                        value={r.status || 'nouveau'}
                        onChange={e => changeStatus(r.id, e.target.value)}
                      >
                        {STATUSES.map(s => <option key={s} value={s}>{STATUS_COLORS[s].label}</option>)}
                      </select>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => setDetail(r)}>Voir</button>
                        <button className="adm-btn adm-btn-danger adm-btn-sm" onClick={() => remove(r.id)}>✕</button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal détail */}
      {detail && (
        <div className="adm-modal-overlay" onClick={() => setDetail(null)}>
          <div className="adm-modal" style={{ maxWidth: 500 }} onClick={e => e.stopPropagation()}>
            <div className="adm-modal-header">
              <h3>{TYPE_ICONS[detail.type] || '📌'} Détail réservation</h3>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => printReservation(detail)}>🖨️ Imprimer</button>
                <button className="adm-modal-close" onClick={() => setDetail(null)}>✕</button>
              </div>
            </div>
            <div className="adm-modal-body">
              <div className="adm-detail-grid">
                <div className="adm-detail-row"><span>Type</span><strong>{detail.type}</strong></div>
                <div className="adm-detail-row"><span>Reçue le</span><strong>{fmtDate(detail.createdAt)}</strong></div>
                <div className="adm-detail-row"><span>Client</span><strong>{detail.clientName}</strong></div>
                <div className="adm-detail-row"><span>Téléphone</span><strong>{detail.clientPhone}</strong></div>
                {detail.clientEmail && <div className="adm-detail-row"><span>Email</span><strong>{detail.clientEmail}</strong></div>}
                <div className="adm-detail-row"><span>Détails</span><strong>{detail.details}</strong></div>
                {detail.total && <div className="adm-detail-row"><span>Montant</span><strong style={{ color: '#C68A2E' }}>{detail.total}</strong></div>}
                {detail.notes && detail.notes !== '—' && <div className="adm-detail-row"><span>Notes</span><strong>{detail.notes}</strong></div>}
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
