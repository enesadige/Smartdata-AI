import { useEffect, useState } from 'react'
import AppLayout from '../components/AppLayout'
import client from '../api/client'
import { Line, Doughnut } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
)

export default function AdminDashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    client.get('/api/admin/dashboard-stats/')
      .then(r => {
        setStats(r.data?.data || r.data)
        setLoading(false)
        if (window.lucide) {
          setTimeout(() => window.lucide.createIcons(), 100)
        }
      })
      .catch(err => {
        setError('İstatistikler yüklenirken hata oluştu.')
        setLoading(false)
      })
  }, [])

  if (loading) {
    return (
      <AppLayout pageTitle="Admin Dashboard">
        <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
          Yükleniyor...
        </div>
      </AppLayout>
    )
  }

  if (error || !stats) {
    return (
      <AppLayout pageTitle="Admin Dashboard">
        <div style={{ textAlign: 'center', padding: '3rem', color: '#ef4444' }}>
          {error || 'Veri bulunamadı.'}
        </div>
      </AppLayout>
    )
  }

  const { kpis, recent_users, recent_datasets, categories, uploads_by_date } = stats

  const lineChartData = {
    labels: uploads_by_date.map(i => i.date),
    datasets: [
      {
        label: 'Yüklenen Dosya',
        data: uploads_by_date.map(i => i.count),
        borderColor: '#4f46e5',
        backgroundColor: 'rgba(79, 70, 229, 0.2)',
        tension: 0.3,
        fill: true,
      }
    ]
  }

  const lineChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        titleColor: '#1e293b',
        bodyColor: '#1e293b',
        borderColor: '#e2e8f0',
        borderWidth: 1,
      }
    },
    scales: {
      y: { 
        beginAtZero: true, 
        ticks: { stepSize: 1, color: '#64748b' },
        grid: { color: '#f1f5f9' }
      },
      x: {
        ticks: { color: '#64748b' },
        grid: { display: false }
      }
    }
  }

  const categoryColors = [
    '#4f46e5', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#0ea5e9', '#ec4899', '#64748b'
  ]

  const doughnutData = {
    labels: categories.map(c => c.data_category_display),
    datasets: [
      {
        data: categories.map(c => c.count),
        backgroundColor: categoryColors.slice(0, categories.length),
        borderWidth: 0,
      }
    ]
  }

  const doughnutOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { 
        position: 'right',
        labels: { color: '#475569' }
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        titleColor: '#1e293b',
        bodyColor: '#1e293b',
        borderColor: '#e2e8f0',
        borderWidth: 1,
      }
    }
  }

  return (
    <AppLayout pageTitle="Admin Dashboard">
      <div className="dashboard-wrapper">
        <h2 style={{ marginBottom: '1.5rem', fontSize: '1.25rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <i data-lucide="shield"></i> Sistem Yönetim Paneli
        </h2>

        {/* KPI Cards */}
        <div className="kpi-grid" style={{
          display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem'
        }}>
          <div className="card" style={{ padding: '1.5rem' }}>
            <div className="stat-icon" style={{ color: '#4f46e5', marginBottom: '1rem' }}><i data-lucide="users"></i></div>
            <div className="stat-value" style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-main)' }}>{kpis.total_users}</div>
            <div className="stat-label" style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Toplam Kullanıcı</div>
          </div>
          <div className="card" style={{ padding: '1.5rem' }}>
            <div className="stat-icon" style={{ color: '#10b981', marginBottom: '1rem' }}><i data-lucide="database"></i></div>
            <div className="stat-value" style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-main)' }}>{kpis.total_datasets}</div>
            <div className="stat-label" style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Analiz Edilen Dosya</div>
          </div>
          <div className="card" style={{ padding: '1.5rem' }}>
            <div className="stat-icon" style={{ color: '#f59e0b', marginBottom: '1rem' }}><i data-lucide="bar-chart-2"></i></div>
            <div className="stat-value" style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-main)' }}>{kpis.total_reports}</div>
            <div className="stat-label" style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Üretilen Rapor</div>
          </div>
          <div className="card" style={{ padding: '1.5rem' }}>
            <div className="stat-icon" style={{ color: '#ef4444', marginBottom: '1rem' }}><i data-lucide="sparkles"></i></div>
            <div className="stat-value" style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-main)' }}>{kpis.total_cleans}</div>
            <div className="stat-label" style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Otomatik Temizlik İşlemi</div>
          </div>
        </div>

        {/* Charts Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
          <div className="card chart-panel" style={{ padding: '1.5rem', height: '350px' }}>
            <h3 style={{ fontSize: '1rem', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Son 7 Gün Yükleme Trendi</h3>
            <div style={{ height: '260px' }}>
              <Line data={lineChartData} options={lineChartOptions} />
            </div>
          </div>
          <div className="card chart-panel" style={{ padding: '1.5rem', height: '350px' }}>
            <h3 style={{ fontSize: '1rem', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Veri Kategorisi Dağılımı</h3>
            <div style={{ height: '260px', display: 'flex', justifyContent: 'center' }}>
              {categories.length > 0 ? (
                <Doughnut data={doughnutData} options={doughnutOptions} />
              ) : (
                <p style={{ color: 'var(--text-muted)', marginTop: '4rem' }}>Henüz veri yok.</p>
              )}
            </div>
          </div>
        </div>

        {/* Tables Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
          <div className="card table-panel" style={{ padding: '1.5rem' }}>
            <h3 style={{ fontSize: '1rem', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Son Katılan Kullanıcılar</h3>
            <div style={{ overflowX: 'auto' }}>
              <table className="data-table" style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>Kullanıcı</th>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>E-posta</th>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>Kayıt Tarihi</th>
                  </tr>
                </thead>
                <tbody>
                  {recent_users.map((u, i) => (
                    <tr key={i}>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-main)' }}><strong>{u.username}</strong></td>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)' }}>{u.email || '-'}</td>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)' }}>{u.date_joined}</td>
                    </tr>
                  ))}
                  {recent_users.length === 0 && <tr><td colSpan="3" style={{ padding: '1rem 0', color: 'var(--text-muted)' }}>Kullanıcı bulunamadı.</td></tr>}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card table-panel" style={{ padding: '1.5rem' }}>
            <h3 style={{ fontSize: '1rem', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Son Yüklenen Veriler</h3>
            <div style={{ overflowX: 'auto' }}>
              <table className="data-table" style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>Dosya</th>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>Kullanıcı</th>
                    <th style={{ paddingBottom: '0.75rem', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)', fontWeight: 500 }}>Tarih</th>
                  </tr>
                </thead>
                <tbody>
                  {recent_datasets.map((d, i) => (
                    <tr key={i}>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-main)' }}>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}>
                          <i data-lucide="file-text" style={{ width: '14px', height: '14px', color: '#10b981' }}></i>
                          {d.file_name}
                        </span>
                      </td>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)' }}>{d.user__username}</td>
                      <td style={{ padding: '0.75rem 0', borderBottom: '1px solid var(--border)', color: 'var(--text-muted)' }}>{d.created_at}</td>
                    </tr>
                  ))}
                  {recent_datasets.length === 0 && <tr><td colSpan="3" style={{ padding: '1rem 0', color: 'var(--text-muted)' }}>Veri bulunamadı.</td></tr>}
                </tbody>
              </table>
            </div>
          </div>
        </div>

      </div>
    </AppLayout>
  )
}
