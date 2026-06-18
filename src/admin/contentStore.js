import { db, isFirebaseConfigured } from '../firebase';
import { doc, getDoc, setDoc } from 'firebase/firestore';

const LS_KEY = 'villaltj_content';

export const DEFAULT_CONTENT = {
  hero: {
    bienvenue: 'Bienvenue à la Villa LTJ',
    logoSub: 'Restaurant & Hôtel · Gastronomie Ivoiro-Camerounaise',
    videoUrl: '/hero.mp4',
    cards: {
      restaurant: { tag: 'Restaurant', title: 'Réserver \nun Plat',      sub: 'Entrées · Plats · Desserts · Boissons'     },
      hotel:      { tag: 'Hôtel',      title: 'Réserver \nune Chambre',  sub: 'Classique · Deluxe · Présidentielle'       },
      evenements: { tag: 'Événements', title: 'Privatiser \nla Villa',   sub: 'Mariages · Anniversaires · Séminaires'     },
      villa:      { tag: 'La Villa',   title: 'La Villa \nLTJ',          sub: 'Notre histoire · Horaires · Adresse'       },
    },
  },
  trust: {
    items: [
      { icon: '🌿', title: 'Ingrédients Frais du Jour',       desc: 'Produits locaux sélectionnés chaque matin : attiéké, plantain, poissons frais, épices authentiques' },
      { icon: '👨‍🍳', title: 'Chefs Ivoiriens & Camerounais', desc: 'Recettes transmises de génération en génération, revisitées avec élégance gastronomique'            },
      { icon: '🏨', title: 'Hôtel Boutique de Charme',         desc: "Chambres décorées avec soin, service personnalisé et confort 4 étoiles au cœur de l'Afrique"       },
    ],
  },
  stats: {
    sectionLabel: 'Notre Histoire',
    title: 'Une Villa qui porte son nom',
    subtitle: "Depuis notre ouverture, VILLA LTJ est la référence de la gastronomie ivoiro-camerounaise — un lieu où le luxe et l'authenticité se retrouvent à chaque table.",
    items: [
      { target: 8,   suffix: '+',  decimals: 0, label: "Années d'excellence" },
      { target: 120, suffix: '+',  decimals: 0, label: 'Plats au menu'       },
      { target: 3,   suffix: '',   decimals: 0, label: 'Types de suites'     },
      { target: 4.9, suffix: '★', decimals: 1, label: 'Note clients'        },
    ],
  },
  story: {
    sectionLabel: 'Notre Histoire',
    title: "L'Âme derrière chaque plat",
    paragraph1: "VILLA LTJ est née d'une passion pour les saveurs authentiques d'Afrique de l'Ouest. Fondée par une famille ivoiro-camerounaise, notre cuisine célèbre la richesse des traditions culinaires de ces deux cultures avec des produits frais du marché.",
    paragraph2: "Chaque recette raconte une histoire — celle de nos grands-mères, de leurs marmites en terre cuite, de l'odeur du feu de bois et des épices soigneusement dosées avec amour et savoir-faire.",
    imageUrl: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=700&q=80',
    experience: '15',
    values: [
      { label: 'Épices sélectionnées' },
      { label: 'Recettes familiales'  },
      { label: '2 cultures, 1 cuisine' },
    ],
  },
  newsletter: {
    sectionLabel: 'Restez Connecté',
    title: 'Offres Exclusives & Événements',
    subtitle: 'Recevez nos menus du mois, promotions hôtel, soirées thématiques et dîners privés en avant-première',
    buttonText: "S'inscrire",
    successMsg: 'Merci ! Vous recevrez bientôt nos offres exclusives.',
  },
  contact: {
    phone: '+225 07 00 00 00 00',
    email: 'contact@villaltj.com',
    address: "Boulevard de la Corniche, Cocody\nAbidjan, Côte d'Ivoire",
    mapsUrl: 'https://maps.google.com',
    hours: [
      { day: 'Lundi – Vendredi', time: '11h30 – 14h30 · 18h30 – 22h30' },
      { day: 'Samedi',           time: '11h30 – 23h00'                  },
      { day: 'Dimanche',         time: '12h00 – 21h00'                  },
    ],
  },
  footer: {
    description: "Un lieu d'exception où la gastronomie ivoirienne et camerounaise se rencontre dans un cadre élégant. Venez vivre une expérience africaine authentique et raffinée.",
    experience: '15',
    copyright: '© 2026 VILLA LTJ — Tous droits réservés',
    mapEmbedUrl: 'https://www.openstreetmap.org/export/embed.html?bbox=-4.0567%2C5.3000%2C-3.9567%2C5.3700&layer=mapnik&marker=5.3364%2C-4.0067',
    social: { instagram: '', facebook: '', tiktok: '', whatsapp: '' },
  },
};

function deepMerge(target, source) {
  if (!source || typeof source !== 'object') return target;
  const out = { ...target };
  for (const key of Object.keys(source)) {
    if (source[key] !== null && typeof source[key] === 'object' && !Array.isArray(source[key])) {
      out[key] = deepMerge(target[key] || {}, source[key]);
    } else {
      out[key] = source[key];
    }
  }
  return out;
}

export async function loadContent() {
  if (isFirebaseConfigured && db) {
    try {
      const snap = await getDoc(doc(db, 'siteSettings', 'content'));
      if (snap.exists()) return deepMerge(DEFAULT_CONTENT, snap.data());
    } catch { /* fall through to localStorage */ }
  }
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) return deepMerge(DEFAULT_CONTENT, JSON.parse(raw));
  } catch { /* ignore */ }
  return DEFAULT_CONTENT;
}

export async function saveContent(content) {
  const data = { ...content, updatedAt: new Date().toISOString() };
  if (isFirebaseConfigured && db) {
    try { await setDoc(doc(db, 'siteSettings', 'content'), data); } catch { /* ignore */ }
  }
  try { localStorage.setItem(LS_KEY, JSON.stringify(data)); } catch { /* ignore */ }
}
