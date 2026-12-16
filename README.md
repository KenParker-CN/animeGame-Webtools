# LunarCore GM 指令生成器

面向 LunarCore 系服务端的 GM 指令生成网页工具（单文件静态页面）。

- 指令集：**LunarCore · Yuuki**
- 纯静态、无需后端，`index.html` 一个文件就是全部
- 适配 Vercel / GitHub Pages / 任意静态托管

## 功能

| 页签 | 能做什么 |
| --- | --- |
| 角色 | `/avatar` 属性（等级 / 命座 / 行迹）、`/lineup` 组队 |
| 物品 | `/give` 物品与数量 |
| 遗器 | 主副词条、强化等级、`/relic` 指令生成 |
| 功能 | 常用指令、世界等级、关卡解锁、晋升等级 |
| 怪物 | `/spawn` 生成怪（场景怪 / 战斗怪 / 物件 + 关卡 + 血量 / 数量 / 半径） |
| 货币战争 | 金币、天赋、关卡、等级相关指令 |

怪物面板要点：

```
/spawn <主ID> [s关卡 lv等级 hp血量 x数量 r半径] [战斗模板ID]
```

- 主 ID 三选一：NpcMonster（场景怪）/ Prop（物件）/ Monster（战斗怪），必填
- `s` 是**关卡 StageID**，不是场景；只能跟在主 ID 后面
- 只填战斗怪时，会自动把战斗怪 ID 复用为场景实体 ID，并标注「自动 / 手动」
- 关卡支持分类筛选与名称搜索

## 数据来源

- 数据表、文本映射：[Dimbreath · 数据仓库](https://gitlab.com/Dimbreath/turnbasedgamedata)、[Mar-7th · 数据仓库](https://github.com/Mar-7th/StarRailRes)
- 图标素材：[Yatta](https://sr.yatta.moe)，备用 [gacha.gg](https://www.gacha.gg)
- 名称显示统一走 TextMap：首次打开会从数据仓库流式读取 `TextMapCHS.json`（约 52 MB），只保留用到的名称并缓存在本地，之后不再下载
- 支持 简体中文 / 繁體中文 / English 三种语言包，在「名称映射（TextMap）」里一键切换：**界面文案 + 全站名称**（角色 / 物品 / 遗器 / 怪物 / 关卡）一起切换，选择会记在本地
- 也可以手动导入本地的 `TextMapCHS.json` / `TextMapCHT.json` / `TextMapEN.json`；没命中或不想下载时回退页面内置的简体中文名

## 新版（Vue + Vite，迁移中）

仓库根目录的 `index.html` 是当前线上可用的**单文件版**，保持不动。

`web/` 是正在迁移的新架构：Vue 3 + Vite + Tailwind，构建产物同样支持打成单文件，离线双击可用。

```
cd web
npm install
npm run build            # 多文件产物 dist/（Vercel / Pages 用）
SINGLE=1 npm run build   # 单文件产物 dist/index.html
```

进度：六个面板（角色 / 物品 / 遗器 / 功能 / 怪物 / 货币战争）已全部迁移完成，界面简中·繁中·英文三语，名称统一走 TextMap（可从 Dimbreath 仓库流式拉取并按语言切换）。

面板按需加载：首屏只带角色数据，物品 / 遗器 / 怪物 / 关卡数据跟着各自面板分块加载。`public/legacy.html` 是迁移前的单文件版，部署后可通过 `/legacy.html` 访问。

## 部署

Vercel：

1. 把本仓库推到 GitHub
2. Vercel → New Project → 导入该仓库
3. Framework Preset 选 `Other`，Build Command 留空，Output Directory 填 `./`
4. Deploy，拿到 `xxx.vercel.app`

`vercel.json` 里已经配好基础缓存与安全头，不需要额外改。

GitHub Pages：仓库 Settings → Pages → 选 `main` 分支根目录即可。

## 说明

个人自用工具，非官方，与原游戏及权利方均无关；数据与图标版权归各自原作者所有。
指令语法以 LunarCore · Yuuki 分支为准，不同服务端版本可能存在差异，先用小参数试。

问题反馈 / 交流群：`1044187771`
