import { db, isFirebaseConfigured } from '../firebase';
import { collection, addDoc } from 'firebase/firestore';

const LS_ORDERS       = 'villaltj_orders';
const LS_RESERVATIONS = 'villaltj_reservations';
const LS_HISTORY      = 'villaltj_history';

function lsAppend(key, item) {
  try {
    const existing = JSON.parse(localStorage.getItem(key) || '[]');
    existing.unshift(item);
    localStorage.setItem(key, JSON.stringify(existing));
  } catch { /* silencieux */ }
}

function makeId() {
  return `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
}

/** Sauvegarde une commande restaurant (panier). */
export async function saveOrder(data) {
  const record = {
    ...data,
    id: makeId(),
    createdAt: new Date().toISOString(),
    status: 'nouveau',
  };

  if (isFirebaseConfigured && db) {
    try {
      const ref = await addDoc(collection(db, 'orders'), record);
      const saved = { ...record, id: ref.id };
      try { await addDoc(collection(db, 'history'), { ...saved, kind: 'order' }); } catch { /* ignore */ }
      return saved;
    } catch { /* fallback localStorage */ }
  }

  lsAppend(LS_ORDERS, record);
  lsAppend(LS_HISTORY, { ...record, kind: 'order' });
  return record;
}

/** Sauvegarde une réservation (table, chambre, événement). */
export async function saveReservation(data) {
  const record = {
    ...data,
    id: makeId(),
    createdAt: new Date().toISOString(),
    status: 'nouveau',
  };

  if (isFirebaseConfigured && db) {
    try {
      const ref = await addDoc(collection(db, 'reservations'), record);
      const saved = { ...record, id: ref.id };
      try { await addDoc(collection(db, 'history'), { ...saved, kind: 'reservation' }); } catch { /* ignore */ }
      return saved;
    } catch { /* fallback localStorage */ }
  }

  lsAppend(LS_RESERVATIONS, record);
  lsAppend(LS_HISTORY, { ...record, kind: 'reservation' });
  return record;
}

/** Lit les commandes depuis localStorage (mode démo). */
export function getLocalOrders() {
  try { return JSON.parse(localStorage.getItem(LS_ORDERS) || '[]'); } catch { return []; }
}

/** Lit les réservations depuis localStorage (mode démo). */
export function getLocalReservations() {
  try { return JSON.parse(localStorage.getItem(LS_RESERVATIONS) || '[]'); } catch { return []; }
}

/**
 * Lit l'historique complet depuis localStorage.
 * Fusionne history + orders + reservations pour ne rien rater même si
 * la clé history n'a pas été écrite (bug antérieur, ordre d'écriture, etc.).
 */
export function getLocalHistory() {
  try {
    const history = JSON.parse(localStorage.getItem(LS_HISTORY) || '[]');
    const orders  = JSON.parse(localStorage.getItem(LS_ORDERS)  || '[]').map(o => ({ ...o, kind: 'order' }));
    const reservs = JSON.parse(localStorage.getItem(LS_RESERVATIONS) || '[]').map(r => ({ ...r, kind: 'reservation' }));
    const seen = new Set(history.map(e => e.id));
    const merged = [
      ...history,
      ...orders.filter(e => !seen.has(e.id)),
      ...reservs.filter(e => !seen.has(e.id)),
    ];
    merged.sort((a, b) => (b.createdAt || '').localeCompare(a.createdAt || ''));
    return merged;
  } catch { return []; }
}
