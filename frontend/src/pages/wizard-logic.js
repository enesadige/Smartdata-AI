
    const BASE = '/api/analysis';
    const sessionId = "__SESSION_ID__";
    const csrfToken = "";
    const urlParams = new URLSearchParams(window.location.search);
    const requestedStep = Number(urlParams.get('step'));
    const isReportView = urlParams.get('view') === 'report';
    let currentStep = Number.isInteger(requestedStep) && requestedStep >= 1 && requestedStep <= 5 ? requestedStep : 1;
    let lastSkippedOperations = [];
    const appliedTransformKeys = new Set();

    const content = document.getElementById('step-content');
    const aiBox = document.getElementById('ai-comment-box');
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const floatingAssistant = document.getElementById('floating-ai-assistant');
    const aiLauncher = document.getElementById('ai-launcher');
    const aiPanel = document.getElementById('ai-panel');
    const aiCloseBtn = document.getElementById('ai-close-btn');
    const aiLauncherText = document.getElementById('ai-launcher-text');

    const assistantStepHints = {
        1: 'Bu adımda kolonları tanımanda yardımcı olabilirim.',
        2: 'Bu adımda temizlik önerilerini açıklayabilirim.',
        3: 'Bu adımda format dönüşümlerini yorumlayabilirim.',
        4: 'Bu adımda grafik önerilerini seçmene yardım edebilirim.',
        5: 'Bu adımda raporu özetlemene yardımcı olabilirim.'
    };

    function setAssistantOpen(isOpen) {
        if (!floatingAssistant || !aiLauncher || !aiPanel) return;

        floatingAssistant.classList.toggle('is-open', isOpen);
        aiLauncher.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        aiPanel.setAttribute('aria-hidden', isOpen ? 'false' : 'true');
    }

    function updateAssistantHint() {
        if (!aiLauncherText) return;
        aiLauncherText.textContent = assistantStepHints[currentStep] || 'Bu adımda yardımcı olabilirim.';
    }

    aiLauncher?.addEventListener('click', () => {
        setAssistantOpen(!floatingAssistant?.classList.contains('is-open'));
    });

    aiCloseBtn?.addEventListener('click', () => setAssistantOpen(false));

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            setAssistantOpen(false);
        }
    });

    updateAssistantHint();

    function showLoader(msg) {
        content.innerHTML = `<div class="loader-container"><i data-lucide="loader-2" class="spin"></i><p>${msg || 'Yükleniyor...'}</p></div>`;
        lucide.createIcons();
    }

    function scrollWizardToTop(behavior = 'smooth') {
        const scrollTargets = [
            document.querySelector('.main-content'),
            document.scrollingElement,
            document.documentElement,
            document.body
        ];

        scrollTargets.forEach((target) => {
            if (!target || typeof target.scrollTo !== 'function') return;

            try {
                target.scrollTo({ top: 0, left: 0, behavior });
            } catch (error) {
                target.scrollTop = 0;
            }
        });
    }

    function showReportCompleteToast() {
        document.querySelectorAll('.report-complete-toast').forEach((toast) => toast.remove());

        const reportCard = document.querySelector('.report-card');
        if (!reportCard) return;

        const toast = document.createElement('div');
        toast.className = 'report-complete-toast';
        toast.innerHTML = '<span>Analiz tamamlandı</span><i data-lucide="check"></i>';
        reportCard.appendChild(toast);
        lucide.createIcons();

        setTimeout(() => toast.remove(), 2800);
    }

    async function hideLoader() {
        return await loadStep();
    }

    function setAI(text) {
        try {
            aiBox.innerHTML = typeof marked !== 'undefined' ? marked.parse(text) : `<p>${text}</p>`;
        } catch(e) {
            aiBox.innerHTML = `<p>${text}</p>`;
        }
    }

    function showStatus(msg, type) {
        const el = document.createElement('div');
        el.className = `status-msg ${type}`;
        el.textContent = msg;
        content.prepend(el);
        setTimeout(() => el.remove(), 4000);
    }

    function transformKey(opType, colName) {
        return `${opType}::${colName || ''}`;
    }

    function escapeHtml(value) {
        return String(value ?? '').replace(/[&<>"']/g, (char) => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }[char]));
    }

    function markTransformButtonApplied(btn) {
        if (!btn) return;
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="check-circle"></i> İşlem Hazırlandı';
        btn.style.background = '#10b981'; /* Green */
        btn.style.color = '#ffffff';
        btn.style.borderColor = '#10b981';
        btn.style.opacity = '1';
        btn.style.boxShadow = '0 4px 15px rgba(16, 185, 129, 0.3)';
        lucide.createIcons();
    }

    function applyTransformFromButton(btn) {
        applyTransform(btn.dataset.op, btn.dataset.col, btn.id);
    }

    function markChartButtonGenerated(btn) {
        if (!btn) return;
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="check"></i> Oluşturuldu';
        lucide.createIcons();
    }

    function buildChartAiHtml(index, chartId) {
        return `
            <div style="margin-top:0.75rem;">
                <button
                    class="btn btn-secondary btn-sm"
                    onclick="getSingleChartComment(${index}, ${chartId})"
                    id="chart-ai-btn-${index}"
                >
                    Bu grafiği AI ile yorumla
                </button>
                <div
                    id="chart-ai-comment-${index}"
                    style="display:none;margin-top:0.75rem;padding:0.85rem 1rem;background:rgba(99,102,241,0.08);border-radius:10px;font-size:0.85rem;color:var(--text-muted);line-height:1.6;"
                ></div>
            </div>
        `;
    }

    function renderChartResult(index, chart, data, includeAi = true) {
        const resultDiv = document.getElementById(`chart-result-${index}`);
        if (!resultDiv) return;

        resultDiv.innerHTML = `
            <div style="position:relative; height:300px; width:100%;">
                <canvas id="canvas-${index}"></canvas>
            </div>
            ${includeAi ? buildChartAiHtml(index, data.id) : ''}
        `;

        const canvas = document.getElementById(`canvas-${index}`);
        const chartData = Array.isArray(data.chart_data_json) ? data.chart_data_json : [];
        if (!canvas || chartData.length === 0) return;

        const labels = chartData.map(row => row[chart.x_column] || 'Bilinmiyor');
        const values = chartData.map(row => row[chart.y_column]);

        let bgColors = chart.chart_type === 'line' ? 'rgba(99, 102, 241, 0.2)' : 'rgba(99, 102, 241, 0.7)';
        let borderColors = 'rgba(99, 102, 241, 1)';

        if (chart.chart_type === 'pie') {
            const colors = ['#6366f1', '#ec4899', '#8b5cf6', '#14b8a6', '#f59e0b', '#ef4444', '#10b981', '#3b82f6', '#f43f5e', '#84cc16'];
            bgColors = labels.map((_, i) => colors[i % colors.length]);
            borderColors = '#1e293b';
        }

        new Chart(canvas.getContext('2d'), {
            type: chart.chart_type === 'pie' ? 'pie' : chart.chart_type === 'line' ? 'line' : 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: chart.title,
                    data: values,
                    backgroundColor: bgColors,
                    borderColor: borderColors,
                    borderWidth: 2,
                    tension: 0.4,
                    fill: chart.chart_type === 'line',
                    borderRadius: chart.chart_type === 'bar' ? 4 : 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: chart.chart_type === 'pie' ? 'right' : 'top',
                        labels: { color: '#94a3b8', font: { family: 'Inter, sans-serif' } }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleFont: { size: 14, family: 'Inter, sans-serif' },
                        bodyFont: { size: 13, family: 'Inter, sans-serif' },
                        padding: 12,
                        cornerRadius: 8,
                        displayColors: chart.chart_type === 'pie'
                    }
                },
                scales: chart.chart_type === 'pie' ? {} : {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#94a3b8' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#94a3b8', maxRotation: 45, minRotation: 0 }
                    }
                }
            }
        });

        lucide.createIcons();
    }

    async function api(path, opts = {}) {
        const jwt = localStorage.getItem('access_token');
        const defaults = { headers: { 'X-CSRFToken': csrfToken } };
        if (jwt) defaults.headers['Authorization'] = 'Bearer ' + jwt;
        if (opts.body && !(opts.body instanceof FormData)) {
            defaults.headers['Content-Type'] = 'application/json';
            opts.body = JSON.stringify(opts.body);
        }
        const res = await fetch(`${BASE}/${sessionId}/${path}`, { ...defaults, ...opts });
        const json = await res.json();
        if (!res.ok || !json.success) {
            const error = new Error(json.message || 'API Hatası');
            error.errorReason = json.error_reason || json.errors?.error_reason || null;
            error.response = json;
            throw error;
        }
        return json;
    }

    // ── Step Navigation ──
    function updateStepUI() {
        document.querySelectorAll('.step').forEach((s, i) => {
            s.classList.toggle('active', (i + 1) === currentStep);
            s.classList.toggle('completed', (i + 1) < currentStep);
        });

        nextBtn.disabled = false;
        nextBtn.style.display = 'inline-flex';
        prevBtn.disabled = currentStep === 1;
        nextBtn.innerHTML = currentStep === 5
            ? '<i data-lucide="check"></i> Bitir'
            : 'İleri <i data-lucide="arrow-right"></i>';
        updateAssistantHint();
        lucide.createIcons();
    }

    prevBtn.onclick = () => { if (currentStep > 1) { currentStep--; loadStep(); } };
    nextBtn.onclick = () => {
        if (currentStep === 1) {
            confirmColumns();
            return;
        }

        if (currentStep < 5) {
            currentStep++;
            loadStep();
        } else if (currentStep === 5) {
            window.location.href = '/dashboard';
        }
    };

    // ── Step 1: Profiling ──
    async function loadStep1() {
        showLoader('Veri profili çıkarılıyor...');
        setAI('Verileriniz analiz ediliyor, lütfen bekleyin...');
        nextBtn.disabled = true;

        try {
            // Önce cache kontrolü (GET)
            const aiRes = await api('profile-comment/', { method: 'GET' });
            if (aiRes.data.comment) {
                setAI(aiRes.data.comment);
                document.getElementById('ai-action-area').style.display = 'none';
            } else {
                setAI('Bu adım için henüz AI yorumu oluşturulmadı.');
                const actionArea = document.getElementById('ai-action-area');
                actionArea.style.display = 'block';
                document.getElementById('get-ai-btn').onclick = async () => {
                    setAI('AI yorumu hazırlanıyor...');
                    try {
                        const d = await api('profile-comment/', { method: 'POST' });
                        setAI(d.data.comment);
                        actionArea.style.display = 'none';
                    } catch (e) {
                        setAI('AI yorumu şu an alınamadı.');
                    }
                };
            }

            const result = await api('profile/');
            const profiles = result.data;
            window._columns = profiles;

            let html = '<h3 style="font-size: 1.35rem; margin-bottom: 0.5rem; color: var(--text-main);">Veri Profili & Kolon Doğrulama</h3><p style="color:var(--text-muted);margin-bottom:1.5rem;">Sistem kolonlarınızı analiz etti. Lütfen kolon tiplerini ve ayarlarını doğrulayıp onaylayın.</p>';
            html += '<div class="table-wrapper" style="overflow: visible; padding: 0;"><table class="data-table" style="table-layout: fixed; width: 100%;"><thead><tr><th style="width: 25%">Kolon</th><th style="width: 20%">Tahmin</th><th style="width: 15%">Eksik</th><th style="width: 40%">Doğrulama Ayarları</th></tr></thead><tbody id="columns-tbody">';

            const types = [
                {val: 'numeric', label: 'Sayısal'},
                {val: 'money', label: 'Para/Tutar'},
                {val: 'datetime', label: 'Tarih'},
                {val: 'categorical', label: 'Kategorik'},
                {val: 'text', label: 'Metin'},
                {val: 'boolean', label: 'Evet/Hayır (Bool)'},
                {val: 'id', label: 'Kimlik (ID)'},
                {val: 'unknown', label: 'Bilinmeyen / Analiz dışı önerilir'}
            ];

            profiles.forEach((col, idx) => {
                const missPct = (col.missing_ratio * 100).toFixed(1);
                const missClass = missPct > 10 ? 'color:#ef4444' : '';

                let selectHtml = `<select id="type-${idx}" class="form-control" style="width: 100%; padding: 6px; font-size: 12px; background: #FFFFFF; color: var(--text-main); border: 1px solid var(--border); border-radius: 6px; margin-bottom: 6px;">`;
                types.forEach(t => {
                    const sel = (col.user_confirmed_type || col.detected_type) === t.val ? 'selected' : '';
                    selectHtml += `<option value="${t.val}" ${sel}>${t.label}</option>`;
                });
                selectHtml += '</select>';

                html += `<tr data-colname="${col.column_name}">
                    <td style="word-wrap: break-word; font-weight: 600;">${col.column_name}</td>
                    <td><span class="badge" style="font-size: 0.7rem; padding: 0.3rem 0.5rem;">${col.detected_type}</span></td>
                    <td style="${missClass}">%${missPct}<br><small style="color:var(--text-muted)">(${col.missing_count})</small></td>
                    <td>
                        <div style="display:flex; flex-direction:column; gap:6px;">
                            ${selectHtml}
                            <label style="font-size:12px; display:flex; align-items:flex-start; gap:6px; color: var(--text-main); cursor: pointer;">
                                <input type="checkbox" id="important-${idx}" ${col.is_important ? 'checked' : ''} style="margin-top: 2px;">
                                <span>Önemli (Silinmesin)</span>
                            </label>
                            <label style="font-size:12px; display:flex; align-items:flex-start; gap:6px; color:var(--text-muted); cursor: pointer;">
                                <input type="checkbox" id="exclude-${idx}" ${col.exclude_from_analysis ? 'checked' : ''} style="margin-top: 2px;">
                                <span>Analiz Dışı Bırak</span>
                            </label>
                        </div>
                    </td>
                </tr>`;
            });
            html += '</tbody></table></div>';

            content.innerHTML = html;
            nextBtn.style.display = 'inline-flex';
            nextBtn.disabled = false;
        } catch (e) {
            content.innerHTML = `<div class="status-msg error">${e.message}</div>`;
            nextBtn.disabled = true;
        }
    }

    async function confirmColumns() {
        const tbody = document.getElementById('columns-tbody');
        if (!tbody) return;

        const rows = tbody.querySelectorAll('tr');
        const columns = [];
        nextBtn.disabled = true;
        nextBtn.innerHTML = 'Onaylanıyor...';

        rows.forEach((row, idx) => {
            columns.push({
                column_name: row.getAttribute('data-colname'),
                user_confirmed_type: document.getElementById(`type-${idx}`).value,
                is_important: document.getElementById(`important-${idx}`).checked,
                exclude_from_analysis: document.getElementById(`exclude-${idx}`).checked
            });
        });

        try {
            const result = await api('confirm-columns/', { method: 'POST', body: { columns } });
            showStatus(result.message || 'Kolonlar doğrulandı!', 'success');
            currentStep = 2;
            loadStep();
        } catch (e) {
            showStatus('Hata: ' + e.message, 'error');
            nextBtn.disabled = false;
            nextBtn.innerHTML = 'İleri <i data-lucide="arrow-right"></i>';
            lucide.createIcons();
        }
    }

    // ── Step 2: Cleaning ──
    async function loadStep2() {
        showLoader('Temizleme önerileri hazırlanıyor...');
        setAI('Verinizdeki eksiklikleri ve sorunları inceliyorum...');

        // AI temizlik yorumu kontrolü (GET)
        api('cleaning-comment/', { method: 'GET' })
            .then(d => {
                if (d.data.comment) {
                    setAI(d.data.comment);
                    document.getElementById('ai-action-area').style.display = 'none';
                } else {
                    setAI('Verinizdeki sorunları incelemem için butona tıklayın.');
                    const actionArea = document.getElementById('ai-action-area');
                    actionArea.style.display = 'block';
                    document.getElementById('get-ai-btn').onclick = async () => {
                        setAI('AI verinizi inceliyor...');
                        try {
                            const postRes = await api('cleaning-comment/', { method: 'POST' });
                            setAI(postRes.data.comment);
                            actionArea.style.display = 'none';
                        } catch (e) {
                            setAI('AI yorumu şu an alınamadı.');
                        }
                    };
                }
            })
            .catch(() => setAI('Verinizdeki eksiklikleri inceledim. Aşağıdaki önerileri değerlendirebilirsiniz.'));

        try {
            const result = await api('cleaning-suggestions/');
            const data = result.data;
            let html = `
                <div style="text-align:center; padding: 2rem 0; border-bottom: 1px solid var(--border); margin-bottom: 2rem;">
                    <h3 style="font-size: 1.5rem; margin-bottom: 0.5rem;">Veri Temizleme</h3>
                    <p style="color:var(--text-muted); margin-bottom: 1.5rem;">Verinizde eksik değerler ve hatalar tespit ettim. Dilerseniz bunları sizin yerinize otomatik olarak en uygun yöntemlerle temizleyebilirim.</p>

                    <div style="display:flex; justify-content:center; gap: 1.5rem; margin-top: 1rem;">
                        <button type="button" class="wizard-action-btn wizard-btn-primary" onclick="autoClean()">
                            <i data-lucide="sparkles"></i> AI Otomatik Temizlesin <span style="font-size:0.85rem; opacity:0.8; margin-left:0.25rem; font-weight:400;">(Önerilen)</span>
                        </button>
                        <button type="button" class="wizard-action-btn wizard-btn-outline" onclick="document.getElementById('manual-clean-area').style.display='block'">
                            <i data-lucide="tool"></i> Ben Manuel Seçeceğim
                        </button>
                    </div>
                    <div id="cleaning-summary-area" style="margin-top:1.5rem;"></div>
                </div>
            `;

            html += `<div id="manual-clean-area" style="display:none;">`;

            // Advanced warnings summary removed to prevent duplication

            // Missing values
            if (data.missing_values && data.missing_values.length > 0) {
                html += '<p style="color:var(--text-muted);margin-bottom:1rem;">Eksik veri bulunan kolonlar:</p>';
                data.missing_values.forEach(s => {
                    html += `<div class="suggestion-card manual-clean-card">
                        <h4>${s.column_name} <span class="badge">${s.detected_type}</span></h4>
                        <p>${s.missing_count} eksik değer bulundu.</p>
                        <div class="actions">
                            ${s.options.map(opt => `<button class="btn btn-sm ${opt.is_recommended ? 'btn-primary' : 'btn-secondary'}" onclick="applyOp('${opt.type}', '${s.column_name}')">${opt.label}</button>`).join('')}
                        </div>
                    </div>`;
                });
            }

            // Duplicates
            if (data.duplicates && data.duplicates.count > 0) {
                html += `<div class="suggestion-card">
                    <h4>Tekrarlı Satırlar</h4>
                    <p>${data.duplicates.count} adet tekrarlı satır bulundu.</p>
                    <div class="actions">
                        <button class="btn btn-sm btn-primary" onclick="applyOp('drop_duplicate_rows', null)">Tekrarlı satırları sil</button>
                    </div>
                </div>`;
            }

            // Empty columns
            if (data.empty_columns && data.empty_columns.length > 0) {
                data.empty_columns.forEach(ec => {
                    html += `<div class="suggestion-card">
                        <h4>${ec.column_name}</h4>
                        <p>Bu kolon %${(ec.missing_ratio * 100).toFixed(0)} boş. Kaldırılması önerilir.</p>
                        <div class="actions">
                            <button class="btn btn-sm btn-primary" onclick="applyOp('drop_column', '${ec.column_name}')">Kolonu kaldır</button>
                            <button class="btn btn-sm btn-secondary" onclick="applyOp('exclude_column', '${ec.column_name}')">Analiz dışı bırak</button>
                        </div>
                    </div>`;
                });
            }

            // Advanced Warnings (Outlier, Variance, Correlation)
            if (data.advanced_warnings && data.advanced_warnings.length > 0) {
                html += '<p class="advanced-warning-heading"><i data-lucide="alert-triangle"></i> İleri Düzey Uyarılar:</p>';
                data.advanced_warnings.forEach(w => {
                    html += `<div class="suggestion-card advanced-warning-card">
                        <h4>${w.column} <span class="badge">${w.type}</span></h4>
                        <p>${w.message}</p>
                    </div>`;
                });
            }

            if ((!data.missing_values || data.missing_values.length === 0) && (!data.duplicates || data.duplicates.count === 0)) {
                html += '<div class="empty-state" style="padding:1rem;"><p>Harika! Verinizde otomatik temizlenmesi gereken bir sorun bulunamadı.</p></div>';
            }

            // Manual Mode UI
            let colOptions = (window._columns || []).map(c => `<option value="${c.column_name}">${c.column_name}</option>`).join('');
            html += `<div class="card mt-4" style="background:rgba(255,255,255,0.02); border:1px solid var(--border); padding:1.25rem;">
                <h4 style="margin-bottom:0.75rem; font-size:0.95rem;">Manuel İşlem Ekle</h4>
                <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
                    <select id="manual-clean-col" style="padding:0.4rem; background:#ffffff; color:#0f172a; border:1px solid var(--border); border-radius:6px;">
                        <option value="">-- Kolon Seç --</option>
                        ${colOptions}
                    </select>
                    <select id="manual-clean-op" style="padding:0.4rem; background:#ffffff; color:#0f172a; border:1px solid var(--border); border-radius:6px;">
                        <option value="drop_column">Kolonu Sil</option>
                        <option value="exclude_column">Analiz Dışı Bırak</option>
                        <option value="drop_missing_rows">Boş Satırları Sil</option>
                        <option value="drop_duplicate_rows">Tüm Tekrarlı Satırları Sil (Kolon seçmeyin)</option>
                        <option value="fill_missing_mean">Boşları Ortalama ile Doldur</option>
                        <option value="fill_missing_median">Boşları Medyan ile Doldur</option>
                        <option value="fill_missing_mode">Boşları Mod ile Doldur</option>
                        <option value="fill_missing_zero">Boşları 0 ile Doldur</option>
                        <option value="fill_missing_unknown">Boşları 'Bilinmiyor' Yap</option>
                    </select>
                    <button class="btn btn-sm btn-primary" onclick="applyOp(document.getElementById('manual-clean-op').value, document.getElementById('manual-clean-col').value || null)">Uygula</button>
                </div>
            </div>`;

            html += `</div>`; // Close manual-clean-area

            content.innerHTML = html;
            setAI('Verinizdeki eksiklikleri yukarıda listeledim. Önerilen işlemleri uygulayabilir veya atlamak için "İleri" butonuna tıklayabilirsiniz.');
        } catch (e) {
            content.innerHTML = `<div class="status-msg error">${e.message}</div>`;
        }
    }

    function buildCleaningSummaryHtml(data) {
        const applied = data?.applied_operations || [];
        const skipped = data?.skipped_operations || [];

        let appliedHtml = '';

        if (applied.length > 0) {
            appliedHtml = applied.map(op => {
                let extraHtml = '';

                // 1) Hesaplanan alanlar (calculated_fields)
                if (
                    op.operation_type === 'calculate_derived_fields' &&
                    op.summary &&
                    Array.isArray(op.summary.calculated_fields) &&
                    op.summary.calculated_fields.length > 0
                ) {
                    extraHtml = `
                        <div style="
                            margin-top:0.5rem;
                            padding:0.6rem;
                            border-radius:8px;
                            background:rgba(34,197,94,0.08);
                            border:1px solid rgba(34,197,94,0.18);
                        ">
                            <strong style="display:block;margin-bottom:0.35rem;font-size:0.85rem;">
                                Formülle tamamlanan alanlar:
                            </strong>
                            <ul style="margin:0;padding-left:1.25rem;font-size:0.85rem;">
                                ${op.summary.calculated_fields.map(field => `
                                    <li style="margin-bottom:0.25rem;">
                                        <strong>${field.column_name}</strong>:
                                        ${field.filled_count} hücre,
                                        <code style="padding:0.1rem 0.35rem;border-radius:6px;background:rgba(15,23,42,0.08);font-size:0.8rem;">
                                            ${field.formula}
                                        </code> formülüyle tamamlandı.
                                    </li>
                                `).join('')}
                            </ul>
                        </div>
                    `;
                }

                // 2) Değişen kolonlar listesi
                if (
                    op.summary &&
                    Array.isArray(op.summary.changed_columns) &&
                    op.summary.changed_columns.length > 0
                ) {
                    extraHtml += `
                        <div style="
                            margin-top:0.5rem;
                            padding:0.6rem;
                            border-radius:8px;
                            background:rgba(59,130,246,0.08);
                            border:1px solid rgba(59,130,246,0.18);
                        ">
                            <strong style="display:block;margin-bottom:0.35rem;font-size:0.85rem;">
                                Etkilenen alanlar:
                            </strong>
                            <small style="color:var(--text-muted);font-size:0.8rem;">
                                ${op.summary.changed_columns.join(', ')}
                            </small>
                        </div>
                    `;
                }

                // 3) Silinen satırlar
                if (
                    op.summary &&
                    typeof op.summary.dropped_rows === 'number' &&
                    op.summary.dropped_rows > 0
                ) {
                    extraHtml += `
                        <div style="
                            margin-top:0.5rem;
                            padding:0.6rem;
                            border-radius:8px;
                            background:rgba(59,130,246,0.08);
                            border:1px solid rgba(59,130,246,0.18);
                            font-size:0.85rem;
                        ">
                            <strong>${op.summary.dropped_rows}</strong>
                            tamamen boş satır kaldırıldı.
                        </div>
                    `;
                }

                return `
                    <li style="margin-bottom:0.75rem;">
                        <strong>${op.column_name || 'Genel veri'}</strong>:
                        ${op.label || op.operation_type || 'Güvenli işlem uygulandı'}
                        <br>
                        <small style="color:var(--text-muted);">
                            ${op.reason || ''}
                        </small>
                        ${extraHtml}
                    </li>
                `;
            }).join('');
        } else {
            appliedHtml = `
                <li>Bu adımda otomatik uygulanabilecek güvenli işlem bulunamadı.</li>
            `;
        }

        let skippedHtml = '';

        if (skipped.length > 0) {
            skippedHtml = skipped.map(op => `
                <li style="margin-bottom:0.5rem;">
                    <strong>${op.column_name || 'Bilinmeyen kolon'}</strong>:
                    Otomatik temizlenmedi.
                    <br>
                    <small style="color:var(--text-muted);">
                        ${op.reason || op.message || 'Kullanıcı kontrolü önerilir.'}
                    </small>
                </li>
            `).join('');
        } else {
            skippedHtml = `
                <li>Kullanıcı kontrolüne bırakılan riskli işlem bulunamadı.</li>
            `;
        }

        const category = data?.data_category || '';
        let noteHtml = '<em>Not: Riskli alanlar otomatik doldurulmadı. Bu sayede sistem kritik bilgileri yanlış tahmin ederek veriyi bozmaz.</em>';
        if (category === 'sales') {
            noteHtml = '<em>Not: Riskli alanlar otomatik doldurulmadı. Bu sayede sistem sipariş ID, adet, fiyat, KDV ve net tutar gibi önemli bilgileri yanlış tahmin ederek veriyi bozmaz.</em>';
        } else if (category === 'stock') {
            noteHtml = '<em>Not: Riskli alanlar otomatik doldurulmadı. Bu sayede sistem stok, tutar, miktar veya açıklama gibi önemli bilgileri yanlış tahmin ederek veriyi bozmaz.</em>';
        }

        return `
            <div style="
                padding:1.5rem;
                border-radius:12px;
                background:rgba(255,255,255,0.03);
                border:1px solid rgba(255,255,255,0.1);
                margin-top:1rem;
                line-height:1.6;
                text-align: left;
            ">

                <p style="margin-bottom:1.25rem;font-size:0.95rem;" class="text-main">
                    <strong>${data?.applied_count || 0}</strong> güvenli işlem uygulandı,
                    <strong>${data?.skipped_count || 0}</strong> işlem kullanıcı kontrolüne bırakıldı.
                </p>

                <div style="margin-top:1rem;background:rgba(16, 185, 129, 0.1);padding:1rem;border-radius:8px;border-left:4px solid #10b981;">
                    <strong style="color:#34d399;display:block;margin-bottom:0.5rem;">Uygulanan güvenli işlemler:</strong>
                    <ul style="margin:0;padding-left:1.5rem;" class="text-main">
                        ${appliedHtml}
                    </ul>
                </div>

                <div style="margin-top:1rem;background:rgba(245, 158, 11, 0.1);padding:1rem;border-radius:8px;border-left:4px solid #f59e0b;">
                    <strong style="color:#fbbf24;display:block;margin-bottom:0.5rem;">Kontrol gerektiren işlemler:</strong>
                    <ul style="margin:0;padding-left:1.5rem;" class="text-main">
                        ${skippedHtml}
                    </ul>
                </div>

                <p style="margin-top:1.25rem;font-size:0.85rem;line-height:1.5;" class="text-muted">
                    ${noteHtml}
                </p>
            </div>
        `;
    }

    function getManualOptionsForSkippedOperation(op) {
        const columnName = (op.column_name || '').toLowerCase();
        const detectedType = (op.detected_type || '').toLowerCase();
        const riskLevel = (op.risk_level || '').toLowerCase();

        const isIdLike =
            columnName.includes('id') ||
            columnName.includes('kod') ||
            columnName.includes('code') ||
            columnName.includes('no') ||
            columnName.includes('belge') ||
            columnName.includes('fatura');

        const isCriticalNumeric =
            detectedType === 'numeric' ||
            detectedType === 'money' ||
            columnName.includes('tutar') ||
            columnName.includes('miktar') ||
            columnName.includes('fiyat') ||
            columnName.includes('maliyet') ||
            columnName.includes('stok') ||
            columnName.includes('kdv') ||
            columnName.includes('oran');

        const isTextNote =
            columnName.includes('aciklama') ||
            columnName.includes('açıklama') ||
            columnName.includes('not') ||
            columnName.includes('yorum') ||
            columnName.includes('description');

        if (isIdLike) {
            return [
                {
                    value: 'leave_empty',
                    label: 'Boş bırak',
                    helper: 'Kimlik/kod alanını sistem tahmin etmez. Bu en güvenli seçenektir.'
                },
                {
                    value: 'fill_missing_unknown',
                    label: 'Bilinmiyor yaz',
                    helper: 'Eksik kodları “Bilinmiyor” olarak işaretler. Raporlarda eksik olduğu belli olur.'
                },
                {
                    value: 'drop_missing_rows',
                    label: 'Bu alanı eksik olan satırları sil',
                    helper: 'Bu alanı eksik olan satırları siler. Veri kaybı oluşturabilir.'
                }
            ];
        }

        if (isCriticalNumeric) {
            return [
                {
                    value: 'leave_empty',
                    label: 'Boş bırak',
                    helper: 'Bu alan işletme hesabını etkileyebilir. Emin değilsen en güvenli seçenek budur.'
                },
                {
                    value: 'fill_missing_custom',
                    label: 'Özel değerle doldur',
                    helper: 'Eksik yerlere sizin girdiğiniz değeri yazar. Dikkatli kullanılmalıdır.'
                },
                {
                    value: 'drop_missing_rows',
                    label: 'Bu alanı eksik olan satırları sil',
                    helper: 'Bu alanı eksik olan satırları siler. Analiz sonucu değişebilir.'
                }
            ];
        }

        if (isTextNote) {
            return [
                {
                    value: 'leave_empty',
                    label: 'Boş bırak',
                    helper: 'Açıklama/not alanları boş kalabilir. Aynı metni herkese yazmak yanıltıcıdır.'
                },
                {
                    value: 'exclude_column',
                    label: 'Analiz dışı bırak',
                    helper: 'Bu alan rapor ve grafik önerilerinde kullanılmaz.'
                },
                {
                    value: 'fill_missing_unknown',
                    label: 'Bilinmiyor yaz',
                    helper: 'Boş açıklamaları “Bilinmiyor” olarak işaretler.'
                }
            ];
        }

        return [
            {
                value: 'leave_empty',
                label: 'Boş bırak',
                helper: 'Bu alan otomatik değiştirilmez.'
            },
            {
                value: 'fill_missing_unknown',
                label: 'Bilinmiyor yaz',
                helper: 'Eksik değerleri “Bilinmiyor” olarak işaretler.'
            },
            {
                value: 'drop_missing_rows',
                label: 'Bu alanı eksik olan satırları sil',
                helper: 'Eksik satırları siler. Veri kaybı oluşturabilir.'
            }
        ];
    }


    function renderManualRiskCleaningArea(skippedOperations, targetId = 'manual-risk-cleaning-area') {
        const area = document.getElementById(targetId);

        if (!area) {
            console.warn('manual-risk-cleaning-area bulunamadı.');
            return;
        }

        if (!skippedOperations || skippedOperations.length === 0) {
            area.innerHTML = '';
            return;
        }

        const cardsHtml = skippedOperations.map((op, index) => {
            const options = getManualOptionsForSkippedOperation(op);

            const optionsHtml = options.map(option => `
                <option value="${option.value}" data-helper="${option.helper}">
                    ${option.label}
                </option>
            `).join('');

            return `
                <div class="suggestion-card manual-risk-card">
                    <div>
                        <h4>${op.column_name || 'Bilinmeyen alan'}</h4>
                        <div class="manual-risk-meta">
                            ${op.missing_count || 0} eksik değer · Risk: ${op.risk_level || 'medium'}
                        </div>
                    </div>

                    <p class="manual-risk-reason">
                        ${op.reason || op.message || 'Bu alan kullanıcı kontrolü gerektiriyor.'}
                    </p>

                    <label class="manual-risk-label">
                        Ne yapılsın?
                    </label>

                    <select
                        id="manual-op-select-${index}"
                        onchange="onManualOperationChange(${index})"
                        class="manual-risk-select"
                    >
                        ${optionsHtml}
                    </select>

                    <input
                        id="manual-custom-value-${index}"
                        type="text"
                        placeholder="Özel değer girin"
                        class="manual-risk-input"
                    >

                    <div
                        id="manual-helper-${index}"
                        class="manual-risk-helper"
                    >
                        ${options[0]?.helper || ''}
                    </div>

                    <div class="actions">
                        <button
                            type="button"
                            class="btn btn-secondary btn-sm"
                            onclick="previewManualCleaningChoice(${index})"
                        >
                            Bu Seçimi Hazırla
                        </button>
                    </div>
                </div>
            `;
        }).join('');

        area.innerHTML = `
            <div class="manual-risk-panel">

                <p>
                    Aşağıdaki alanlar otomatik değiştirilmez. Her biri için ne yapılacağını seçebilirsiniz.
                    Bu adımda henüz işlem uygulanmaz; seçimleri hazırlıyoruz.
                </p>

                ${cardsHtml}

                <div class="manual-risk-footer">
                    <button
                        type="button"
                        class="btn btn-primary"
                        onclick="applySelectedManualCleaningOperations()"
                    >
                        Seçilen Manuel İşlemleri Uygula
                    </button>

                    <button
                        type="button"
                        class="btn btn-secondary"
                        onclick="goToTransformStep()"
                    >
                        Bu Alanları Boş Bırakıp Devam Et
                    </button>
                </div>

                <div id="manual-cleaning-result-area" style="margin-top:1rem;"></div>
            </div>
        `;
    }


    function onManualOperationChange(index) {
        const select = document.getElementById(`manual-op-select-${index}`);
        const customInput = document.getElementById(`manual-custom-value-${index}`);
        const helper = document.getElementById(`manual-helper-${index}`);

        if (!select) return;

        const selectedOption = select.options[select.selectedIndex];
        const selectedValue = select.value;

        if (helper) {
            helper.innerText = selectedOption?.dataset?.helper || '';
        }

        if (customInput) {
            customInput.style.display = selectedValue === 'fill_missing_custom'
                ? 'block'
                : 'none';
        }
    }


    function previewManualCleaningChoice(index) {
        const op = lastSkippedOperations[index];
        const select = document.getElementById(`manual-op-select-${index}`);
        const customInput = document.getElementById(`manual-custom-value-${index}`);

        if (!op || !select) {
            showStatus('Seçim okunamadı.', 'error');
            return;
        }

        const selectedOperation = select.value;
        const customValue = customInput ? customInput.value : '';

        if (selectedOperation === 'fill_missing_custom' && !customValue.trim()) {
            showStatus('Özel değer seçtiyseniz bir değer girmelisiniz.', 'error');
            return;
        }

        showStatus(
            `${op.column_name} için "${select.options[select.selectedIndex].text}" seçimi hazırlandı. Bir sonraki adımda bu seçimi backend'e bağlayacağız.`,
            'info'
        );
    }

    function collectSelectedManualCleaningOperations() {
        const operations = [];

        lastSkippedOperations.forEach((op, index) => {
            const select = document.getElementById(`manual-op-select-${index}`);
            const customInput = document.getElementById(`manual-custom-value-${index}`);

            if (!op || !select) return;

            const operationType = select.value;
            const customValue = customInput ? customInput.value.trim() : '';

            if (operationType === 'leave_empty') {
                return;
            }

            if (operationType === 'fill_missing_custom' && !customValue) {
                operations.push({
                    column_name: op.column_name,
                    operation_type: operationType,
                    value: null,
                    frontend_error: 'Özel değer girilmedi.'
                });
                return;
            }

            operations.push({
                column_name: op.column_name,
                operation_type: operationType,
                value: operationType === 'fill_missing_custom' ? customValue : null
            });
        });

        return operations;
    }


    function buildManualCleaningResultHtml(data) {
        const applied = data?.applied_operations || [];
        const skipped = data?.skipped_operations || [];

        const appliedHtml = applied.length
            ? applied.map(op => `
                <li style="margin-bottom:0.45rem;">
                    <strong>${op.column_name}</strong>:
                    ${op.operation_type}
                    ${op.value ? ` · Değer: <code>${op.value}</code>` : ''}
                </li>
            `).join('')
            : '<li>Uygulanan manuel işlem yok.</li>';

        const skippedHtml = skipped.length
            ? skipped.map(op => `
                <li style="margin-bottom:0.45rem;">
                    <strong>${op.column_name || 'Bilinmeyen alan'}</strong>:
                    ${op.reason || 'İşlem uygulanmadı.'}
                </li>
            `).join('')
            : '<li>Atlanan işlem yok.</li>';

        return `
            <div style="
                padding:1rem;
                border-radius:12px;
                background:rgba(34,197,94,0.08);
                border:1px solid rgba(34,197,94,0.20);
                line-height:1.6;
            ">
                <h3 style="margin-top:0;margin-bottom:0.75rem;">
                    Manuel Temizlik Sonucu
                </h3>

                <p>
                    <strong>${data?.applied_count || 0}</strong> manuel işlem uygulandı,
                    <strong>${data?.skipped_count || 0}</strong> işlem atlandı veya boş bırakıldı.
                </p>

                <div style="margin-top:0.75rem;">
                    <strong>Uygulanan işlemler:</strong>
                    <ul style="margin-top:0.5rem;padding-left:1.25rem;">
                        ${appliedHtml}
                    </ul>
                </div>

                <div style="margin-top:0.75rem;">
                    <strong>Atlanan / boş bırakılan işlemler:</strong>
                    <ul style="margin-top:0.5rem;padding-left:1.25rem;">
                        ${skippedHtml}
                    </ul>
                </div>
            </div>
        `;
    }


    async function applySelectedManualCleaningOperations() {
        const operations = collectSelectedManualCleaningOperations();

        const frontendErrors = operations.filter(op => op.frontend_error);

        if (frontendErrors.length > 0) {
            showStatus(
                `${frontendErrors[0].column_name} için özel değer girmelisiniz.`,
                'error'
            );
            return;
        }

        if (operations.length === 0) {
            showStatus(
                'Uygulanacak manuel işlem seçilmedi. Boş bırakılan alanlarla devam edebilirsiniz.',
                'info'
            );
            return;
        }

        showStatus('Seçilen manuel temizlik işlemleri uygulanıyor...', 'info');

        try {
            const result = await api('manual-clean/', {
                method: 'POST',
                body: JSON.stringify({
                    operations: operations
                })
            });

            const data = result.data || {};
            const resultArea = document.getElementById('manual-cleaning-result-area');

            if (resultArea) {
                resultArea.innerHTML = buildManualCleaningResultHtml(data);
                resultArea.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }

            showStatus(
                result.message || 'Manuel temizlik işlemleri uygulandı.',
                'success'
            );

            if (typeof setAI === 'function') {
                setAI(
                    `${data.applied_count || 0} manuel temizlik işlemi uygulandı. ` +
                    `Dilerseniz artık veri dönüştürme adımına geçebilirsiniz.`
                );
            }

        } catch (e) {
            showStatus('Hata: ' + e.message, 'error');
            console.error(e);
        }
    }

    async function autoClean() {
        showLoader('Güvenli temizlik işlemleri uygulanıyor...');

        try {
            const result = await api('auto-clean/', { method: 'POST' });
            const data = result.data || {};
            lastSkippedOperations = data.skipped_operations || [];
            const summaryHtml = buildCleaningSummaryHtml(data);
            window._cleaningSummaryHtml = summaryHtml;

            if (typeof hideLoader === 'function') {
                await hideLoader(); // Sayfa içeriğinin (ve summaryArea'nın) gelmesini bekle
            }

            showStatus(
                result.message || 'Güvenli temizlik işlemleri tamamlandı.',
                'success'
            );

            // loadStep/loadStep2 bittikten sonra summary-area DOM'da olmalı
            const summaryArea = document.getElementById('cleaning-summary-area');

            if (summaryArea) {
                // Sadece iki buton göster
                summaryArea.innerHTML = `
                    <div style="display:flex; gap: 1.5rem; margin-top: 2.5rem; justify-content: center; flex-wrap: wrap;">
                        <button class="wizard-action-btn wizard-btn-info" onclick="openCleaningModal('summary')">
                            <i data-lucide="file-check-2"></i> Temizlik Özeti
                        </button>
                        <button class="wizard-action-btn wizard-btn-warning" onclick="openCleaningModal('manual')">
                            <i data-lucide="alert-circle"></i> Kontrol Gerektiren Alanlar
                        </button>
                    </div>
                    <!-- Eski HTML buraya render olmuyor, modal içine aktarılacak -->
                    <div id="manual-risk-cleaning-area" style="display:none;"></div>
                `;

                // Render in the hidden area or modal
                renderManualRiskCleaningArea(lastSkippedOperations);

                summaryArea.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            } else {
                console.warn('cleaning-summary-area bulunamadı.');
            }

            if (typeof setAI === 'function') {
                setAI(
                    `${data.applied_count || 0} güvenli temizlik işlemi uygulandı. ` +
                    `${data.skipped_count || 0} işlem kullanıcı kontrolüne bırakıldı. ` +
                    `Detayları sağdaki Temizlik Özeti bölümünde görebilirsiniz.`
                );
            }

        } catch (e) {
            if (typeof hideLoader === 'function') {
                await hideLoader();
            }
            showStatus('Hata: ' + e.message, 'error');
        }
    }

    function goToTransformStep() {
        currentStep = 3;
        loadStep();
    }

    // ── Step 3: Transformation ──
    async function loadStep3() {
        showLoader('Dönüşüm önerileri hazırlanıyor...');
        setAI('Veri formatlarını inceliyorum...');

        try {
            const suggestions = (await api('transformation-suggestions/')).data;
            let html = '<h3>Veri Dönüştürme</h3>';

            if (suggestions.length > 0) {
                window._transformSuggestions = suggestions;
                html += '<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">';
                html += '<p style="color:var(--text-muted);margin-bottom:0;">Aşağıdaki format düzeltmeleri önerilmektedir:</p>';
                html += '<button type="button" class="btn btn-sm btn-primary" onclick="applyAllTransforms()"><i data-lucide="check-square"></i> Tümünü Uygula</button>';
                html += '</div>';
                suggestions.forEach((s, i) => {
                    const key = transformKey(s.operation_type, s.column_name);
                    if (s.applied) {
                        appliedTransformKeys.add(key);
                    }

                    const isApplied = Boolean(s.applied) || appliedTransformKeys.has(key);
                    const buttonId = `transform-btn-${i}`;
                    const buttonClass = isApplied ? 'btn-secondary' : 'btn-primary';
                    const disabledAttr = isApplied ? 'disabled' : '';
                    const appliedStyle = isApplied ? 'style="opacity:0.7;"' : '';
                    const buttonContent = isApplied ? '<i data-lucide="check"></i> Uygulandı' : 'Uygula';

                    html += `<div class="suggestion-card transform-card">
                        <h4>${escapeHtml(s.column_name)} — ${escapeHtml(s.label)}</h4>
                        <p>${escapeHtml(s.reason)}</p>
                        <div class="actions">
                            <button
                                id="${buttonId}"
                                class="btn btn-sm ${buttonClass}"
                                data-op="${escapeHtml(s.operation_type)}"
                                data-col="${escapeHtml(s.column_name)}"
                                onclick="applyTransformFromButton(this)"
                                ${disabledAttr}
                                ${appliedStyle}
                            >${buttonContent}</button>
                        </div>
                    </div>`;
                });
            } else {
                html += '<div class="empty-state" style="padding:1rem;"><p>Otomatik dönüşüm gerektiren bir durum bulunamadı. Devam edebilirsiniz.</p></div>';
            }

            // Manual Mode UI
            let colOptions = (window._columns || []).map(c => `<option value="${c.column_name}">${c.column_name}</option>`).join('');
            html += `<div class="card mt-4" style="background:rgba(255,255,255,0.02); border:1px solid var(--border); padding:1.25rem;">
                <h4 style="margin-bottom:0.75rem; font-size:0.95rem;">Manuel Dönüşüm Ekle</h4>
                <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
                    <select id="manual-trans-col" style="padding:0.4rem; background:#ffffff; color:#0f172a; border:1px solid var(--border); border-radius:6px;">
                        <option value="">-- Kolon Seç --</option>
                        ${colOptions}
                    </select>
                    <select id="manual-trans-op" style="padding:0.4rem; background:#ffffff; color:#0f172a; border:1px solid var(--border); border-radius:6px;">
                        <option value="parse_datetime">Tarih Formatına Çevir</option>
                        <option value="extract_date_parts">Yıl/Ay/Gün Parçala</option>
                        <option value="parse_money">Para Formatını Sayıya Çevir</option>
                        <option value="convert_numeric">Sayısal Formata Çevir (Metni Sayı Yap)</option>
                        <option value="strip_text">Boşlukları Temizle (Trim)</option>
                        <option value="normalize_case">Harf Düzenle (Title Case)</option>
                    </select>
                    <button class="btn btn-sm btn-primary" onclick="if(!document.getElementById('manual-trans-col').value){alert('Kolon seçiniz');return;} applyTransform(document.getElementById('manual-trans-op').value, document.getElementById('manual-trans-col').value)">Uygula</button>
                </div>
            </div>`;

            content.innerHTML = html;
            lucide.createIcons();
            setAI('Format düzeltme önerilerimi görebilirsiniz. Uygulamak istediğinizi seçin veya "İleri" ile devam edin.');
        } catch (e) {
            content.innerHTML = `<div class="status-msg error">${e.message}</div>`;
        }
    }

    // ── Step 4: Charts ──
    async function loadStep4() {
        showLoader('Grafik önerileri oluşturuluyor...');
        setAI('Verileriniz için en uygun grafikleri belirliyorum...');

        try {
            const suggestions = (await api('chart-suggestions/')).data;
            let html = '<h3>Görselleştirme Önerileri</h3>';

            if (suggestions.length > 0) {
                html += '<p style="color:var(--text-muted);margin-bottom:1rem;">Verilerinize uygun grafik önerileri:</p>';
                suggestions.forEach((chart, i) => {
                    const isGenerated = Boolean(chart.generated && chart.generated_chart);
                    const buttonContent = isGenerated ? '<i data-lucide="check"></i> Oluşturuldu' : 'Grafiği Oluştur';
                    const disabledAttr = isGenerated ? 'disabled' : '';

                    html += `<div class="suggestion-card chart-card">
                        <h4>${escapeHtml(chart.title)} <span class="badge">${escapeHtml(chart.chart_type)}</span></h4>
                        <p>${escapeHtml(chart.reason)}</p>
                        <div class="actions">
                            <button class="btn btn-sm btn-primary" onclick="generateChart(${i})" id="chart-btn-${i}" ${disabledAttr}>${buttonContent}</button>
                        </div>
                        <div id="chart-result-${i}"></div>
                    </div>`;
                });
                window._chartSuggestions = suggestions;
            } else {
                html += '<div class="empty-state"><p>Grafik önerisi üretilemedi. Verileriniz bu aşama için yeterli çeşitlilik içermiyor olabilir.</p></div>';
            }

            html += '<div id="chart-display-area"></div>';
            content.innerHTML = html;
            suggestions.forEach((chart, i) => {
                if (chart.generated && chart.generated_chart) {
                    renderChartResult(i, chart, chart.generated_chart);
                }
            });
            lucide.createIcons();
            setAI('Verilerinize uygun grafikleri yukarıda listeledim. Görmek istediğiniz grafiği oluşturabilirsiniz.');

            const aiBtn = document.getElementById('get-ai-btn');
            if (aiBtn) {
                aiBtn.style.display = 'block';
                aiBtn.innerHTML = '<i data-lucide="sparkles"></i> Grafik önerilerini AI ile açıkla';

                aiBtn.onclick = async function () {
                    const oldHtml = aiBtn.innerHTML;

                    aiBtn.disabled = true;
                    aiBtn.innerHTML = 'AI yorumu hazırlanıyor...';

                    setAI('Grafik önerilerinizi yorumluyorum...');

                    try {
                        const response = await api('chart-comment/', {
                            method: 'POST'
                        });

                        const comment =
                            response?.comment ||
                            response?.data?.comment ||
                            response?.ai_comment ||
                            response?.data?.ai_comment ||
                            'Grafikler için AI yorumu alınamadı.';

                        setAI(comment);
                    } catch (error) {
                        setAI('Grafik yorumu alınamadı. Veri görselleştirme adımına AI yorumu olmadan devam edebilirsiniz.');
                    } finally {
                        aiBtn.disabled = false;
                        aiBtn.innerHTML = oldHtml;

                        if (window.lucide) {
                            lucide.createIcons();
                        }
                    }
                };

                if (window.lucide) {
                    lucide.createIcons();
                }
            }
        } catch (e) {
            content.innerHTML = `<div class="status-msg error">${e.message}</div>`;
        }
    }

    // ── Step 5: Report ──
    async function loadStep5() {
        showLoader(isReportView ? 'Rapor yükleniyor...' : 'Final raporu oluşturuluyor...');
        scrollWizardToTop('auto');
        setAI(isReportView ? 'Kaydedilmiş raporunuzu açıyorum...' : 'Tüm analiz sonuçlarını birleştirip raporunuzu hazırlıyorum...');

        try {
            const result = isReportView
                ? await api('report/', { method: 'GET' })
                : await api('generate-report/', { method: 'POST' });
            const report = result.data;
            let charts = [];

            try {
                charts = (await api('charts/')).data || [];
            } catch (chartError) {
                charts = [];
            }

            // Markdown render
            let renderedSummary;
            try {
                renderedSummary = typeof marked !== 'undefined' ? marked.parse(report.summary_text) : report.summary_text;
            } catch(e) {
                renderedSummary = report.summary_text;
            }

            // Görev 2: temporary storage kontrolü
            let downloadBtn = '';
            if (report.storage_preference === 'temporary') {
                downloadBtn = `<div class="status-msg" style="background:rgba(245,158,11,0.1);color:#f59e0b;border:1px solid rgba(245,158,11,0.2);text-align:center;padding:1rem;">
                    <i data-lucide="alert-triangle"></i> Bu veri seti "geçici" olarak işaretlendiği için dosyalar analiz sonunda otomatik silindi. İndirme mevcut değil.
                </div>`;
            } else {
                downloadBtn = `<button onclick="downloadCleanedFile()" class="btn btn-primary" id="download-cleaned-btn">
                    <i data-lucide="download"></i> Temizlenmiş Veriyi İndir
                </button>`;
            }

            const chartsHtml = charts.length > 0
                ? `<div class="report-charts" style="margin-bottom:0;">
                    <h4 style="font-size: 1.35rem; margin-bottom: 0.5rem; color: var(--text-main);">Oluşturulan Grafikler</h4>
                    <p style="color: var(--text-muted); margin-bottom: 1.5rem;">Görselleştirme adımında oluşturduğunuz grafikler rapora eklendi.</p>
                    ${charts.map((chart, i) => `
                        <div class="suggestion-card report-chart-card">
                            <h4>${escapeHtml(chart.title)} <span class="badge">${escapeHtml(chart.chart_type)}</span></h4>
                            <div id="chart-result-${i}"></div>
                            ${chart.ai_comment ? `
                            <div style="margin-top:1rem;padding:0.85rem 1rem;background:rgba(99,102,241,0.08);border-radius:10px;font-size:0.85rem;color:var(--text-muted);line-height:1.6;">
                                <strong style="color:var(--primary);">AI Yorumu:</strong> ${escapeHtml(chart.ai_comment)}
                            </div>
                            ` : ''}
                        </div>
                    `).join('')}
                </div>`
                : '';

            let html = `<div class="report-card">
                <div class="report-body">
                    <div class="report-summary-content" style="margin-bottom: ${chartsHtml ? '2.5rem' : '0'};">
                        ${renderedSummary}
                    </div>
                    ${chartsHtml ? `<hr style="border: 0; border-top: 1px solid var(--border); margin-bottom: 2rem;">${chartsHtml}` : ''}
                </div>
                <div class="download-btns">
                    ${downloadBtn}
                    <button onclick="printReport()" class="btn btn-primary" id="pdf-download-btn" style="display:inline-flex;align-items:center;gap:0.5rem;background:#10b981;border-color:#10b981;">
                        <i data-lucide="file-down"></i> Raporu İndir (PDF)
                    </button>
                    <a href="/" class="btn btn-secondary">
                        <i data-lucide="home"></i> Dashboard'a Dön
                    </a>
                </div>
            </div>`;
            content.innerHTML = html;
            charts.forEach((chart, i) => renderChartResult(i, chart, chart, false));
            lucide.createIcons();
            requestAnimationFrame(() => scrollWizardToTop('auto'));
            if (!isReportView) {
                showReportCompleteToast();
            }
            setAI('Tebrikler! Verileriniz başarıyla analiz edildi.');
        } catch (e) {
            content.innerHTML = `<div class="status-msg error">${e.message}</div>`;
            setAI('Rapor oluşturulurken bir hata oluştu. Lütfen tekrar deneyin.');
        }
    }

    async function downloadCleanedFile() {
        const btn = document.getElementById('download-cleaned-btn');
        if (btn) {
            btn.disabled = true;
            btn.innerHTML = '<i data-lucide="loader-2" class="spin"></i> İndiriliyor...';
            lucide.createIcons();
        }

        try {
            const jwt = localStorage.getItem('access_token');
            const headers = {};
            if (jwt) headers['Authorization'] = 'Bearer ' + jwt;

            const res = await fetch(`${BASE}/${sessionId}/download-cleaned-file/`, { headers });

            if (!res.ok) {
                const errorData = await res.json().catch(() => null);
                throw new Error(errorData?.message || 'Dosya indirilemedi. HTTP ' + res.status);
            }

            const blob = await res.blob();
            const disposition = res.headers.get('Content-Disposition') || '';
            let filename = 'temizlenmis_veri.csv';
            const match = disposition.match(/filename[*]?=["']?(?:UTF-8'')?([^"';]+)/i);
            if (match) filename = decodeURIComponent(match[1]);

            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            showStatus('Temizlenmiş veri başarıyla indirildi!', 'success');
        } catch (e) {
            showStatus('İndirme hatası: ' + e.message, 'error');
            console.error('Download error:', e);
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.innerHTML = '<i data-lucide="download"></i> Temizlenmiş Veriyi İndir';
                lucide.createIcons();
            }
        }
    }

    function printReport() {
        const reportBody = document.querySelector('.report-body');
        if (!reportBody) return;

        // Rapordaki tüm canvas elementlerini PNG'ye çevir
        const clone = reportBody.cloneNode(true);
        const origCanvases = reportBody.querySelectorAll('canvas');
        const cloneCanvases = clone.querySelectorAll('canvas');
        origCanvases.forEach((canvas, idx) => {
            try {
                const img = document.createElement('img');
                img.src = canvas.toDataURL('image/png');
                img.style.width = canvas.offsetWidth + 'px';
                img.style.height = canvas.offsetHeight + 'px';
                img.style.maxWidth = '100%';
                cloneCanvases[idx].parentNode.replaceChild(img, cloneCanvases[idx]);
            } catch(e) {}
        });

        const reportHtml = clone.innerHTML;

        // Yeni temiz pencere aç
        const printWin = window.open('', '_blank', 'width=900,height=700');
        printWin.document.write(`
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>Analiz Raporu</title>
    <link href="https://fonts.googleapis.com/css2?family=Epilogue:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        @page { margin: 1.5cm; }
        * { box-sizing: border-box; }
        body {
            font-family: 'Epilogue', sans-serif;
            font-size: 12pt;
            color: #1e293b;
            background: white;
            margin: 0;
            padding: 1rem 2rem;
            line-height: 1.8;
        }
        h1, h2, h3, h4 { color: #1e293b; margin-top: 1.2em; margin-bottom: 0.4em; }
        h1 { font-size: 20pt; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.4em; }
        h2 { font-size: 15pt; }
        h3, h4 { font-size: 13pt; }
        p, li { margin: 0.4em 0; }
        ul { padding-left: 1.5em; }
        img { max-width: 100%; height: auto; display: block; margin: 1em 0; }
        hr { border: 0; border-top: 1px solid #e2e8f0; margin: 1.5em 0; }
        .suggestion-card {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1.2rem;
            break-inside: avoid;
            page-break-inside: avoid;
            background: transparent;
            box-shadow: none;
        }
        .suggestion-card:hover { transform: none; box-shadow: none; }
        .badge {
            display: inline-block;
            background: #e0e7ff;
            color: #4338ca;
            padding: 0.1em 0.5em;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: 600;
            margin-left: 0.5em;
        }
        .report-charts h4 { font-size: 14pt; }
        @media print {
            body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
        }
    </style>
</head>
<body>
    ${reportHtml}
</body>
</html>`);
        printWin.document.close();

        // Font yüklenmesini bekle sonra yazdır
        printWin.onload = () => {
            setTimeout(() => {
                printWin.focus();
                printWin.print();
            }, 700);
        };
    }

    async function getSingleChartComment(index, chartId) {
        const commentBox = document.getElementById(`chart-ai-comment-${index}`);
        const btn = document.getElementById(`chart-ai-btn-${index}`);

        if (btn) {
            btn.disabled = true;
            btn.innerText = 'AI yorumu hazırlanıyor...';
        }

        if (commentBox) {
            commentBox.style.display = 'block';
            commentBox.innerHTML = '<strong style="color:var(--primary);">AI Yorumu:</strong> Yorum oluşturuluyor, lütfen bekleyin...';
        }

        try {
            const response = await api('single-chart-comment/', {
                method: 'POST',
                body: { chart_id: chartId }
            });

            const comment = response.data?.comment || response.comment || 'Yorum alınamadı.';
            commentBox.innerHTML = `<strong style="color:var(--primary);">AI Yorumu:</strong> ${comment}`;
        } catch (error) {
            commentBox.innerHTML = '<strong style="color:red;">Hata:</strong> AI yorumu alınamadı.';
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.innerText = 'Bu grafiği AI ile yorumla';
            }
        }
    }

    // ── Actions ──
    async function applyOp(opType, colName) {
        try {
            const body = { operation_type: opType };
            if (colName) body.column_name = colName;
            const result = await api('apply-cleaning-operation/', { method: 'POST', body });
            showStatus(result.message || 'İşlem başarıyla uygulandı!', 'success');
            setTimeout(() => loadStep2(), 1000);
        } catch (e) {
            showStatus('İşlem uygulanamadı: ' + e.message, 'error');
        }
    }

    async function applyTransform(opType, colName, btnId) {
        try {
            await api('apply-transformation/', { method: 'POST', body: { operation_type: opType, column_name: colName } });
            appliedTransformKeys.add(transformKey(opType, colName));

            if (btnId) {
                markTransformButtonApplied(document.getElementById(btnId));
            } else {
                setTimeout(() => loadStep3(), 1000);
            }
        } catch (e) {
            showStatus('Dönüşüm uygulanamadı: ' + e.message, 'error');
        }
    }

    async function applyAllTransforms() {
        if (!window._transformSuggestions) return;
        
        let hasError = false;
        
        for (let i = 0; i < window._transformSuggestions.length; i++) {
            const s = window._transformSuggestions[i];
            const key = transformKey(s.operation_type, s.column_name);
            if (!Boolean(s.applied) && !appliedTransformKeys.has(key)) {
                try {
                    await api('apply-transformation/', { method: 'POST', body: { operation_type: s.operation_type, column_name: s.column_name } });
                    appliedTransformKeys.add(key);
                } catch (e) {
                    hasError = true;
                    showStatus('Dönüşüm uygulanamadı (' + s.column_name + '): ' + e.message, 'error');
                }
            }
        }
        
        setTimeout(() => loadStep3(), 1000);
    }

    async function generateChart(index) {
        const chart = window._chartSuggestions[index];
        const btn = document.getElementById(`chart-btn-${index}`);
        const resultDiv = document.getElementById(`chart-result-${index}`);
        btn.disabled = true;
        btn.textContent = 'Oluşturuluyor...';

        try {
            const result = await api('generate-chart/', {
                method: 'POST',
                body: {
                    chart_type: chart.chart_type,
                    title: chart.title,
                    x_column: chart.x_column,
                    y_column: chart.y_column,
                    aggregation: chart.aggregation || 'sum',
                }
            });
            const data = result.data;
            console.log("GENERATE CHART DATA:", data);

            chart.generated = true;
            chart.generated_chart = data;
            renderChartResult(index, chart, data);
            markChartButtonGenerated(btn);
        } catch (e) {
            const reason = e.errorReason || e.message || 'Bilinmeyen hata';
            resultDiv.innerHTML = `<div class="status-msg error">Grafik verisi üretilemedi: ${reason}</div>`;
            btn.disabled = false;
            btn.textContent = 'Tekrar Dene';
        }
    }

    // ── Main Load ──
    async function loadStep() {
        updateStepUI();
        switch (currentStep) {
            case 1: return await loadStep1();
            case 2: return await loadStep2();
            case 3: return await loadStep3();
            case 4: return await loadStep4();
            case 5: return await loadStep5();
        }
    }

    // Initial load
    loadStep();

    // Modal Logic
    function openCleaningModal(type) {
        const overlay = document.getElementById('glass-modal-overlay');
        const title = document.getElementById('glass-modal-title');
        const body = document.getElementById('glass-modal-body');
        
        if (type === 'summary') {
            title.innerText = 'Temizlik Özeti';
            body.innerHTML = window._cleaningSummaryHtml || '<p>Özet bulunamadı.</p>';
        } else if (type === 'manual') {
            title.innerText = 'Kontrol Gerektiren Alanlar İçin Manuel Seçim';
            body.innerHTML = '<div id="modal-manual-risk-area"></div>';
            renderManualRiskCleaningArea(lastSkippedOperations, 'modal-manual-risk-area');
        }
        
        overlay.classList.add('active');
        lucide.createIcons();
    }
    
    function closeCleaningModal() {
        document.getElementById('glass-modal-overlay').classList.remove('active');
    }

