import { useCallback, useEffect, useRef, useState } from 'react';
import { getLocalOrders, getLocalReservations } from '../utils/saveOrder';

const SESSION_KEY = 'villaltj_notif_since';

function getSince() { return sessionStorage.getItem(SESSION_KEY) || ''; }
function setSince(ts) { sessionStorage.setItem(SESSION_KEY, ts); }

/* Joue un son de cloche triple avec Web Audio API (aucun fichier nécessaire) */
function playBell() {
  try {
    const ctx  = new (window.AudioContext || window.webkitAudioContext)();
    [[880, 0, 0.22], [1108, 0.18, 0.22], [880, 0.36, 0.35]].forEach(([freq, start, dur]) => {
      const osc  = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = 'sine';
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.28, ctx.currentTime + start);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + start + dur);
      osc.start(ctx.currentTime + start);
      osc.stop(ctx.currentTime + start + dur + 0.05);
    });
  } catch { /* ignore (contexte audio bloqué par la politique autoplay) */ }
}

async function askPermission() {
  if (!('Notification' in window)) return false;
  if (Notification.permission === 'granted') return true;
  if (Notification.permission === 'denied') return false;
  return (await Notification.requestPermission()) === 'granted';
}

function browserNotif(title, body) {
  if (typeof Notification === 'undefined' || Notification.permission !== 'granted') return;
  try { new Notification(title, { body, icon: '/favicon.ico' }); } catch { /* ignore */ }
}

export function useOrderNotifications() {
  const [toasts,   setToasts]   = useState([]);
  const [unread,   setUnread]   = useState(0);
  const [recent,   setRecent]   = useState([]);
  const [bellOpen, setBellOpen] = useState(false);
  const since = useRef(getSince());

  const dismiss = useCallback(id => setToasts(p => p.filter(t => t.id !== id)), []);

  const addToast = useCallback((item, kind) => {
    const id = `${Date.now()}-${Math.random()}`;
    const toast = { id, kind, name: item.clientName || 'Client', detail: item.type || '', total: item.total || '' };
    setToasts(p => [toast, ...p].slice(0, 4));
    setRecent(p => [{ ...toast, ts: new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) }, ...p].slice(0, 20));
    setTimeout(() => dismiss(id), 7500);
  }, [dismiss]);

  const check = useCallback(async () => {
    const ts = since.current;
    if (!ts) return;
    const newOrders = getLocalOrders().filter(o => o.createdAt > ts);
    const newRes    = getLocalReservations().filter(r => r.createdAt > ts);

    if (newOrders.length + newRes.length === 0) return;

    playBell();
    const granted = await askPermission();

    newOrders.forEach(o => {
      addToast(o, 'order');
      if (granted) browserNotif('🛒 Nouvelle commande !', `${o.clientName} — ${o.total}`);
    });
    newRes.forEach(r => {
      addToast(r, 'reservation');
      if (granted) browserNotif('📅 Nouvelle réservation !', `${r.clientName} — ${r.type}`);
    });

    const now = new Date().toISOString();
    since.current = now;
    setSince(now);
    setUnread(p => p + newOrders.length + newRes.length);
  }, [addToast]);

  useEffect(() => {
    /* Initialise "since" à maintenant pour que seules les nouvelles commandes déclenchent une alerte */
    if (!getSince()) {
      const now = new Date().toISOString();
      since.current = now;
      setSince(now);
    }

    const onStorage = e => {
      if (e.key === 'villaltj_orders' || e.key === 'villaltj_reservations') check();
    };
    window.addEventListener('storage', onStorage);
    const iv = setInterval(check, 20_000);
    return () => { window.removeEventListener('storage', onStorage); clearInterval(iv); };
  }, [check]);

  const markRead = useCallback(() => {
    setUnread(0);
    setBellOpen(false);
    const now = new Date().toISOString();
    since.current = now;
    setSince(now);
  }, []);

  return { toasts, unread, recent, bellOpen, setBellOpen, markRead, dismiss };
}

/* Compte les commandes/réservations en attente (statut "nouveau") */
export function useNavBadges() {
  const [badges, setBadges] = useState({ orders: 0, reservations: 0 });

  useEffect(() => {
    const update = () => setBadges({
      orders:       getLocalOrders().filter(o => !o.status || o.status === 'nouveau').length,
      reservations: getLocalReservations().filter(r => !r.status || r.status === 'nouveau').length,
    });
    update();
    const iv = setInterval(update, 15_000);
    const onStorage = e => {
      if (e.key === 'villaltj_orders' || e.key === 'villaltj_reservations') update();
    };
    window.addEventListener('storage', onStorage);
    return () => { clearInterval(iv); window.removeEventListener('storage', onStorage); };
  }, []);

  return badges;
}
