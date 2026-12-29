import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import { viteSingleFile } from 'vite-plugin-singlefile'

// 同一套源码，两种产物：
//   npm run build                  -> dist/ 多文件（Vercel / GitHub Pages 用），三个入口：
//                                     index.html 主站入口、sr.html 崩铁、gi.html 原神
//   SINGLE=1 npm run build          -> dist/sr.html 单文件（豆包 app / 离线双击），崩铁
//   SINGLE=1 ENTRY=gi npm run build -> dist/gi.html 单文件，原神
export default defineConfig(() => {
  const single = !!process.env.SINGLE
  const giSingle = single && process.env.ENTRY === 'gi'   // SINGLE=1 ENTRY=gi -> 单文件 gi.html
  return {
    base: './',
    // 单文件构建不带上 public/（legacy 页只给多文件站点用，避免发布包里多一个孤儿引用）
    publicDir: single ? false : 'public',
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
        input: single
          ? (giSingle ? { gi: 'gi.html' } : { sr: 'sr.html' })
          : { hub: 'index.html', sr: 'sr.html', gi: 'gi.html' }
      }
    }
  }
})
