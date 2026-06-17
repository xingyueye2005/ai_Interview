import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import healthCheckPlugin from './vite-plugin-health.js'

export default defineConfig({
  plugins: [vue(), healthCheckPlugin()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 5173,
    host: true,
    proxy: {
      // 开发期前端请求 /agent/** 会被转发到后端 8000 端口
      '/agent': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  }
})
