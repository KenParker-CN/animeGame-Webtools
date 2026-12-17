import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import { viteSingleFile } from 'vite-plugin-singlefile'

// 同一套源码，两种产物：
//   npm run build          -> dist/ 多文件（Vercel / GitHub Pages 用），两个入口：崩铁 index.html、原神 gi.html
//   SINGLE=1 npm run build -> dist/index.html 单文件（豆包 app / 离线双击），只含崩铁
export default defineConfig(() => {
  const single = !!process.env.SINGLE
  return {
    base: './',
    plugins: [vue(), tailwindcss(), ...(single ? [viteSingleFile()] : [])],
    define: {
      __SINGLE__: JSON.stringify(single)
    },
    build: {
      target: 'es2019',
      cssCodeSplit: !single,
      assetsInlineLimit: single ? 100000000 : 4096,
      rollupOptions: {
        input: single ? { main: 'index.html' } : { main: 'index.html', gi: 'gi.html' }
      }
    }
  }
})
