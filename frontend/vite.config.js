import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/ui/',
  server: {
    proxy: {
      '/employees': 'http://127.0.0.1:8000',
      '/leave-types': 'http://127.0.0.1:8000',
      '/leave-balances': 'http://127.0.0.1:8000',
      '/leave-requests': 'http://127.0.0.1:8000',
    },
  },
  build: {
    outDir: '../app/static',
    emptyOutDir: true,
  },
})
