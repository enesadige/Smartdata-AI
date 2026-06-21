import { useEffect, useRef } from 'react'
import { Link } from 'react-router-dom'
import AuthDataField from '../components/AuthDataField'

/* landing.html birebir kopyası – tüm HTML yapısı ve JS mantığı aynen taşındı */
export default function LandingPage() {
  const initialized = useRef(false)

  useEffect(() => {
    if (initialized.current) return
    initialized.current = true

    // landing.html'deki tüm JS mantığını çalıştır
    const script = document.createElement('script')
    script.textContent = landingScript
    document.body.appendChild(script)
    return () => { try { document.body.removeChild(script) } catch {} }
  }, [])

  return (
    <div className="intro-page" id="introPage">
      <canvas className="data-field" id="dataField" aria-hidden="true"></canvas>

      <header className="intro-nav">
        <div className="intro-brand">
          <img src="/img/logo.png" alt="SmartData AI Logo" className="intro-brand-logo" />
          <span>SmartData <span className="ai-text">AI</span></span>
        </div>
        <button className="ham" id="mobileMenuBtn"><span></span><span></span><span></span></button>
        <div className="nav-right" id="navRight">
          <div className="nav-pill" id="navPill">
            <a href="#hero">Ana Sayfa</a>
            <a href="#expandSlider">Özellikler</a>
            <a href="#processSlider">Süreç</a>
            <a href="#ornekler">Nasıl Çalışır</a>
          </div>
          <nav className="intro-nav-links">
            <Link to="/login" className="intro-nav-btn btn-ghost">Giriş Yap</Link>
            <Link to="/register" className="intro-nav-btn btn-ghost">Kayıt Ol</Link>
          </nav>
        </div>
      </header>

      <main>
        <section className="hero-video-sec" id="hero" aria-labelledby="introTitle">
          <div className="hero-video-wrapper">
            <video autoPlay muted loop playsInline className="hero-video">
              <source src="/img/18743334-hd_1920_1080_60fps.mp4" type="video/mp4" />
            </video>
          </div>
          <div className="hero-video-overlay"></div>
          <div className="hero-ct">
            <p className="hero-tag">[ AI DESTEKLİ • VERİ ANALİZİ ]</p>
            <h1 className="hero-h" id="introTitle">
              <span className="split-line">Veri Dosyalarını</span>
              <span className="split-line">Analize Dönüştür</span>
            </h1>
            <p className="hero-sub">Veri analizi için teknik bilgiye ihtiyacınız yok. Dosyanızı yükleyin, gerisini yapay zekaya bırakın.</p>
            <div className="hero-services">
              <Link to="/register" className="hero-svc-btn primary" id="heroCtaBtn">Ücretsiz Başla</Link>
            </div>
          </div>
          <div className="scroll-ind"><div className="scroll-dot"></div><span>Aşağı Kaydır</span></div>
        </section>

        <section className="expand-slider-sec" id="expandSlider">
          <div style={{ textAlign: 'center', marginBottom: 30 }}>
            <span className="label label-dark" style={{ margin: 0, color: 'var(--text-main)', borderColor: 'rgba(0,0,0,0.2)' }}>✦ Karmaşık veri süreçlerini basitleştiriyoruz ✦</span>
          </div>
          <div className="expand-container" id="js-expand-container">
            <div className="expand-card active">
              <img src="/img/slider1.png" alt="Yapay Zeka Veri Tanıma" className="expand-bg" />
              <div className="expand-content"><span className="expand-badge">01</span><h2 className="expand-title">Verinizi Otomatik Tanır</h2><p className="expand-desc">Yüklediğiniz dosyaları anında okur, içeriği analiz eder.</p></div>
            </div>
            <div className="expand-card">
              <img src="/img/slider2.png" alt="Akıllı Veri Temizleme" className="expand-bg" />
              <div className="expand-content"><span className="expand-badge">02</span><h2 className="expand-title">Hataları Akıllıca Düzeltir</h2><p className="expand-desc">Eksik verileri, tutarsızlıkları otomatik olarak tespit eder.</p></div>
            </div>
            <div className="expand-card">
              <img src="/img/slider3.png" alt="Profesyonel Raporlama" className="expand-bg" />
              <div className="expand-content"><span className="expand-badge">03</span><h2 className="expand-title">Profesyonel Raporlar Sunar</h2><p className="expand-desc">Sayıları görselleştirilmiş şık grafiklere dönüştürür.</p></div>
            </div>
          </div>
          <div className="expand-nav">
            <button className="expand-btn prev" id="expandPrev" aria-label="Önceki"><svg viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round"><path d="M15 18l-6-6 6-6" /></svg></button>
            <div className="expand-dots" id="expandDots"><span className="dot active"></span><span className="dot"></span><span className="dot"></span></div>
            <button className="expand-btn next" id="expandNext" aria-label="Sonraki"><svg viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round"><path d="M9 18l6-6-6-6" /></svg></button>
          </div>
        </section>

        <section className="fp-slider-sec" id="processSlider">
          <div className="fp-bg-layer" id="fpBgLayer">
            {[1,2,3,4,5].map(i => <img key={i} src={`/img/process${i}.png`} alt={`Adım ${i}`} className={`fp-bg-img${i===1?' active':''}`} />)}
          </div>
          <div className="fp-bg-overlay"></div>
          <div className="fp-slider-inner">
            <div className="fp-left">
              <span className="fp-section-title">SÜRECİMİZ</span>
              <h2 className="fp-big-title" id="fpBigTitle">Veri Yükleme ve Tanıma</h2>
              <p className="fp-description" id="fpDescription">Dosyanızı yükleyin, yapay zeka içeriği anında okuyup anlasın.</p>
            </div>
            <div className="fp-cards-area" id="fpCardsArea">
              {['Veri Yükleme','Akıllı Temizlik','Dönüştürme','Görselleştirme','Sonuç ve Rapor'].map((title, i) => (
                <div key={i} className={`fp-card ${i===0?'fp-card-active':i===1?'fp-card-next1':i===2?'fp-card-next2':'fp-card-hidden'}`}>
                  <div className="fp-card-img"><img src={`/img/process${i+1}.png`} alt={`Adım ${i+1}`} /></div>
                  <div className="fp-card-info"><h3>{title}</h3></div>
                </div>
              ))}
            </div>
          </div>
          <div className="fp-slider-nav">
            <button className="fp-arrow fp-arrow-prev" id="fpSliderPrev"><svg viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round"><path d="M15 18l-6-6 6-6" /></svg></button>
            <div className="fp-dots" id="fpDots">{[0,1,2,3,4].map(i => <button key={i} className={`fp-dot${i===0?' active':''}`}></button>)}</div>
            <button className="fp-arrow fp-arrow-next" id="fpSliderNext"><svg viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round"><path d="M9 18l6-6-6-6" /></svg></button>
          </div>
        </section>

        <section className="intro-section" id="ornekler">
          <div className="section-heading reveal"><h2>Sistem Nasıl Çalışır?</h2><p>Dosyanızı yüklediğiniz andan itibaren SmartData AI'nin sizin için arka planda neler yaptığını canlı görün.</p></div>
          <div className="system-showcase reveal">
            <div className="showcase-steps">
              {['Veri Yükleme ve Tanıma','Akıllı Veri Temizliği','Dönüştürme ve Hazırlık','Otomatik Görselleştirme','Sonuç ve Rapor'].map((title, i) => (
                <div key={i} className={`step-item${i===0?' active':''}`} data-index={i}>
                  <div className="step-icon">{i+1}</div>
                  <div><h3>{title}</h3></div>
                </div>
              ))}
            </div>
            <div className="showcase-visuals">
              <div className="visual-panel active" id="vis-0">
                <div className="mock-ui">
                  <div className="mock-header">satis_verileri.csv <span>BAŞARILI ✓</span></div>
                  <div className="mock-row"><span>siparis_tarihi</span> <span className="badge blue">DATE</span></div>
                  <div className="mock-row"><span>toplam_tutar</span> <span className="badge green">NUMERIC</span></div>
                  <div className="mock-row"><span>musteri_ili</span> <span className="badge purple">CATEGORY</span></div>
                </div>
              </div>
              <div className="visual-panel" id="vis-1"><div className="mock-ui alert"><div className="mock-alert-title">⚠️ 42 Eksik Veri Bulundu</div><p className="mock-text">'toplam_tutar' kolonundaki bazı hücrelerin boş olduğu tespit edildi.</p><div className="mock-action">Yapay Zeka Çözümü:<br/><br/><span style={{color:'#166534'}}>Ortalama değer ile dolduruldu ✓</span></div></div></div>
              <div className="visual-panel" id="vis-2"><div className="mock-ui transform"><div className="transform-step"><span>"12-05-2023"</span> ➔ <span>2023-05-12</span></div><div className="transform-step"><span>"TR-IST"</span> ➔ <span>"İstanbul"</span></div><div className="transform-step"><span>"2,500.00"</span> ➔ <span>2500.00</span></div></div></div>
              <div className="visual-panel" id="vis-3"><div className="mock-ui chart"><div className="css-bar-chart small"><div className="bar" style={{height:'40%'}}></div><div className="bar" style={{height:'70%'}}></div><div className="bar" style={{height:'50%'}}></div><div className="bar" style={{height:'90%'}}></div><div className="bar" style={{height:'60%'}}></div></div></div></div>
              <div className="visual-panel" id="vis-4"><div className="mock-ui" style={{textAlign:'center',padding:40}}><div style={{fontSize:'3rem',marginBottom:10}}>📄</div><h3 style={{marginBottom:10,color:'var(--primary)'}}>Analiz Raporu Hazır!</h3><p style={{color:'var(--text-muted)',marginBottom:20}}>Tüm adımlar tamamlandı.</p></div></div>
            </div>
          </div>
        </section>

        <div className="metric-strip reveal">
          <div className="metric"><strong data-count="100">0</strong><span>% Güvenilir Sonuç</span></div>
          <div className="metric"><strong data-count="0">0</strong><span>Kod Yazma İhtiyacı</span></div>
          <div className="metric"><strong data-count="60">0</strong><span>Kat Daha Hızlı Analiz</span></div>
          <div className="metric"><strong data-count="1">0</strong><span>Tıkla Rapor Alma</span></div>
        </div>
      </main>

      <footer className="site-footer">
        <div className="footer-inner">
          <div className="footer-brand"><img src="/img/logo.png" alt="SmartData AI Logo" /><span>SmartData AI</span></div>
          <div className="footer-actions">
            <Link to="/login" className="intro-nav-btn btn-ghost">Giriş Yap</Link>
            <Link to="/register" className="intro-nav-btn btn-ghost">Kayıt Ol</Link>
          </div>
        </div>
        <div className="footer-bottom">© 2026 SmartData AI.</div>
      </footer>
    </div>
  )
}

// landing.html'deki tüm JS - birebir kopyalandı
const landingScript = `(function(){var root=document.getElementById("introPage");var canvas=document.getElementById("dataField");if(!canvas)return;var ctx=canvas.getContext("2d");var nodes=[];var colors=["0, 68, 255","30, 58, 138","77, 139, 255"];var prefersReduced=window.matchMedia("(prefers-reduced-motion: reduce)").matches;var width=0;var height=0;function resizeCanvas(){var ratio=Math.min(window.devicePixelRatio||1,2);width=window.innerWidth;height=window.innerHeight;canvas.width=Math.floor(width*ratio);canvas.height=Math.floor(height*ratio);canvas.style.width=width+"px";canvas.style.height=height+"px";ctx.setTransform(ratio,0,0,ratio,0,0);seedNodes()}function seedNodes(){nodes.length=0;var count=Math.max(42,Math.floor((width*height)/26000));for(var i=0;i<count;i++){nodes.push({x:Math.random()*width,y:Math.random()*height,vx:(Math.random()-0.5)*0.38,vy:(Math.random()-0.5)*0.38,r:1.6+Math.random()*3.8,c:colors[i%colors.length]})}}function drawField(){ctx.clearRect(0,0,width,height);nodes.forEach(function(node,index){node.x+=node.vx;node.y+=node.vy;if(node.x<-20||node.x>width+20)node.vx*=-1;if(node.y<-20||node.y>height+20)node.vy*=-1;for(var j=index+1;j<nodes.length;j++){var other=nodes[j];var dx=node.x-other.x;var dy=node.y-other.y;var distance=Math.hypot(dx,dy);if(distance<145){ctx.strokeStyle="rgba("+node.c+", "+(0.12*(1-distance/145))+")";ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(node.x,node.y);ctx.lineTo(other.x,other.y);ctx.stroke()}}ctx.fillStyle="rgba("+node.c+", 0.35)";ctx.beginPath();ctx.arc(node.x,node.y,node.r,0,Math.PI*2);ctx.fill()});if(!prefersReduced)requestAnimationFrame(drawField)}function setupReveal(){var items=document.querySelectorAll(".reveal, .insight-card");var observer=new IntersectionObserver(function(entries){entries.forEach(function(entry){if(entry.isIntersecting){entry.target.classList.add("is-visible");observer.unobserve(entry.target)}})},{threshold:0.18});items.forEach(function(item){observer.observe(item)})}function animateCounters(){var counters=document.querySelectorAll("[data-count]");var obs=new IntersectionObserver(function(entries){entries.forEach(function(entry){if(!entry.isIntersecting)return;var el=entry.target;var target=Number(el.dataset.count);var start=performance.now();var duration=1100+Math.min(target,60)*10;function tick(now){var amount=Math.min(1,(now-start)/duration);var eased=1-Math.pow(1-amount,3);el.textContent=String(Math.round(target*eased));if(amount<1)requestAnimationFrame(tick)}requestAnimationFrame(tick);obs.unobserve(el)})},{threshold:0.6});counters.forEach(function(c){obs.observe(c)})}function initSystemShowcase(){var steps=document.querySelectorAll(".step-item");var visuals=document.querySelectorAll(".visual-panel");if(!steps.length||!visuals.length)return;var currentIndex=0;var interval;function showStep(index){steps.forEach(function(s){s.classList.remove("active")});visuals.forEach(function(v){v.classList.remove("active")});steps[index].classList.add("active");visuals[index].classList.add("active");currentIndex=index}steps.forEach(function(step,index){step.addEventListener("click",function(){showStep(index);clearInterval(interval)})});if(!prefersReduced){interval=setInterval(function(){showStep((currentIndex+1)%steps.length)},3000)}}resizeCanvas();setupReveal();animateCounters();var expandCards=document.querySelectorAll(".expand-card");var btnPrev=document.getElementById("expandPrev");var btnNext=document.getElementById("expandNext");var expandDots=document.querySelectorAll("#expandDots .dot");function syncSlider(idx){expandCards.forEach(function(c){c.classList.remove("active")});if(expandDots.length)expandDots.forEach(function(d){d.classList.remove("active")});expandCards[idx].classList.add("active");if(expandDots.length)expandDots[idx].classList.add("active")}expandCards.forEach(function(card,i){card.addEventListener("click",function(){syncSlider(i)})});if(expandDots.length)expandDots.forEach(function(dot,i){dot.addEventListener("click",function(){syncSlider(i)})});function updateSliderBy(dir){var activeIdx=Array.from(expandCards).findIndex(function(c){return c.classList.contains("active")});activeIdx=(activeIdx+dir+expandCards.length)%expandCards.length;syncSlider(activeIdx)}if(btnPrev&&btnNext){btnPrev.addEventListener("click",function(){updateSliderBy(-1)});btnNext.addEventListener("click",function(){updateSliderBy(1)})}initSystemShowcase();var hamBtn=document.getElementById("mobileMenuBtn");var navRight=document.getElementById("navRight");if(hamBtn&&navRight){hamBtn.addEventListener("click",function(){hamBtn.classList.toggle("on");navRight.classList.toggle("active")});document.querySelectorAll(".nav-pill a").forEach(function(link){link.addEventListener("click",function(){if(window.innerWidth<=680){hamBtn.classList.remove("on");navRight.classList.remove("active")}})})}document.querySelectorAll('.nav-pill a[href^="#"]').forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();var target=document.querySelector(a.getAttribute("href"));if(target)target.scrollIntoView({behavior:"smooth",block:"start"})})});var fpData=[{title:"Veri Yükleme ve Tanıma",desc:"Dosyanızı yükleyin, yapay zeka içeriği anında okuyup anlasın."},{title:"Akıllı Veri Temizliği",desc:"Hatalı ve eksik kısımları saniyeler içinde otomatik onarın."},{title:"Dönüştürme ve Hazırlık",desc:"Verilerinizi analiz edilebilir en ideal ve sade formata getirin."},{title:"Otomatik Görselleştirme",desc:"Sayıları anlamlı, estetik ve okunabilir grafiklere dönüştürün."},{title:"Sonuç ve Rapor",desc:"Tüm süreci kapsayan profesyonel raporunuzu hemen indirin."}];var fpBgLayer=document.getElementById("fpBgLayer");var fpCardsArea=document.getElementById("fpCardsArea");var fpBigTitle=document.getElementById("fpBigTitle");var fpDescription=document.getElementById("fpDescription");var fpDots=document.querySelectorAll("#fpDots .fp-dot");if(fpBgLayer){var bgImgs=fpBgLayer.querySelectorAll(".fp-bg-img");var fpCards=fpCardsArea.querySelectorAll(".fp-card");var fpCurrentIdx=0;var fpAutoTimer=null;var fpLen=fpData.length;function applyFpState(){bgImgs.forEach(function(img,i){img.classList.toggle("active",i===fpCurrentIdx)});fpCards.forEach(function(card,i){card.className="fp-card";if(i===fpCurrentIdx)card.classList.add("fp-card-active");else if(i===(fpCurrentIdx+1)%fpLen)card.classList.add("fp-card-next1");else if(i===(fpCurrentIdx+2)%fpLen)card.classList.add("fp-card-next2");else card.classList.add("fp-card-hidden")});fpDots.forEach(function(dot,i){dot.classList.toggle("active",i===fpCurrentIdx)});fpBigTitle.classList.add("fp-title-exit");fpDescription.classList.add("fp-title-exit");setTimeout(function(){fpBigTitle.textContent=fpData[fpCurrentIdx].title;fpDescription.textContent=fpData[fpCurrentIdx].desc;fpBigTitle.classList.remove("fp-title-exit");fpBigTitle.classList.add("fp-title-enter");fpDescription.classList.remove("fp-title-exit");fpDescription.classList.add("fp-title-enter");setTimeout(function(){fpBigTitle.classList.remove("fp-title-enter");fpDescription.classList.remove("fp-title-enter")},500)},250)}function fpGoTo(idx){fpCurrentIdx=((idx%fpLen)+fpLen)%fpLen;applyFpState()}function fpNext(){fpGoTo(fpCurrentIdx+1)}function fpPrev(){fpGoTo(fpCurrentIdx-1)}document.getElementById("fpSliderNext")?.addEventListener("click",function(){fpNext();fpResetAuto()});document.getElementById("fpSliderPrev")?.addEventListener("click",function(){fpPrev();fpResetAuto()});fpDots.forEach(function(dot,i){dot.addEventListener("click",function(){fpGoTo(i);fpResetAuto()})});fpCards.forEach(function(card,i){card.addEventListener("click",function(){fpGoTo(i);fpResetAuto()})});function fpResetAuto(){clearInterval(fpAutoTimer);fpAutoTimer=setInterval(fpNext,5000)}fpResetAuto()}if(prefersReduced){drawField()}else{requestAnimationFrame(drawField)}window.addEventListener("resize",resizeCanvas,{passive:true})})();`
