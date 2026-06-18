import { useEffect, useState } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import './admin.css';
import { watchAuth } from './auth';
import AdminLogin from './AdminLogin';
import AdminLayout from './AdminLayout';
import Dashboard from './pages/Dashboard';
import MenuAdmin from './pages/MenuAdmin';
import RoomsAdmin from './pages/RoomsAdmin';
import GalleryAdmin from './pages/GalleryAdmin';
import ChefsAdmin from './pages/ChefsAdmin';
import TestimonialsAdmin from './pages/TestimonialsAdmin';
import EventsAdmin from './pages/EventsAdmin';
import OrdersAdmin from './pages/OrdersAdmin';
import ReservationsAdmin from './pages/ReservationsAdmin';
import HistoryAdmin from './pages/HistoryAdmin';
import ContentAdmin from './pages/ContentAdmin';

function useAuthState() {
  const [state, setState] = useState({ loading: true, loggedIn: false });
  useEffect(() => {
    const unsub = watchAuth((loggedIn) => setState({ loading: false, loggedIn }));
    return () => unsub && unsub();
  }, []);
  return state;
}

function Protected({ children }) {
  const { loading, loggedIn } = useAuthState();
  if (loading) {
    return (
      <div className="adm-root">
        <div className="adm-loading"><div className="adm-spinner" /></div>
      </div>
    );
  }
  if (!loggedIn) return <Navigate to="/admin/login" replace />;
  return children;
}

export default function AdminApp() {
  return (
    <Routes>
      <Route path="login" element={<AdminLogin />} />
      <Route
        element={
          <Protected>
            <AdminLayout />
          </Protected>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="menu" element={<MenuAdmin />} />
        <Route path="rooms" element={<RoomsAdmin />} />
        <Route path="gallery" element={<GalleryAdmin />} />
        <Route path="chefs" element={<ChefsAdmin />} />
        <Route path="testimonials" element={<TestimonialsAdmin />} />
        <Route path="events" element={<EventsAdmin />} />
        <Route path="orders" element={<OrdersAdmin />} />
        <Route path="reservations" element={<ReservationsAdmin />} />
        <Route path="history" element={<HistoryAdmin />} />
        <Route path="content" element={<ContentAdmin />} />
      </Route>
      <Route path="*" element={<Navigate to="/admin" replace />} />
    </Routes>
  );
}
