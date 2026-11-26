import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '^/(system|auth|workspace|testing|research|assistant)/': process.env.MATERIAL_BACKEND_URL || 'http://127.0.0.1:8000',
    },
  },
})
