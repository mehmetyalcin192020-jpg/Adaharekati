import { defineConfig } from 'vite';
// Yazı tipleri CSS'in içine gömülür: yalnızca data: yazı tipine izin veren sayfalarda da görünsün
// base './' : çıktı herhangi bir alt klasörden ya da statik sunucudan açılabilsin
export default defineConfig({ base: './', build: { target: 'es2022', chunkSizeWarningLimit: 1200, assetsInlineLimit: f => f.endsWith('.woff2') } });
