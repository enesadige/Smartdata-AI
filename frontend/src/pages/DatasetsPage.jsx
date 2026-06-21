import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import client from '../api/client'

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState([])
  const [deleteModal, setDeleteModal] = useState(null)

  useEffect(() => {
    client.get('/api/datasets-list/').then(r => setDatasets(r.data?.data || r.data || [])).catch(console.error)
  }, [])
  useEffect(() => { if (window.lucide) window.lucide.createIcons() })

  const handleDownloadCleaned = async (sessionId, fileName) => {
    try {
      const res = await client.get(`/api/analysis/${sessionId}/download-cleaned-file/`, {
        responseType: 'blob'
      })
      const blob = new Blob([res.data])
      const disposition = res.headers['content-disposition'] || ''
      let downloadName = `temizlenmis_${fileName || 'veri.csv'}`
      const match = disposition.match(/filename[*]?=["']?(?:UTF-8'')?([^"';]+)/i)
      if (match) downloadName = decodeURIComponent(match[1])

      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = downloadName
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    } catch (e) {
      alert('Dosya indirilemedi: ' + (e.response?.data?.message || e.message))
    }
  }

  const handleDelete = async () => {
    if (!deleteModal) return
    try {
      await client.delete(`/api/datasets/${deleteModal.id}/`)
      setDatasets(prev => prev.filter(d => d.id !== deleteModal.id))
    } catch { alert('Silme işlemi başarısız oldu.') }
    setDeleteModal(null)
  }

  return (
    <AppLayout>
      <div className="dashboard-header">
        <h1 className="page-title">Verilerim</h1>
        <p className="page-subtitle">Yüklediğiniz tüm veri setleri.</p>
      </div>
      <div className="card">
        <div className="card-header"><h2>Veri Setleri</h2></div>
        <div className="table-wrapper">
          <table className="data-table">
            <thead><tr><th>Dosya Adı</th><th>Tür</th><th>Kategori</th><th>Satır</th><th>Kolon</th><th>Tarih</th><th>İşlem</th></tr></thead>
            <tbody>
              {datasets.length === 0 ? (
                <tr><td colSpan="7" className="empty-state">Henüz hiç veri seti yüklenmemiş. <Link to="/upload">İlk dosyanızı yükleyin.</Link></td></tr>
              ) : datasets.map(ds => (
                <tr key={ds.id}>
                  <td data-label="Dosya Adı"><div className="file-info"><span>{ds.file_name}</span></div></td>
                  <td data-label="Tür"><span className="badge">{(ds.file_type || '').toUpperCase()}</span></td>
                  <td data-label="Kategori">{ds.data_category_display || ds.data_category}</td>
                  <td data-label="Satır">{ds.row_count}</td>
                  <td data-label="Kolon">{ds.column_count}</td>
                  <td data-label="Tarih">{ds.created_at}</td>
                  <td data-label="İşlem">
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'stretch', gap: '0.35rem', width: 'fit-content' }}>
                      {ds.original_file && <a href={ds.original_file} download className="btn btn-sm" style={{ background: 'rgba(99,102,241,0.1)', color: '#6366f1', border: '1px solid rgba(99,102,241,0.25)', display: 'flex', alignItems: 'center', gap: '0.35rem', padding: '0.22rem 0.7rem', fontSize: '0.79rem', borderRadius: 999 }}><i data-lucide="file-down" style={{ width: 13, height: 13 }}></i>Orijinalini İndir</a>}
                      {ds.has_cleaned_file && ds.session_id && <button onClick={() => handleDownloadCleaned(ds.session_id, ds.file_name)} className="btn btn-sm" style={{ background: 'rgba(16,185,129,0.1)', color: '#10b981', border: '1px solid rgba(16,185,129,0.25)', display: 'flex', alignItems: 'center', gap: '0.35rem', padding: '0.22rem 0.7rem', fontSize: '0.79rem', borderRadius: 999, cursor: 'pointer' }}><i data-lucide="download" style={{ width: 13, height: 13 }}></i>Temizlenmiş İndir</button>}
                      {ds.session_id && <Link to={`/wizard/${ds.session_id}`} className="btn btn-sm" style={{ background: 'rgba(245,158,11,0.1)', color: '#f59e0b', border: '1px solid rgba(245,158,11,0.25)', display: 'flex', alignItems: 'center', gap: '0.35rem', padding: '0.22rem 0.7rem', fontSize: '0.79rem', borderRadius: 999 }}><i data-lucide="pencil" style={{ width: 13, height: 13 }}></i>Düzenle</Link>}
                      <button onClick={() => setDeleteModal(ds)} className="btn btn-sm" style={{ background: 'rgba(239,68,68,0.1)', color: '#ef4444', border: '1px solid rgba(239,68,68,0.25)', display: 'flex', alignItems: 'center', gap: '0.35rem', padding: '0.22rem 0.7rem', fontSize: '0.79rem', borderRadius: 999, cursor: 'pointer' }}><i data-lucide="trash-2" style={{ width: 13, height: 13 }}></i>Sil</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {deleteModal && (
        <div style={{ position: 'fixed', inset: 0, zIndex: 9999, background: 'rgba(0,0,0,0.45)', backdropFilter: 'blur(4px)', display: 'flex', alignItems: 'center', justifyContent: 'center' }} onClick={(e) => { if (e.target === e.currentTarget) setDeleteModal(null) }}>
          <div style={{ background: '#fff', borderRadius: 16, padding: '2rem', maxWidth: 420, width: '90%', boxShadow: '0 24px 60px rgba(0,0,0,0.18)', textAlign: 'center' }}>
            <div style={{ width: 52, height: 52, borderRadius: '50%', background: 'rgba(239,68,68,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
              <i data-lucide="trash-2" style={{ width: 24, height: 24, color: '#ef4444' }}></i>
            </div>
            <h3 style={{ margin: '0 0 0.5rem', fontSize: '1.15rem', color: '#1e293b' }}>Veri seti silinsin mi?</h3>
            <p style={{ color: '#64748b', fontSize: '0.9rem', margin: '0 0 1.5rem' }}>"{deleteModal.file_name}" adlı veri seti</p>
            <p style={{ color: '#94a3b8', fontSize: '0.82rem', margin: '0 0 1.5rem' }}>Bu işlem geri alınamaz.</p>
            <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center' }}>
              <button onClick={() => setDeleteModal(null)} className="btn btn-secondary" style={{ minWidth: 100 }}>Vazgeç</button>
              <button onClick={handleDelete} className="btn btn-primary" style={{ minWidth: 100, background: '#ef4444', borderColor: '#ef4444' }}>Evet, Sil</button>
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  )
}
