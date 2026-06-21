import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import AuthDataField from '../components/AuthDataField'
import client from '../api/client'

/* register.html birebir kopyası */
export default function RegisterPage() {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [password2, setPassword2] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (password !== password2) { setError('Şifreler eşleşmiyor.'); return }
    try {
      await client.post('/api/auth/register/', { username, email, password })
      navigate('/login')
    } catch (err) {
      if (err.response?.data) {
        if (err.response.data.error) setError(err.response.data.error)
        else if (err.response.data.message) setError(err.response.data.message)
        else if (err.response.data.detail) setError(err.response.data.detail)
        else {
          const errors = []
          for (const key in err.response.data) {
            if (Array.isArray(err.response.data[key])) {
              errors.push(err.response.data[key][0])
            } else if (typeof err.response.data[key] === 'string') {
              errors.push(err.response.data[key])
            }
          }
          if (errors.length > 0) setError(errors.join(' | '))
          else setError('Kayıt yapılamadı.')
        }
      } else {
        setError('Kayıt yapılamadı.')
      }
    }
  }

  return (
    <>
      {/* auth_base.html styles – LoginPage ile aynı */}
      <style>{`
        body { background-color: var(--bg-main); font-family: 'Inter', sans-serif; }
        .auth-page { display: flex; align-items: center; justify-content: center; min-height: 100vh; position: relative; overflow: hidden; background: radial-gradient(circle at 15% 18%, rgba(255, 255, 255, 0.6), transparent 40%), radial-gradient(circle at 85% 82%, rgba(255, 255, 255, 0.5), transparent 40%), linear-gradient(135deg, #d3e2f2 0%, #b8cce0 50%, #d3e2f2 100%); }
        .auth-data-field { position: fixed; inset: 0; width: 100%; height: 100%; opacity: 0.58; pointer-events: none; z-index: 0; }
        .auth-card { background: rgba(255, 255, 255, 0.25); border: 2px solid rgba(255, 255, 255, 0.8); border-radius: var(--radius-lg); padding: 3.5rem; width: 100%; max-width: 460px; box-shadow: 0 30px 60px rgba(0, 50, 150, 0.15), inset 0 0 25px rgba(255, 255, 255, 0.8); backdrop-filter: blur(24px); position: relative; z-index: 10; transition: transform 0.3s ease, box-shadow 0.3s ease; }
        .auth-card:hover { transform: translateY(-5px); box-shadow: 0 40px 80px rgba(0, 50, 150, 0.2), inset 0 0 30px rgba(255, 255, 255, 0.9); }
        .auth-logo { text-align: center; margin-bottom: 2.5rem; }
        .auth-logo .logo-icon { display: flex; align-items: center; justify-content: center; width: 72px; height: 72px; background: linear-gradient(135deg, var(--primary), var(--secondary)); border-radius: var(--radius-sm); margin: 0 auto 1.5rem; box-shadow: 0 10px 25px var(--primary-glow); position: relative; overflow: hidden; }
        .auth-logo .logo-icon img { width: 44px; height: 44px; object-fit: contain; position: relative; z-index: 2; }
        .auth-logo .logo-icon::after { content: ''; position: absolute; top: 0; left: -100%; width: 50%; height: 100%; background: linear-gradient(to right, transparent, rgba(255,255,255,0.4), transparent); animation: shine 3s infinite; z-index: 1; }
        .auth-logo h1 { font-family: 'Inter', sans-serif; font-size: 2.2rem; font-weight: 800; color: #1e293b; letter-spacing: -0.04em; }
        .auth-logo p { color: #475569; font-size: 1rem; margin-top: 0.5rem; }
        .auth-form .form-group { margin-bottom: 1.5rem; }
        .auth-form label { display: block; color: #1e293b; font-size: 0.9rem; margin-bottom: 0.5rem; font-weight: 600; }
        .auth-form input { width: 100%; padding: 0.9rem 1.25rem; background: rgba(255, 255, 255, 0.5); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: var(--radius-sm); color: #0f172a; font-size: 0.95rem; outline: none; transition: all 0.3s ease; font-family: inherit; box-shadow: inset 0 2px 4px rgba(0,0,0,0.03); }
        .auth-form input::placeholder { color: rgba(15, 23, 42, 0.4); }
        .auth-form input:focus { border-color: var(--primary); box-shadow: 0 0 0 4px rgba(0, 68, 255, 0.15); background: rgba(255, 255, 255, 0.8); }
        .auth-form .btn { width: 100%; justify-content: center; margin-top: 1rem; padding: 1rem; font-size: 1rem; }
        .auth-footer { text-align: center; margin-top: 2rem; color: #475569; font-size: 0.95rem; }
        .auth-footer a { color: var(--primary); text-decoration: none; font-weight: 700; }
        .auth-error { background: rgba(239, 68, 68, 0.05); border: 1px solid rgba(239, 68, 68, 0.2); color: #DC2626; padding: 1rem; border-radius: var(--radius-sm); margin-bottom: 1.5rem; font-size: 0.9rem; font-weight: 500; }
        .back-btn-container { position: absolute; top: 2rem; left: 2rem; z-index: 20; }
        .back-btn { display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.75rem 1.25rem; background: rgba(255, 255, 255, 0.4); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.6); border-radius: 9999px; color: #1e293b; font-weight: 600; text-decoration: none; transition: all 0.3s ease; box-shadow: 0 4px 6px rgba(0,0,0,0.05); font-size: 0.95rem; }
        .back-btn:hover { background: rgba(255, 255, 255, 0.7); transform: translateX(-5px); }
      `}</style>

      <div className="back-btn-container">
        <Link to="/" className="back-btn">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="19" y1="12" x2="5" y2="12"></line>
            <polyline points="12 19 5 12 12 5"></polyline>
          </svg>
          Ana Sayfa
        </Link>
      </div>

      <div className="auth-page">
        <AuthDataField />
        <div className="auth-card">
          <div className="auth-logo">
            <div className="logo-icon">
              <img src="/img/logo.png" alt="SmartData AI Logo" />
            </div>
            <h1>SmartData <span className="ai-text">AI</span></h1>
            <p>Hemen ücretsiz hesap oluşturun</p>
          </div>

          {error && <div className="auth-error">{error}</div>}

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="form-group">
              <label htmlFor="username">Kullanıcı Adı</label>
              <input type="text" id="username" placeholder="Kullanıcı adınız" required autoFocus value={username} onChange={e => setUsername(e.target.value)} />
            </div>
            <div className="form-group">
              <label htmlFor="email">E-posta</label>
              <input type="email" id="email" placeholder="E-posta adresiniz" required value={email} onChange={e => setEmail(e.target.value)} />
            </div>
            <div className="form-group">
              <label htmlFor="password">Şifre</label>
              <input type="password" id="password" placeholder="En az 6 karakter" required value={password} onChange={e => setPassword(e.target.value)} />
            </div>
            <div className="form-group">
              <label htmlFor="password2">Şifre (Tekrar)</label>
              <input type="password" id="password2" placeholder="Şifrenizi tekrarlayın" required value={password2} onChange={e => setPassword2(e.target.value)} />
            </div>
            <button type="submit" className="btn btn-primary">Kayıt Ol</button>
          </form>

          <div className="auth-footer">
            Zaten hesabınız var mı? <Link to="/login">Giriş Yap</Link>
          </div>
        </div>
      </div>
    </>
  )
}
