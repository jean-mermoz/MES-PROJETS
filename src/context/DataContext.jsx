import { createContext, useContext, useEffect, useState } from 'react';
import { db, isFirebaseConfigured } from '../firebase';
import { collection, getDocs } from 'firebase/firestore';
import { menuData as staticMenu, roomsData as staticRooms } from '../data/menuData';
import {
  chefsData as staticChefs,
  testimonialsData as staticTestimonials,
  galleryData as staticGallery,
  eventsData as staticEvents,
} from '../data/staticData';

const DataContext = createContext(null);

// localStorage keys used in demo mode (no Firebase).
export const LS_KEYS = {
  menu: 'villaltj_menu',
  rooms: 'villaltj_rooms',
  chefs: 'villaltj_chefs',
  testimonials: 'villaltj_testimonials',
  gallery: 'villaltj_gallery',
  events: 'villaltj_events',
};

// Read a value from localStorage, falling back to a default.
function readLS(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    if (raw) return JSON.parse(raw);
  } catch {
    /* ignore parse errors */
  }
  return fallback;
}

export function DataProvider({ children }) {
  const [menuData, setMenuData] = useState(staticMenu);
  const [roomsData, setRoomsData] = useState(staticRooms);
  const [chefsData, setChefsData] = useState(staticChefs);
  const [testimonialsData, setTestimonialsData] = useState(staticTestimonials);
  const [galleryData, setGalleryData] = useState(staticGallery);
  const [eventsData, setEventsData] = useState(staticEvents);
  const [loading, setLoading] = useState(true);

  const loadFromFirestore = async () => {
    try {
      // Menu: collection "menu" with docs holding { category, ...fields }
      const buckets = { entrees: [], plats: [], desserts: [] };
      const menuSnap = await getDocs(collection(db, 'menu'));
      menuSnap.forEach((d) => {
        const data = { id: d.id, ...d.data() };
        const cat = data.category || 'plats';
        if (buckets[cat]) buckets[cat].push(data);
      });
      const hasMenu = menuSnap.size > 0;

      const grab = async (name) => {
        const snap = await getDocs(collection(db, name));
        return { items: snap.docs.map((d) => ({ id: d.id, ...d.data() })), size: snap.size };
      };

      const rooms = await grab('rooms');
      const chefs = await grab('chefs');
      const testimonials = await grab('testimonials');
      const gallery = await grab('gallery');
      const events = await grab('events');

      setMenuData(hasMenu ? buckets : staticMenu);
      setRoomsData(rooms.size ? rooms.items : staticRooms);
      setChefsData(chefs.size ? chefs.items : staticChefs);
      setTestimonialsData(testimonials.size ? testimonials.items : staticTestimonials);
      setGalleryData(gallery.size ? gallery.items : staticGallery);
      setEventsData(events.size ? events.items : staticEvents);
    } catch (err) {
      console.warn('[DataContext] Firestore read failed, using static data.', err);
    } finally {
      setLoading(false);
    }
  };

  const loadFromLocalStorage = () => {
    setMenuData(readLS(LS_KEYS.menu, staticMenu));
    setRoomsData(readLS(LS_KEYS.rooms, staticRooms));
    setChefsData(readLS(LS_KEYS.chefs, staticChefs));
    setTestimonialsData(readLS(LS_KEYS.testimonials, staticTestimonials));
    setGalleryData(readLS(LS_KEYS.gallery, staticGallery));
    setEventsData(readLS(LS_KEYS.events, staticEvents));
    setLoading(false);
  };

  useEffect(() => {
    if (isFirebaseConfigured && db) {
      loadFromFirestore();
    } else {
      loadFromLocalStorage();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const reloadGallery = async () => {
    if (isFirebaseConfigured && db) {
      try {
        const snap = await getDocs(collection(db, 'gallery'));
        const items = snap.docs.map((d) => ({ id: d.id, ...d.data() }));
        setGalleryData(items.length ? items : staticGallery);
        return;
      } catch { /* fallback */ }
    }
    setGalleryData(readLS(LS_KEYS.gallery, staticGallery));
  };

  const value = {
    menuData,
    roomsData,
    chefsData,
    testimonialsData,
    galleryData,
    eventsData,
    loading,
    reloadGallery,
  };

  return <DataContext.Provider value={value}>{children}</DataContext.Provider>;
}

export function useData() {
  const ctx = useContext(DataContext);
  if (!ctx) {
    return {
      menuData: staticMenu,
      roomsData: staticRooms,
      chefsData: staticChefs,
      testimonialsData: staticTestimonials,
      galleryData: staticGallery,
      eventsData: staticEvents,
      loading: false,
      reloadGallery: () => {},
    };
  }
  return ctx;
}
