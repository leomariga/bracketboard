import ui from '@nuxt/ui/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// Only needed when the dev server is reached through a reverse proxy instead of
// localhost: the proxy's host names (comma-separated) and its public port for live reload.
const allowedHosts = process.env.DEV_ALLOWED_HOSTS?.split(',')
const hmrClientPort = Number(process.env.DEV_HMR_CLIENT_PORT) || undefined

export default defineConfig({
  plugins: [
    vue(),
    ui({
      ui: { colors: { primary: 'emerald', neutral: 'zinc' } },
    }),
  ],
  server: {
    host: true,
    port: 5173,
    allowedHosts,
    hmr: hmrClientPort ? { clientPort: hmrClientPort } : undefined,
    proxy: {
      '/api': process.env.API_URL ?? 'http://localhost:8000',
    },
  },
})
