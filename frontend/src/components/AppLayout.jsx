import { NavLink, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import NetworkCanvas from './NetworkCanvas'
import client from '../api/client'

/*
  base.html'deki sidebar + topbar yapısının birebir React versiyonu.
  İçeri {children} olarak sayfa içeriği gelecek.
*/
export default function AppLayout({ children, pageTitle }) {
  const navigate = useNavigate()
  const [user, setUser] = useState(null)

  useEffect(() => {
    client.get('/api/auth/me/').then(r => setUser(r.data)).catch(() => {
      navigate('/login')
    })
  }, [])

  useEffect(() => {
    if (window.lucide) window.lucide.createIcons()
  })

  const handleLogout = async () => {
    try { await client.post('/api/auth/logout/') } catch {}
    localStorage.removeItem('access_token')
    navigate('/login')
  }

  return (
    <>
      <div className="app-container">
        {/* Sidebar – base.html'den birebir */}
        <aside className="sidebar">
          <div className="sidebar-header">
            <div className="logo">
              <div className="logo-icon">
                <img src="/img/logo.png" alt="SmartData AI" />
              </div>
              <span>SmartData <span className="ai-text">AI</span></span>
            </div>
          </div>
          <nav className="sidebar-nav">
            <NavLink to="/dashboard" className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}>
              <i data-lucide="layout-dashboard"></i> Dashboard
            </NavLink>
            {user?.is_superuser && (
              <NavLink to="/admin-dashboard" className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`} style={{ color: '#818cf8' }}>
                <i data-lucide="shield"></i> Admin Paneli
              </NavLink>
            )}
            <NavLink to="/upload" className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}>
              <i data-lucide="upload-cloud"></i> Yeni Analiz
            </NavLink>
            <NavLink to="/datasets" className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}>
              <i data-lucide="database"></i> Verilerim
            </NavLink>
            <NavLink to="/reports" className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}>
              <i data-lucide="bar-chart-3"></i> Raporlar
            </NavLink>
          </nav>
          <div className="sidebar-footer">
            <div className="user-info">
              <div className="avatar">{user?.username?.charAt(0).toUpperCase() || 'U'}</div>
              <div className="details">
                <p className="name">{user?.username || '...'}</p>
                <a href="#" onClick={(e) => { e.preventDefault(); handleLogout() }} className="logout-link">Çıkış Yap</a>
              </div>
            </div>
          </div>
        </aside>

        {/* Main Content – base.html'den birebir */}
        <main className="main-content">
          <header className="top-bar">
            <div className="header-welcome" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div>
                <h1 className="page-title" style={{ marginBottom: 0, fontSize: '1.5rem', lineHeight: 1.2 }}>
                  Hoş Geldin,
                  <span style={{ color: 'var(--text-main)', fontWeight: 800 }}> {user?.username || '...'}</span>
                </h1>
                <p className="page-subtitle" style={{ margin: 0, fontSize: '0.9rem' }}>Verilerinizden anlamlı içgörüler çıkarma zamanı.</p>
              </div>
            </div>
            <div className="top-bar-actions">
              <NavLink to="/upload" className="hero-svc-btn primary" style={{ padding: '0.6rem 1.5rem', fontSize: '0.9rem', margin: 0 }}>
                <i data-lucide="plus"></i> Yeni Analiz
              </NavLink>
            </div>
          </header>

          <div className="content-wrapper">
            {children}
          </div>
        </main>
      </div>

      {/* Mobil Alt Navigasyon (Sadece Mobilde Görünür) */}
      <nav className="mobile-bottom-nav">
        <NavLink to="/dashboard" className={({ isActive }) => `mobile-nav-item${isActive ? ' active' : ''}`}>
          <i data-lucide="layout-dashboard"></i>
          <span>Özet</span>
        </NavLink>
        <NavLink to="/upload" className={({ isActive }) => `mobile-nav-item${isActive ? ' active' : ''}`}>
          <i data-lucide="upload-cloud"></i>
          <span>Analiz</span>
        </NavLink>
        <NavLink to="/datasets" className={({ isActive }) => `mobile-nav-item${isActive ? ' active' : ''}`}>
          <i data-lucide="database"></i>
          <span>Veriler</span>
        </NavLink>
        <NavLink to="/reports" className={({ isActive }) => `mobile-nav-item${isActive ? ' active' : ''}`}>
          <i data-lucide="bar-chart-3"></i>
          <span>Raporlar</span>
        </NavLink>
      </nav>

      <NetworkCanvas />
    </>
  )
}
