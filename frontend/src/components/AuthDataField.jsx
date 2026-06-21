import { useEffect, useRef } from 'react'

/* auth_base.html'deki arka plan canvas animasyonu – birebir kopyala */
export default function AuthDataField() {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const colors = ['0, 68, 255', '30, 58, 138', '77, 139, 255']
    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const nodes = []
    let width = 0, height = 0, rafId

    function seedNodes() {
      nodes.length = 0
      const count = Math.max(42, Math.floor((width * height) / 26000))
      for (let i = 0; i < count; i++) {
        nodes.push({
          x: Math.random() * width, y: Math.random() * height,
          vx: (Math.random() - 0.5) * 0.38, vy: (Math.random() - 0.5) * 0.38,
          r: 1.6 + Math.random() * 3.8, c: colors[i % colors.length],
        })
      }
    }

    function resizeCanvas() {
      const ratio = Math.min(window.devicePixelRatio || 1, 2)
      width = window.innerWidth; height = window.innerHeight
      canvas.width = Math.floor(width * ratio)
      canvas.height = Math.floor(height * ratio)
      canvas.style.width = `${width}px`
      canvas.style.height = `${height}px`
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0)
      seedNodes()
    }

    function drawField() {
      ctx.clearRect(0, 0, width, height)
      nodes.forEach((node, index) => {
        node.x += node.vx; node.y += node.vy
        if (node.x < -20 || node.x > width + 20) node.vx *= -1
        if (node.y < -20 || node.y > height + 20) node.vy *= -1
        for (let j = index + 1; j < nodes.length; j++) {
          const other = nodes[j]
          const dx = node.x - other.x, dy = node.y - other.y
          const distance = Math.hypot(dx, dy)
          if (distance < 145) {
            ctx.strokeStyle = `rgba(${node.c}, ${0.12 * (1 - distance / 145)})`
            ctx.lineWidth = 1; ctx.beginPath()
            ctx.moveTo(node.x, node.y); ctx.lineTo(other.x, other.y); ctx.stroke()
          }
        }
        ctx.fillStyle = `rgba(${node.c}, 0.35)`
        ctx.beginPath(); ctx.arc(node.x, node.y, node.r, 0, Math.PI * 2); ctx.fill()
      })
      if (!prefersReduced) rafId = requestAnimationFrame(drawField)
    }

    resizeCanvas()
    drawField()
    window.addEventListener('resize', resizeCanvas, { passive: true })
    return () => { cancelAnimationFrame(rafId); window.removeEventListener('resize', resizeCanvas) }
  }, [])

  return <canvas ref={canvasRef} className="auth-data-field" aria-hidden="true" />
}
