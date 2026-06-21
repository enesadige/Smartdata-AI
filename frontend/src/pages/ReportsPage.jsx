import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import client from '../api/client'

export default function ReportsPage() {
  const [sessions, setSessions] = useState([])
  useEffect(() => {
    client.get('/api/reports/').then(r => setSessions(r.data?.data || r.data || [])).catch(console.error)
  }, [])
  useEffect(() => { if (window.lucide) window.lucide.createIcons() })

  return (
    <AppLayout>
      <div className="dashboard-header">
        <h1 className="page-title">Raporlar</h1>
        <p className="page-subtitle">Tamamlanmış analizlerinizin raporları.</p>
      </div>
      <div className="card">
        <div className="table-wrapper">
          <table className="data-table">
            <thead><tr><th>Veri Seti</th><th>Mod</th><th>Durum</th><th>Tamamlanma</th><th>İşlem</th></tr></thead>
            <tbody>
              {sessions.length === 0 ? (
                <tr><td colSpan="5" className="empty-state">Henüz tamamlanmış bir analiz yok.</td></tr>
              ) : sessions.map(s => (
                <tr key={s.id}>
                  <td data-label="Veri Seti"><div className="file-info"><i data-lucide="file-text" className="file-icon"></i><span>{s.file_name || s.dataset_name}</span></div></td>
                  <td data-label="Mod"><span className="badge">{s.mode_display || s.mode}</span></td>
                  <td data-label="Durum"><span className="status-pill success">{s.status_display || 'Tamamlandı'}</span></td>
                  <td data-label="Tamamlanma">{s.updated_at}</td>
                  <td data-label="İşlem"><Link to={`/wizard/${s.id}?step=5&view=report`} className="btn btn-sm btn-secondary"><i data-lucide="eye"></i> Görüntüle</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppLayout>
  )
}
