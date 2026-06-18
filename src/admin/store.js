// Persistence helpers for the admin panel.
// Uses Firestore when configured, otherwise localStorage (demo mode).
import { db, isFirebaseConfigured } from '../firebase';
import {
  collection,
  getDocs,
  addDoc,
  updateDoc,
  deleteDoc,
  doc,
} from 'firebase/firestore';
import { LS_KEYS } from '../context/DataContext';

export const usingFirebase = () => isFirebaseConfigured && !!db;

// --- localStorage array collections (rooms, chefs, gallery, events, testimonials) ---

function lsRead(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    if (raw) return JSON.parse(raw);
  } catch {
    /* ignore */
  }
  return fallback;
}

function lsWrite(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

let _uid = 0;
function genId() {
  _uid += 1;
  return `local_${Date.now()}_${_uid}`;
}

// Generic CRUD over a flat array collection.
export const arrayStore = {
  async list(name, lsKey, fallback) {
    if (usingFirebase()) {
      const snap = await getDocs(collection(db, name));
      return snap.docs.map((d) => ({ id: d.id, ...d.data() }));
    }
    return lsRead(lsKey, fallback).map((item) =>
      item.id ? item : { ...item, id: genId() }
    );
  },

  async add(name, lsKey, fallback, item) {
    if (usingFirebase()) {
      const ref = await addDoc(collection(db, name), item);
      return { id: ref.id, ...item };
    }
    const list = await this.list(name, lsKey, fallback);
    const created = { ...item, id: genId() };
    lsWrite(lsKey, [...list, created]);
    return created;
  },

  async update(name, lsKey, fallback, id, item) {
    if (usingFirebase()) {
      const { id: _drop, ...rest } = item;
      await updateDoc(doc(db, name, id), rest);
      return { id, ...rest };
    }
    const list = await this.list(name, lsKey, fallback);
    const next = list.map((x) => (x.id === id ? { ...x, ...item, id } : x));
    lsWrite(lsKey, next);
    return { ...item, id };
  },

  async remove(name, lsKey, fallback, id) {
    if (usingFirebase()) {
      await deleteDoc(doc(db, name, id));
      return;
    }
    const list = await this.list(name, lsKey, fallback);
    lsWrite(lsKey, list.filter((x) => x.id !== id));
  },
};

// --- Menu store (categorized: entrees / plats / desserts) ---
// Firestore: single "menu" collection, each doc has a `category` field.
// localStorage: object { entrees:[], plats:[], desserts:[] }.

export const menuStore = {
  async list(fallback) {
    if (usingFirebase()) {
      const snap = await getDocs(collection(db, 'menu'));
      const buckets = { entrees: [], plats: [], desserts: [] };
      snap.forEach((d) => {
        const data = { id: d.id, ...d.data() };
        const cat = data.category || 'plats';
        if (buckets[cat]) buckets[cat].push(data);
      });
      return buckets;
    }
    const stored = lsRead(LS_KEYS.menu, fallback);
    // Ensure ids exist.
    const out = { entrees: [], plats: [], desserts: [] };
    for (const cat of Object.keys(out)) {
      out[cat] = (stored[cat] || []).map((item) =>
        item.id ? { ...item, category: cat } : { ...item, category: cat, id: genId() }
      );
    }
    return out;
  },

  async add(category, item) {
    const payload = { ...item, category };
    if (usingFirebase()) {
      const ref = await addDoc(collection(db, 'menu'), payload);
      return { id: ref.id, ...payload };
    }
    const data = await this.list({ entrees: [], plats: [], desserts: [] });
    const created = { ...payload, id: genId() };
    data[category] = [...(data[category] || []), created];
    lsWrite(LS_KEYS.menu, data);
    return created;
  },

  async update(id, category, item) {
    const payload = { ...item, category };
    if (usingFirebase()) {
      const { id: _drop, ...rest } = payload;
      await updateDoc(doc(db, 'menu', id), rest);
      return { id, ...rest };
    }
    const data = await this.list({ entrees: [], plats: [], desserts: [] });
    // Remove from all categories then add to target (category may change).
    for (const cat of Object.keys(data)) {
      data[cat] = data[cat].filter((x) => x.id !== id);
    }
    const updated = { ...payload, id };
    data[category] = [...data[category], updated];
    lsWrite(LS_KEYS.menu, data);
    return updated;
  },

  async remove(id) {
    if (usingFirebase()) {
      await deleteDoc(doc(db, 'menu', id));
      return;
    }
    const data = await this.list({ entrees: [], plats: [], desserts: [] });
    for (const cat of Object.keys(data)) {
      data[cat] = data[cat].filter((x) => x.id !== id);
    }
    lsWrite(LS_KEYS.menu, data);
  },
};
