# LunarCore GM 指令生成器

《崩坏：星穹铁道》私服 GM 指令生成器（网页版，单文件静态页面）。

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
- 关卡支持分类筛选（主线 / 凝滞虚影 / 历战 / 混沌 / 模拟宇宙 / 活动 / 其他）与名称搜索

## 数据来源

- 游戏数据表、TextMap：[Dimbreath · turnbasedgamedata](https://gitlab.com/Dimbreath/turnbasedgamedata)、[Mar-7th · StarRailRes](https://github.com/Mar-7th/StarRailRes)
- 角色 / 道具 / 遗器图标：[Yatta](https://sr.yatta.moe)，备用 [gacha.gg](https://www.gacha.gg)
- 关卡名称可导入 `TextMapCHS.json` 后自动匹配，不导入则只显示 ID

## 部署到 Vercel

1. 把本仓库推到 GitHub
2. Vercel → New Project → 导入该仓库
3. Framework Preset 选 `Other`，Build Command 留空，Output Directory 填 `./`
4. Deploy，拿到 `xxx.vercel.app`

`vercel.json` 里已经配好基础缓存与安全头，不需要额外改。

## 说明

非官方工具，与米哈游 / HoYoverse 无关，游戏素材版权归原权利人所有。
指令语法以 LunarCore · Yuuki 分支为准，不同服务器版本可能存在差异，先用小参数试。

QQ 群：1044187771
