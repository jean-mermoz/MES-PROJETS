import { useState } from 'react';
import { NavLink, Outlet, useNavigate, useLocation, Link } from 'react-router-dom';
import { logout } from './auth';
import {
  IconDashboard, IconMenu, IconBed, IconImage, IconChef,
  IconStar, IconEvent, IconLogout, IconHamburger, IconOrder,
  IconBooking, IconContent, IconBell, IconHistory,
} from './icons';
import { useOrderNotifications, useNavBadges } from './useOrderNotifications';

const NAV = [
  { to: '/admin',              label: 'Tableau de bord', icon: IconDashboard, end: true },
  { to: '/admin/orders',       label: 'Commandes',        icon: IconOrder,   badgeKey: 'orders'       },
  { to: '/admin/reservations', label: 'Réservations',     icon: IconBooking, badgeKey: 'reservations' },
  { to: '/admin/history',      label: 'Historique',       icon: IconHistory  },
  { to: '/admin/content',      label: 'Textes du site',   icon: IconContent  },
  { to: '/admin/menu',         label: 'Menu',             icon: IconMenu     },
  { to: '/admin/rooms',        label: 'Chambres',         icon: IconBed      },
  { to: '/admin/gallery',      label: 'Galerie',          icon: IconImage    },
  { to: '/admin/chefs',        label: 'Chefs',            icon: IconChef     },
  { to: '/admin/testimonials', label: 'Avis',             icon: IconStar     },
  { to: '/admin/events',       label: 'Événements',       icon: IconEvent    },
];

const TITLES = {
  '/admin':              { title: 'Tableau de bord',   sub: "Vue d'ensemble de VILLA LTJ"                  },
  '/admin/orders':       { title: 'Commandes',         sub: 'Livraisons et commandes en salle'             },
  '/admin/reservations': { title: 'Réservations',      sub: 'Tables, chambres et événements'               },
  '/admin/content':      { title: 'Textes du site',    sub: 'Modifiez tous les textes sans toucher au code' },
  '/admin/menu':         { title: 'Gestion du Menu',   sub: 'Entrées, plats et desserts'                   },
  '/admin/rooms':        { title: 'Chambres & Suites', sub: "Gérer l'hébergement"                          },
  '/admin/gallery':      { title: 'Galerie Photos',    sub: 'Images du site'                               },
  '/admin/chefs':        { title: 'Nos Chefs',         sub: "L'équipe en cuisine"                          },
  '/admin/testimonials': { title: 'Avis Clients',      sub: 'Témoignages affichés'                         },
  '/admin/events':       { title: 'Événements',        sub: 'Privatisation & célébrations'                 },
  '/admin/history':      { title: 'Historique',         sub: 'Toutes les commandes et réservations reçues'  },
};

/* ── Cloche de notification ──────────────────────────────── */
function NotifBell({ unread, recent, bellOpen, setBellOpen, markRead }) {
  return (
    <div className="adm-bell-wrap">
      <button
        className={`adm-bell-btn${unread > 0 ? ' has-notif' : ''}`}
        onClick={() => setBellOpen(p => !p)}
        aria-label="Notifications"
      >
        <IconBell />
        {unread > 0 && <span className="adm-bell-badge">{unread > 9 ? '9+' : unread}</span>}
      </button>

      {bellOpen && (
        <>
          <div className="adm-bell-overlay" onClick={() => setBellOpen(false)} />
          <div className="adm-bell-dropdown">
            <div className="adm-bell-head">
              <span className="adm-bell-head-title">Notifications</span>
              {unread > 0 && (
                <button className="adm-bell-mark-read" onClick={markRead}>
                  Tout marquer lu
                </button>
              )}
            </div>

            {recent.length === 0 ? (
              <div className="adm-bell-empty">Aucune nouvelle alerte pour l&apos;instant.</div>
            ) : (
              <ul className="adm-bell-list">
                {recent.map(n => (
                  <li key={n.id} className={`adm-bell-item adm-bell-${n.kind}`}>
                    <span className="adm-bell-item-icon">{n.kind === 'order' ? '🛒' : '📅'}</span>
                    <div className="adm-bell-item-body">
                      <div className="adm-bell-item-name">{n.name}</div>
                      <div className="adm-bell-item-detail">{n.detail}{n.total ? ` — ${n.total}` : ''}</div>
                    </div>
                    <span className="adm-bell-item-ts">{n.ts}</span>
                  </li>
                ))}
              </ul>
            )}

            <div className="adm-bell-footer">
              <Link to="/admin/orders"       onClick={() => setBellOpen(false)} className="adm-bell-footer-link">Voir commandes →</Link>
              <Link to="/admin/reservations" onClick={() => setBellOpen(false)} className="adm-bell-footer-link">Voir réservations →</Link>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

/* ── Toast stack ─────────────────────────────────────────── */
function ToastStack({ toasts, dismiss }) {
  if (toasts.length === 0) return null;
  return (
    <div className="adm-toast-stack" aria-live="polite">
      {toasts.map(t => (
        <div key={t.id} className={`adm-toast adm-toast-${t.kind}`}>
          <span className="adm-toast-icon">{t.kind === 'order' ? '🛒' : '📅'}</span>
          <div className="adm-toast-body">
            <div className="adm-toast-title">
              {t.kind === 'order' ? 'Nouvelle commande !' : 'Nouvelle réservation !'}
            </div>
            <div className="adm-toast-sub">{t.name}{t.total ? ` — ${t.total}` : ''}</div>
            {t.detail && <div className="adm-toast-detail">{t.detail}</div>}
          </div>
          <button className="adm-toast-close" onClick={() => dismiss(t.id)} aria-label="Fermer">✕</button>
          <div className="adm-toast-bar" />
        </div>
      ))}
    </div>
  );
}

/* ── Layout principal ────────────────────────────────────── */
export default function AdminLayout() {
  const navigate  = useNavigate();
  const location  = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const badges = useNavBadges();
  const { toasts, unread, recent, bellOpen, setBellOpen, markRead, dismiss } = useOrderNotifications();

  const handleLogout = async () => {
    await logout();
    navigate('/admin/login', { replace: true });
  };

  const header = TITLES[location.pathname] || { title: 'Administration', sub: '' };

  return (
    <div className="adm-root">
      <div className="adm-layout">
        <div className={`adm-backdrop${sidebarOpen ? ' show' : ''}`} onClick={() => setSidebarOpen(false)} />

        {/* ─ Sidebar ─ */}
        <aside className={`adm-sidebar${sidebarOpen ? ' open' : ''}`}>
          <div className="adm-sidebar-logo">
            <div className="adm-brand">VILLA <span>LTJ</span></div>
            <span className="adm-brand-sub">Administration</span>
          </div>

          <nav className="adm-nav">
            {NAV.map(({ to, label, icon: Icon, end, badgeKey }) => {
              const badgeVal = badgeKey ? badges[badgeKey] : 0;
              return (
                <NavLink
                  key={to}
                  to={to}
                  end={end}
                  className={({ isActive }) => `adm-nav-item${isActive ? ' active' : ''}`}
                  onClick={() => setSidebarOpen(false)}
                >
                  <Icon />
                  {label}
                  {badgeVal > 0 && (
                    <span className="adm-nav-badge">{badgeVal > 9 ? '9+' : badgeVal}</span>
                  )}
                </NavLink>
              );
            })}
          </nav>

          <div className="adm-sidebar-footer">
            <button className="adm-logout" onClick={handleLogout}>
              <IconLogout />
              Déconnexion
            </button>
            <a className="adm-view-site" href="/" target="_blank" rel="noreferrer">
              Voir le site →
            </a>
          </div>
        </aside>

        {/* ─ Contenu principal ─ */}
        <div className="adm-content">
          <header className="adm-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <button className="adm-hamburger" onClick={() => setSidebarOpen(v => !v)} aria-label="Menu">
                <IconHamburger />
              </button>
              <div>
                <h1>{header.title}</h1>
                {header.sub && <div className="adm-header-sub">{header.sub}</div>}
              </div>
            </div>

            <div className="adm-header-actions">
              <NotifBell
                unread={unread}
                recent={recent}
                bellOpen={bellOpen}
                setBellOpen={setBellOpen}
                markRead={markRead}
              />
            </div>
          </header>

          <main className="adm-main">
            <Outlet />
          </main>
        </div>
      </div>

      {/* ─ Toasts ─ */}
      <ToastStack toasts={toasts} dismiss={dismiss} />
    </div>
  );
}
