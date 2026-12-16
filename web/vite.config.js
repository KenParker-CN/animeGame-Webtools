import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import { viteSingleFile } from 'vite-plugin-singlefile'

// 同一套源码，两种产物：
//   npm run build         -> dist/ 多文件（Vercel / GitHub Pages 用）
//   SINGLE=1 npm run build -> dist/index.html 单文件（离线双击可用）
export default defineConfig({
  base: './',
  plugins: [vue(), tailwindcss(), ...(process.env.SINGLE ? [viteSingleFile()] : [])],
  build: {
    target: 'es2019',
    cssCodeSplit: !process.env.SINGLE,
    assetsInlineLimit: process.env.SINGLE ? 100000000 : 4096
  }
})
