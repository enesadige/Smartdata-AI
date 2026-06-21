import { useState, useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import client from '../api/client'

export default function UploadPage() {
  const [fileName, setFileName] = useState('')
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const fileRef = useRef(null)
  const navigate = useNavigate()

  useEffect(() => { if (window.lucide) window.lucide.createIcons() })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!fileRef.current?.files?.length) { setError('Lütfen bir dosya seçin.'); return }
    setUploading(true)
    const formData = new FormData(e.target)
    try {
      const res = await client.post('/api/datasets/', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
      const data = res.data
      if (data.success) {
        navigate(`/wizard/${data.data.analysis_session.id}`)
      } else {
        setError(data.message || 'Yükleme sırasında bir hata oluştu.')
        setUploading(false)
      }
    } catch (err) {
      setError('Sunucu bağlantı hatası. Lütfen tekrar deneyin.')
      setUploading(false)
    }
  }

  return (
    <AppLayout>
      <style>{`
        .upload-card { max-width: 640px; margin: 2rem auto; }
        .upload-header { margin-bottom: 2rem; }
        .drop-zone { border: 2px dashed var(--border); border-radius: 16px; padding: 3rem; text-align: center; cursor: pointer; transition: all 0.3s; margin-bottom: 2rem; background: #FFFFFF; }
        .drop-zone:hover, .drop-zone.drag-over { border-color: var(--primary); background: rgba(0, 68, 255, 0.05); }
        .drop-zone.has-file { border-style: solid; border-color: var(--primary); background: rgba(0, 68, 255, 0.08); }
        .large-icon { width: 48px; height: 48px; color: var(--primary); margin-bottom: 1rem; }
        .form-group { margin-bottom: 1.5rem; }
        .form-group label { display: block; color: var(--text-main); font-size: 0.9rem; margin-bottom: 0.5rem; font-weight: 600; }
        .form-input { width: 100%; padding: 0.75rem 1rem; border-radius: 10px; background: #FFFFFF; border: 1px solid var(--border); color: var(--text-main); margin-top: 0.25rem; font-size: 0.9rem; transition: border-color 0.3s, box-shadow 0.3s; }
        .form-input:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(0, 68, 255, 0.1); }
        textarea.form-input { resize: vertical; font-family: inherit; }
        select.form-input { cursor: pointer; }
        .btn-block { width: 100%; justify-content: center; font-size: 1rem; padding: 1rem; }
        .spin { animation: spin 1.5s linear infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .file-name-display { display: block; margin-top: 1rem; color: var(--primary); font-weight: 600; }
        .upload-error { background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); color: #ef4444; padding: 0.75rem 1rem; border-radius: 10px; margin-bottom: 1rem; font-size: 0.9rem; }
      `}</style>
      <div className="card upload-card">
        <div className="upload-header">
          <h1 className="page-title">Yeni Veri Seti Yükle</h1>
          <p className="page-subtitle">Excel veya CSV dosyanızı yükleyin. Sistem dosyanızı inceleyip adım adım ne yapılması gerektiğini gösterecek.</p>
        </div>
        <form id="upload-form" onSubmit={handleSubmit} encType="multipart/form-data">
          <div className={`drop-zone${dragOver ? ' drag-over' : ''}${fileName ? ' has-file' : ''}`}
            onClick={() => fileRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => { e.preventDefault(); setDragOver(false); if (e.dataTransfer.files.length) { fileRef.current.files = e.dataTransfer.files; setFileName(e.dataTransfer.files[0].name) } }}>
            <div className="drop-zone-content">
              <i data-lucide="upload-cloud" className="large-icon"></i>
              <h3>Dosyayı sürükleyip bırakın</h3>
              <p>veya bilgisayarınızdan seçmek için tıklayın</p>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: '0.5rem' }}>Desteklenen: CSV, XLSX, XLS — Maks 10 MB</p>
              <input type="file" name="original_file" ref={fileRef} hidden accept=".csv,.xlsx,.xls" onChange={() => { if (fileRef.current.files.length) setFileName(fileRef.current.files[0].name) }} />
              {fileName && <span className="file-name-display">{fileName}</span>}
            </div>
          </div>
          <div className="form-group">
            <label>Bu dosya neyle ilgili? Kısaca yazın.</label>
            <textarea name="user_description" className="form-input" rows="2" placeholder="Örn: Bu bir elbise dükkanının aylık satış verisi."></textarea>
          </div>
          <div className="form-group">
            <label>Veri Kategorisi</label>
            <select name="data_category" className="form-input">
              <option value="unknown">Bilmiyorum</option>
              <option value="sales">Satış verisi</option>
              <option value="stock">Stok verisi</option>
              <option value="purchase">Alış / Tedarik verisi</option>
              <option value="income_expense">Gelir-Gider verisi</option>
              <option value="customer">Müşteri verisi</option>
              <option value="product">Ürün listesi</option>
              <option value="invoice">Fatura / İşlem verisi</option>
              <option value="other">Diğer</option>
            </select>
          </div>
          <input type="hidden" name="storage_preference" value="keep_all" />
          {error && <div className="upload-error">{error}</div>}
          <button type="submit" className="btn btn-primary btn-block" disabled={uploading}>
            {uploading ? <><i data-lucide="loader-2" className="spin"></i> Dosya yükleniyor...</> : <><i data-lucide="zap"></i> Analizi Başlat</>}
          </button>
        </form>
      </div>
    </AppLayout>
  )
}
