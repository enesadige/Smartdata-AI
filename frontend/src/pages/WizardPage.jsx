import { useEffect, useRef } from 'react'
import { useParams } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import './wizard.css'
import wizardLogicRaw from './wizard-logic.js?raw'

export default function WizardPage() {
  const { sessionId } = useParams()
  const initialized = useRef(false)

  useEffect(() => {
    if (initialized.current) return
    initialized.current = true
    if (window.lucide) window.lucide.createIcons()

    // wizard.html'deki JS'i sessionId ile çalıştır
    const code = wizardLogicRaw.replace(/__SESSION_ID__/g, sessionId)
    const script = document.createElement('script')
    script.textContent = code
    document.body.appendChild(script)

    return () => { try { document.body.removeChild(script) } catch {} }
  }, [sessionId])

  return (
    <AppLayout>
      <div className="wizard-container" data-session-id={sessionId}>
        <div className="wizard-steps">
          <div className="step active" data-step="1">
            <div className="step-icon"><i data-lucide="eye"></i></div>
            <span className="step-label">Veri Tanıma</span>
          </div>
          <div className="step" data-step="2">
            <div className="step-icon"><i data-lucide="sparkles"></i></div>
            <span className="step-label">Temizleme</span>
          </div>
          <div className="step" data-step="3">
            <div className="step-icon"><i data-lucide="refresh-cw"></i></div>
            <span className="step-label">Dönüştürme</span>
          </div>
          <div className="step" data-step="4">
            <div className="step-icon"><i data-lucide="bar-chart-2"></i></div>
            <span className="step-label">Görselleştirme</span>
          </div>
          <div className="step" data-step="5">
            <div className="step-icon"><i data-lucide="file-text"></i></div>
            <span className="step-label">Rapor</span>
          </div>
        </div>

        <div className="wizard-content-grid">
          <div className="workspace-card card">
            <div className="workspace-header">
              <button id="prev-btn" className="btn btn-secondary animated-border-btn" disabled>
                <i data-lucide="arrow-left"></i> Geri
              </button>
              <button id="next-btn" className="btn btn-primary animated-border-btn">
                İleri <i data-lucide="arrow-right"></i>
              </button>
            </div>
            <div id="step-content" className="step-content">
              <div className="loader-container">
                <i data-lucide="loader-2" className="spin large-icon"></i>
                <p>Verileriniz işleniyor...</p>
              </div>
            </div>
          </div>
        </div>

        <div className="floating-ai-assistant" id="floating-ai-assistant">
          <section className="ai-assistant-card" id="ai-panel" aria-hidden="true">
            <div className="ai-header">
              <div className="ai-avatar">AI</div>
              <div className="ai-title-group">
                <h3>Veri Asistanı</h3>
                <p>Sizin için bu adımdaki seçenekleri sadeleştirir ve karar vermenize yardımcı olur.</p>
              </div>
              <button type="button" className="ai-close-btn" id="ai-close-btn" aria-label="Asistanı kapat">
                <i data-lucide="x"></i>
              </button>
            </div>
            <div id="ai-comment-box" className="ai-comment-box">
              <p className="typing">Verileriniz analiz ediliyor...</p>
            </div>
            <div id="ai-action-area" className="ai-action-area">
              <button id="get-ai-btn" className="btn btn-primary btn-sm">
                <i data-lucide="sparkles"></i> AI Yorumu Al
              </button>
            </div>
          </section>
          <button type="button" className="ai-launcher" id="ai-launcher" aria-controls="ai-panel" aria-expanded="false">
            <span className="ai-launcher-avatar">AI</span>
            <span className="ai-launcher-copy">
              <strong>Veri Asistanı</strong>
              <span id="ai-launcher-text">Bu adımda yardımcı olabilirim.</span>
            </span>
            <i data-lucide="message-circle"></i>
          </button>
        </div>
      </div>

      <div id="glass-modal-overlay" className="glass-modal-overlay" onClick={(e) => { if (e.target.id === 'glass-modal-overlay') window.closeCleaningModal?.() }}>
        <div className="glass-modal">
          <button className="close-modal-btn" onClick={() => window.closeCleaningModal?.()}>
            <i data-lucide="x"></i>
          </button>
          <div id="glass-modal-title" className="glass-modal-title">Başlık</div>
          <div id="glass-modal-body"></div>
        </div>
      </div>
    </AppLayout>
  )
}
