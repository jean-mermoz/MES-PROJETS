import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useData } from '../../context/DataContext';
import { getLocalOrders, getLocalReservations } from '../../utils/saveOrder';
import {
  IconMenu, IconBed, IconChef, IconStar, IconImage, IconEvent, IconOrder, IconBooking,
} from '../icons';

export default function Dashboard() {
  const { menuData, roomsData, chefsData, testimonialsData, galleryData, eventsData } = useData();
  const [orderCount, setOrderCount] = useState(0);
  const [resCount,   setResCount]   = useState(0);

  useEffect(() => {
    setOrderCount(getLocalOrders().length);
    setResCount(getLocalReservations().length);
  }, []);

  const dishCount =
    (menuData?.entrees?.length || 0) +
    (menuData?.plats?.length || 0) +
    (menuData?.desserts?.length || 0);

  const newOrders = getLocalOrders().filter(o => o.status === 'nouveau').length;
  const newRes    = getLocalReservations().filter(r => r.status === 'nouveau').length;

  const stats = [
    { label: 'Commandes', value: orderCount, icon: IconOrder, badge: newOrders, to: '/admin/orders' },
    { label: 'Réservations', value: resCount, icon: IconBooking, badge: newRes, to: '/admin/reservations' },
    { label: 'Plats au menu', value: dishCount, icon: IconMenu, to: '/admin/menu' },
    { label: 'Chambres', value: roomsData?.length || 0, icon: IconBed, to: '/admin/rooms' },
    { label: 'Chefs', value: chefsData?.length || 0, icon: IconChef, to: '/admin/chefs' },
    { label: 'Avis clients', value: testimonialsData?.length || 0, icon: IconStar, to: '/admin/testimonials' },
  ];

  const links = [
    { to: '/admin/orders',       label: 'Voir les commandes',     icon: IconOrder },
    { to: '/admin/reservations', label: 'Voir les réservations',  icon: IconBooking },
    { to: '/admin/menu',         label: 'Gérer le menu',          icon: IconMenu },
    { to: '/admin/rooms',        label: 'Gérer les chambres',     icon: IconBed },
    { to: '/admin/gallery',      label: 'Gérer la galerie',       icon: IconImage },
    { to: '/admin/events',       label: 'Gérer les événements',   icon: IconEvent },
  ];

  return (
    <>

      <div className="adm-stats-grid">
        {stats.map(({ label, value, icon: Icon, badge, to }) => (
          <Link className="adm-stat" key={label} to={to} style={{ textDecoration: 'none' }}>
            <div className="adm-stat-icon" style={{ position: 'relative' }}>
              <Icon />
              {badge > 0 && <span className="adm-stat-badge">{badge}</span>}
            </div>
            <div>
              <div className="adm-stat-value">{value}</div>
              <div className="adm-stat-label">{label}</div>
            </div>
          </Link>
        ))}
      </div>

      <h2 className="adm-section-title">Accès rapides</h2>
      <div className="adm-quick-grid">
        {links.map(({ to, label, icon: Icon }) => (
          <Link className="adm-quick-link" to={to} key={to}>
            <Icon />
            {label}
          </Link>
        ))}
      </div>
    </>
  );
}
