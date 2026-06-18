// Auth helpers — Firebase Auth when configured, otherwise a demo login.
import { auth, isFirebaseConfigured } from '../firebase';
import {
  signInWithEmailAndPassword,
  signOut as fbSignOut,
  onAuthStateChanged,
} from 'firebase/auth';

const DEMO_EMAIL = 'admin';
const DEMO_PASSWORD = 'admin1234';
const SESSION_KEY = 'villaltj_admin_session';

export const usingFirebaseAuth = () => isFirebaseConfigured && !!auth;

export async function login(email, password) {
  if (usingFirebaseAuth()) {
    await signInWithEmailAndPassword(auth, email, password);
    return true;
  }
  // Demo mode
  if (email.trim().toLowerCase() === DEMO_EMAIL && password === DEMO_PASSWORD) {
    sessionStorage.setItem(SESSION_KEY, '1');
    return true;
  }
  throw new Error('Identifiants incorrects.');
}

export async function logout() {
  if (usingFirebaseAuth()) {
    await fbSignOut(auth);
    return;
  }
  sessionStorage.removeItem(SESSION_KEY);
}

// Subscribe to auth state. Calls cb(isLoggedIn) and returns an unsubscribe fn.
export function watchAuth(cb) {
  if (usingFirebaseAuth()) {
    return onAuthStateChanged(auth, (user) => cb(!!user));
  }
  cb(sessionStorage.getItem(SESSION_KEY) === '1');
  return () => {};
}

export { DEMO_EMAIL, DEMO_PASSWORD };
