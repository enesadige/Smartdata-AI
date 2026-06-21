import { useEffect, useRef } from 'react'

/* base.html'deki dashboard arka plan canvas – birebir kopyala */
export default function NetworkCanvas({ opacity = 0.8 }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const colors = ['37, 99, 235', '59, 130, 246', '148, 163, 184', '203, 213, 225']
    const nodes = []
    let width = 0, height = 0, rafId

    function seedNodes() {
      nodes.length = 0
      const count = Math.max(50, Math.floor((width * height) / 22000))
      for (let i = 0; i < count; i++) {
        nodes.push({
          x: Math.random() * width, y: Math.random() * height,
          vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4,
          r: 1.5 + Math.random() * 3, c: colors[i % colors.length],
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
          if (distance < 160) {
            ctx.strokeStyle = `rgba(${node.c}, ${0.8 * (1 - distance / 160)})`
            ctx.lineWidth = 1.5; ctx.beginPath()
            ctx.moveTo(node.x, node.y); ctx.lineTo(other.x, other.y); ctx.stroke()
          }
        }
        ctx.fillStyle = `rgba(${node.c}, 0.9)`
        ctx.beginPath(); ctx.arc(node.x, node.y, node.r, 0, Math.PI * 2); ctx.fill()
      })
      rafId = requestAnimationFrame(drawField)
    }

    window.addEventListener('resize', resizeCanvas)
    resizeCanvas()
    rafId = requestAnimationFrame(drawField)
    return () => { cancelAnimationFrame(rafId); window.removeEventListener('resize', resizeCanvas) }
  }, [])

  return (
    <canvas
      ref={canvasRef}
      style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', zIndex: -10, pointerEvents: 'none', opacity }}
    />
  )
}
