import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import client from '../api/client'

export default function DashboardPage() {
  const [stats, setStats] = useState({ total_files: 0, active_sessions: 0, completed: 0 })
  const [datasets, setDatasets] = useState([])

  useEffect(() => {
    client.get('/api/dashboard/').then(r => {
      const d = r.data
      setStats({ total_files: d.total_files || 0, active_sessions: d.active_sessions || 0, completed: d.completed_sessions || 0 })
      setDatasets(d.datasets || [])
    }).catch(console.error)
  }, [])

  useEffect(() => { if (window.lucide) window.lucide.createIcons() })

  return (
    <AppLayout>
      <div className="stats-circles-container">
        <div className="stat-circle">
          <div className="stat-icon"><i data-lucide="database"></i></div>
          <div className="value">{stats.total_files}</div>
          <div className="label">Toplam Veri Seti</div>
        </div>
        <div className="stat-circle">
          <div className="stat-icon"><i data-lucide="activity"></i></div>
          <div className="value">{stats.active_sessions}</div>
          <div className="label">Aktif Analizler</div>
        </div>
        <div className="stat-circle">
          <div className="stat-icon"><i data-lucide="check-circle"></i></div>
          <div className="value">{stats.completed}</div>
          <div className="label">Tamamlanan</div>
        </div>
      </div>

      <div className="card recent-activity">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
          <h2 style={{ margin: 0 }}>Veri Setleri İşlemlerim</h2>
        </div>
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr><th>Dosya Adı</th><th>Tür</th><th>Satır Sayısı</th><th>Durum</th><th>Tarih</th><th>İşlem</th></tr>
            </thead>
            <tbody>
              {datasets.length === 0 ? (
                <tr><td colSpan="6" className="empty-state">Henüz hiç veri seti yüklenmemiş. <Link to="/upload" style={{ color: 'var(--primary)' }}>İlk dosyanızı yükleyin.</Link></td></tr>
              ) : datasets.map(ds => (
                <tr key={ds.id}>
                  <td data-label="Dosya Adı"><div className="file-info"><i data-lucide="file-spreadsheet" className="file-icon"></i><span>{ds.file_name}</span></div></td>
                  <td data-label="Tür"><span className="badge">{(ds.file_type || '').toUpperCase()}</span></td>
                  <td data-label="Satır Sayısı">{ds.row_count}</td>
                  <td data-label="Durum">
                    {ds.session_status === 'completed' ? <span className="status-pill success">Tamamlandı</span> :
                     ds.session_status === 'failed' ? <span className="status-pill error">Hata</span> :
                     ds.session_id ? <span className="status-pill active">Devam ediyor</span> :
                     <span className="status-pill">Bekliyor</span>}
                  </td>
                  <td data-label="Tarih">{ds.created_at}</td>
                  <td data-label="İşlem">
                    {ds.session_id && (
                      ds.session_status === 'completed' ?
                        <Link to="/reports" title="Raporları Görüntüle" style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 36, height: 36, borderRadius: '50%', background: 'rgba(16,185,129,0.12)', textDecoration: 'none' }}>
                          <i data-lucide="check" style={{ width: 18, height: 18, color: '#10b981', strokeWidth: 2.5 }}></i>
                        </Link>
                      : <Link to={`/wizard/${ds.session_id}`} className="btn btn-sm btn-secondary"><i data-lucide="play-circle"></i></Link>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppLayout>
  )
}
