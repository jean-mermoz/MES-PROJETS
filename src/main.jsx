import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import './index.css'
import App from './App.jsx'
import AdminApp from './admin/AdminApp.jsx'
import { DataProvider } from './context/DataContext.jsx'
import { SiteContentProvider } from './context/SiteContentContext.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <SiteContentProvider>
    <DataProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/admin/*" element={<AdminApp />} />
          <Route path="/*" element={<App />} />
        </Routes>
      </BrowserRouter>
    </DataProvider>
    </SiteContentProvider>
  </StrictMode>,
)
