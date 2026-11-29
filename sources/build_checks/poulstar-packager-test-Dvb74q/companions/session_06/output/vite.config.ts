import { defineConfig } from 'vite';
const apiPort = process.env.API_PORT || '3001';
export default defineConfig({
 server: { host: '127.0.0.1', port: Number(process.env.WEB_PORT || 5173), strictPort: true, proxy: { '/api': 'http://127.0.0.1:' + apiPort } }
});
