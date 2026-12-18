import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import { viteSingleFile } from 'vite-plugin-singlefile'

// 同一套源码，两种产物：
//   npm run build          -> dist/ 多文件（Vercel / GitHub Pages 用），两个入口：崩铁 index.html、原神 gi.html
//   SINGLE=1 npm run build -> dist/index.html 单文件（豆包 app / 离线双击），只含崩铁
export default defineConfig(() => {
  const single = !!process.env.SINGLE
  const giSingle = single && process.env.ENTRY === 'gi'   // SINGLE=1 ENTRY=gi -> 单文件 gi.html
  return {
    base: './',
    plugins: [vue(), tailwindcss(), ...(single ? [viteSingleFile()] : [])],
    define: {
      __SINGLE__: JSON.stringify(single),
      // 构建时间戳：页脚显示，方便确认浏览器加载的是不是最新版本
      __BUILD__: JSON.stringify(new Date(Date.now() + 8 * 3600e3).toISOString().slice(5, 16).replace('T', ' '))
    },
    build: {
      target: 'es2019',
      cssCodeSplit: !single,
      assetsInlineLimit: single ? 100000000 : 4096,
      rollupOptions: {
        input: single ? (giSingle ? { gi: 'gi.html' } : { main: 'index.html' }) : { main: 'index.html', gi: 'gi.html' }
      }
    }
  }
})
