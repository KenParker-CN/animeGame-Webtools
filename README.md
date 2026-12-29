# animeGame-Webtools

崩坏：星穹铁道 / 原神的 GM 指令生成网页。

一个纯前端的游戏 GM 指令生成页面：把常用的管理指令做成可视化的选择器，选角色、挑装备、填参数，直接拿到可以直接粘贴进服务端的指令。

同一套源码构建出一个主站 + 两个二级页：

| 路径 | 入口文件 | 内容 | 服务端 |
| --- | --- | --- | --- |
| `/` | `index.html` | 主站入口（选择游戏） | — |
| `/sr` | `sr.html` | 崩坏：星穹铁道 | LunarCore（Yuuki） |
| `/gi` | `gi.html` | 原神 | Grasscutter · development（Yuuki） |

线上站点：[hoyokit.vercel.app](https://hoyokit.vercel.app)。

两侧共用一套组件与视觉规范，数据表、图标、文案都在本地打包，按需分块加载，首屏不拖大文件。构建产物是纯静态资源，可以丢到 Vercel、GitHub Pages 或任意静态托管，也能打成单文件 HTML 离线双击打开。

## 技术栈

- **Vue 3**（`<script setup>` + Composition API），无 UI 框架，组件与样式自写
- **Vite**：多入口构建（`index.html` / `sr.html` / `gi.html`）+ `SINGLE` 单文件构建分支，产物用 `vite-plugin-singlefile` 内联
- **原生 CSS 变量主题**：深 / 浅色切换，暗色优先，移动端 400px 宽度为第一验收尺寸
- **Python** 数据生成脚本：把上游 Excel 表 / TextMap 转成本地精简 JSON
- **i18n**：崩铁侧支持简中 / 繁中 / English，名称走游戏 TextMap 流式载入并本地缓存
- 无后端、无追踪，所有状态只存在浏览器本地

## 目录结构

```
sr.html             # 线上单文件版（崩铁，构建产物，可离线双击打开）
web/                # Vue 源码（与本仓库根同源）
  src/core/         # 共用组件与工具（图标、复制、主题、SelectBox…）
  src/games/hsr/    # 崩铁侧：面板、数据、i18n
  src/games/gi/     # 原神侧：面板、数据、图标
  scripts/          # 数据生成脚本（hsr/gen_scenes.py、gi/gen_*.py）
  vite.config.js    # 三入口 + SINGLE 单文件构建
```

## 数据来源

- 崩铁：[Dimbreath · turnbasedgamedata](https://gitlab.com/Dimbreath/turnbasedgamedata)、[Mar-7th · StarRailRes](https://github.com/Mar-7th/StarRailRes)，图标 [Yatta](https://sr.yatta.moe)
- 原神：[Dimbreath · animegamedata2](https://gitlab.com/Dimbreath/animegamedata2)、[genshin-db](https://www.npmjs.com/package/genshin-db)，怪物与图标 [Yatta 图鉴](https://gi.yatta.moe)

## 版权声明

个人自用工具，非官方项目，与米哈游及原游戏权利方均无关联。

游戏名称、角色、道具、图标等素材版权归原权利方所有，本仓库仅用于学习与个人便利，不含任何游戏本体文件，也不提供破解或绕过付费的能力。上游数据表与图标版权归各自作者所有。

指令语法分别以 LunarCore、Grasscutter（development 分支）为准，不同服务端版本可能存在差异。

问题反馈 / 交流群：`1044187771`
