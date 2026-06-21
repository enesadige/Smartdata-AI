import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const API_PORT = env.VITE_API_PORT || '9000'

  return {
    plugins: [react()],
    server: {
      port: 5100,
      strictPort: true,
      proxy: {
        '/api': `http://127.0.0.1:${API_PORT}`,
        '/media': `http://127.0.0.1:${API_PORT}`,
      },
    },
  }
})
