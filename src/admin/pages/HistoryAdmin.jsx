import { useState, useEffect, useMemo } from 'react';
import { db, isFirebaseConfigured } from '../../firebase';
import { collection, getDocs, orderBy, query } from 'firebase/firestore';
import { getLocalHistory } from '../../utils/saveOrder';

/* ── helpers ──────────────────────────────────────────────── */
function fmtDate(iso) {
  try { return new Date(iso).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }); }
  catch { return iso || '—'; }
}

function parseAmount(str) {
  if (!str) return 0;
  return parseInt(String(str).replace(/[^\d]/g, ''), 10) || 0;
}

function printEntry(e) {
  const isOrder = e.kind === 'order';
  const items   = isOrder && Array.isArray(e.items)
    ? e.items.map(it => `<tr><td>${it.name||'—'}</td><td style="text-align:center">${it.qty||1}</td><td style="text-align:right;font-weight:700;color:#C68A2E">${it.price||'—'}</td></tr>`).join('')
    : '';
  const accentColor = isOrder ? '#C68A2E' : '#1F3E6B';
  const win = window.open('', '_blank', 'width=640,height=820');
  win.document.write(`<!DOCTYPE html><html lang="fr"><head>
    <meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
    <title>Reçu — ${e.clientName}</title>
    <style>
      *{margin:0;padding:0;box-sizing:border-box}
      body{font-family:'Segoe UI',Arial,sans-serif;color:#1a1a1a;padding:28px;font-size:14px}
      .actions{display:flex;gap:10px;justify-content:center;margin-bottom:20px;padding-bottom:16px;border-bottom:1px solid #eee}
      .btn-dl{background:${accentColor};color:#fff;border:none;padding:11px 26px;border-radius:8px;font-size:13px;font-weight:700;cursor:pointer;letter-spacing:.3px}
      .btn-cl{background:#f3f4f6;color:#374151;border:1px solid #e5e7eb;padding:11px 20px;border-radius:8px;font-size:13px;cursor:pointer}
      .header{text-align:center;margin-bottom:24px;border-bottom:2px solid ${accentColor};padding-bottom:16px}
      .logo{font-size:22px;font-weight:900;letter-spacing:4px;color:#1F3E6B}.logo span{color:#C68A2E}
      .sub{font-size:10px;letter-spacing:2px;color:#888;margin-top:2px}
      .badge{display:inline-block;background:${accentColor};color:#fff;font-size:10px;font-weight:700;letter-spacing:1px;padding:3px 12px;border-radius:20px;margin-top:8px}
      .sec{margin:16px 0}.sec-title{font-size:9px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#888;border-bottom:1px solid #eee;padding-bottom:4px;margin-bottom:10px}
      .row{display:flex;justify-content:space-between;margin-bottom:7px;gap:16px}.row span{color:#555;flex-shrink:0}.row strong{text-align:right}
      table{width:100%;border-collapse:collapse;margin-top:6px}
      th{font-size:9px;letter-spacing:1.5px;text-transform:uppercase;color:#888;border-bottom:1px solid #eee;padding:5px 0;text-align:left}
      th:last-child,td:last-child{text-align:right}th:nth-child(2),td:nth-child(2){text-align:center}
      td{padding:7px 0;border-bottom:1px solid #f3f3f3;font-size:13px}
      .total{margin-top:14px;padding-top:12px;border-top:2px solid ${accentColor};display:flex;justify-content:space-between;font-size:17px;font-weight:900}
      .total span{color:#1F3E6B}.total strong{color:${accentColor}}
      .footer{text-align:center;margin-top:28px;padding-top:16px;border-top:1px dashed #ccc;font-size:10px;color:#aaa;line-height:1.8}
      @media print{.actions{display:none}body{padding:16px}}
    </style></head><body>
    <div class="actions">
      <button class="btn-dl" onclick="window.print()">🖨️ Imprimer / Télécharger PDF</button>
      <button class="btn-cl" onclick="window.close()">✕ Fermer</button>
    </div>
    <div class="header">
      <div class="logo">VILLA <span>LTJ</span></div>
      <div class="sub">RESTAURANT &amp; HÔTEL · ABIDJAN</div>
      <div class="badge">${e.type||'Entrée'}</div>
    </div>
    <div class="sec"><div class="sec-title">Informations client</div>
      <div class="row"><span>Client</span><strong>${e.clientName||'—'}</strong></div>
      <div class="row"><span>Téléphone</span><strong>${e.clientPhone||'—'}</strong></div>
      ${e.clientEmail?`<div class="row"><span>Email</span><strong>${e.clientEmail}</strong></div>`:''}
      <div class="row"><span>Date</span><strong>${fmtDate(e.createdAt)}</strong></div>
      ${e.details?`<div class="row"><span>Détails</span><strong>${e.details}</strong></div>`:''}
    </div>
    ${items?`<div class="sec"><div class="sec-title">Articles</div>
      <table><thead><tr><th>Plat</th><th>Qté</th><th>Prix</th></tr></thead>
      <tbody>${items}</tbody></table></div>`:''}
    ${e.notes&&e.notes!=='—'?`<div class="sec"><div class="sec-title">Notes</div><p style="color:#555;line-height:1.6">${e.notes}</p></div>`:''}
    ${e.total?`<div class="total"><span>Total</span><strong>${e.total}</strong></div>`:''}
    <div class="footer">Merci de votre confiance !<br/>VILLA LTJ · contact@villaltj.com<br/>+225 07 00 00 00 00</div>
  </body></html>`);
  win.document.close();
  win.focus();
}

function exportCSV(entries) {
  const header = ['Date','Type','Client','Téléphone','Email','Détails','Total','Statut'];
  const rows   = entries.map(e => [
    fmtDate(e.createdAt), e.type||'', e.clientName||'', e.clientPhone||'',
    e.clientEmail||'', e.details||'', e.total||'', e.status||'',
  ].map(v => `"${String(v).replace(/"/g, '""')}"`).join(';'));
  const csv  = [header.join(';'), ...rows].join('\n');
  const blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8;' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a'); a.href = url;
  a.download = `historique-villaltj-${new Date().toISOString().slice(0,10)}.csv`;
  a.click(); URL.revokeObjectURL(url);
}

/* ── Composant ────────────────────────────────────────────── */
export default function HistoryAdmin() {
  const [entries,  setEntries]  = useState([]);
  const [loading,  setLoading]  = useState(true);
  const [search,   setSearch]   = useState('');
  const [kindFilter, setKind]   = useState('tous');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo,   setDateTo]   = useState('');
  const [detail,   setDetail]   = useState(null);

  const load = async () => {
    setLoading(true);
    if (isFirebaseConfigured && db) {
      try {
        const snap = await getDocs(query(collection(db, 'history'), orderBy('createdAt', 'desc')));
        setEntries(snap.docs.map(d => ({ id: d.id, ...d.data() })));
        setLoading(false); return;
      } catch { /* fallback */ }
    }
    setEntries(getLocalHistory());
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  /* ── Filtres ── */
  const visible = useMemo(() => {
    return entries.filter(e => {
      if (kindFilter !== 'tous' && e.kind !== kindFilter) return false;
      if (search) {
        const q = search.toLowerCase();
        if (!(e.clientName||'').toLowerCase().includes(q) &&
            !(e.clientPhone||'').toLowerCase().includes(q) &&
            !(e.type||'').toLowerCase().includes(q)) return false;
      }
      if (dateFrom && e.createdAt < dateFrom) return false;
      if (dateTo   && e.createdAt > dateTo + 'T23:59:59') return false;
      return true;
    });
  }, [entries, kindFilter, search, dateFrom, dateTo]);

  /* ── Stats ── */
  const stats = useMemo(() => {
    const orders = entries.filter(e => e.kind === 'order').length;
    const reservs = entries.filter(e => e.kind === 'reservation').length;
    const revenue = entries.reduce((s, e) => s + parseAmount(e.total), 0);
    return { total: entries.length, orders, reservs, revenue };
  }, [entries]);

  return (
    <>
      {/* Stats */}
      <div className="adm-history-stats">
        <div className="adm-history-stat">
          <span>Total reçu</span>
          <strong>{stats.total}</strong>
        </div>
        <div className="adm-history-stat">
          <span>🛒 Commandes</span>
          <strong>{stats.orders}</strong>
        </div>
        <div className="adm-history-stat">
          <span>📅 Réservations</span>
          <strong>{stats.reservs}</strong>
        </div>
        <div className="adm-history-stat accent">
          <span>Chiffre d'affaires</span>
          <strong>{stats.revenue.toLocaleString('fr-FR')} FCFA</strong>
        </div>
      </div>

      {/* Barre filtres */}
      <div className="adm-toolbar" style={{ flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
        <input
          className="adm-search"
          placeholder="🔍 Rechercher par nom, téléphone, type…"
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{ flex: '1 1 200px', minWidth: 180 }}
        />
        <select className="adm-filter-select" value={kindFilter} onChange={e => setKind(e.target.value)}>
          <option value="tous">Tout</option>
          <option value="order">Commandes</option>
          <option value="reservation">Réservations</option>
        </select>
        <input type="date" className="adm-filter-date" value={dateFrom} onChange={e => setDateFrom(e.target.value)} title="Depuis" />
        <input type="date" className="adm-filter-date" value={dateTo}   onChange={e => setDateTo(e.target.value)}   title="Jusqu'au" />
        <button className="adm-btn adm-btn-ghost" onClick={load}>↻</button>
        <button className="adm-btn adm-btn-secondary" onClick={() => exportCSV(visible)} disabled={visible.length === 0}>
          ⬇ Exporter CSV
        </button>
      </div>

      {loading ? (
        <div className="adm-loading"><div className="adm-spinner" /></div>
      ) : visible.length === 0 ? (
        <div className="adm-empty">
          <div className="adm-empty-icon">📋</div>
          <p>{entries.length === 0 ? "Aucune entrée dans l'historique pour le moment." : "Aucun résultat pour ces filtres."}</p>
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
                <th>Total</th>
                <th>Statut</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {visible.map((e, i) => (
                <tr key={e.id ?? i}>
                  <td style={{ whiteSpace: 'nowrap', fontSize: '.78rem', color: '#6b7280' }}>{fmtDate(e.createdAt)}</td>
                  <td>
                    <div style={{ fontWeight: 600, fontSize: '.88rem' }}>{e.clientName}</div>
                    <div style={{ fontSize: '.75rem', color: '#6b7280' }}>{e.clientPhone}</div>
                  </td>
                  <td>
                    <span className={`adm-history-kind adm-history-kind-${e.kind}`}>
                      {e.kind === 'order' ? '🛒' : '📅'} {e.type}
                    </span>
                  </td>
                  <td style={{ fontSize: '.8rem', color: '#555', maxWidth: 220 }}>
                    <div style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {e.details || '—'}
                    </div>
                  </td>
                  <td style={{ fontWeight: 700, color: '#C68A2E', whiteSpace: 'nowrap' }}>{e.total || '—'}</td>
                  <td>
                    <span className="adm-history-status">{e.status || 'nouveau'}</span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => setDetail(e)}>Voir</button>
                      <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => printEntry(e)}>🖨️</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ padding: '12px 20px', borderTop: '1px solid #f0f0f0', fontSize: '.8rem', color: '#9ca3af' }}>
            {visible.length} entrée{visible.length > 1 ? 's' : ''} affichée{visible.length > 1 ? 's' : ''}
            {visible.length !== entries.length ? ` (${entries.length} au total)` : ''}
          </div>
        </div>
      )}

      {/* Modal détail */}
      {detail && (
        <div className="adm-modal-overlay" onClick={() => setDetail(null)}>
          <div className="adm-modal" style={{ maxWidth: 520 }} onClick={e => e.stopPropagation()}>
            <div className="adm-modal-header">
              <h3>{detail.kind === 'order' ? '🛒' : '📅'} {detail.type}</h3>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => printEntry(detail)}>🖨️ Imprimer</button>
                <button className="adm-modal-close" onClick={() => setDetail(null)}>✕</button>
              </div>
            </div>
            <div className="adm-modal-body">
              <div className="adm-detail-grid">
                <div className="adm-detail-row"><span>Date</span><strong>{fmtDate(detail.createdAt)}</strong></div>
                <div className="adm-detail-row"><span>Client</span><strong>{detail.clientName}</strong></div>
                <div className="adm-detail-row"><span>Téléphone</span><strong>{detail.clientPhone}</strong></div>
                {detail.clientEmail && <div className="adm-detail-row"><span>Email</span><strong>{detail.clientEmail}</strong></div>}
                <div className="adm-detail-row"><span>Détails</span><strong>{detail.details || '—'}</strong></div>
                {detail.notes && detail.notes !== '—' && <div className="adm-detail-row"><span>Notes</span><strong>{detail.notes}</strong></div>}
                <div className="adm-detail-row"><span>Statut</span><strong>{detail.status || '—'}</strong></div>
              </div>

              {detail.kind === 'order' && Array.isArray(detail.items) && detail.items.length > 0 && (
                <>
                  <div className="adm-detail-sep">Articles commandés</div>
                  <table className="adm-table adm-table-sm">
                    <thead><tr><th>Plat</th><th>Qté</th><th>Prix</th></tr></thead>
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

              {detail.total && (
                <div className="adm-detail-total">Total : <strong>{detail.total}</strong></div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
