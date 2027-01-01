# HoYo Kit

`animeGame-Webtools` — 崩坏：星穹铁道 / 原神的资料速查与指令生成页面，纯静态、无后端。

## 项目结构

```
index.html                  主站入口（选择游戏）
sr.html                     崩铁入口
gi.html                     原神入口
vercel.json                 Vercel 配置（输出 web/dist，cleanUrls）
push.sh

web/                        源码与构建目录
  index.html                三个 Vite 入口（hub / sr / gi）
  sr.html
  gi.html
  vite.config.js            多入口 + SINGLE 单文件两种构建
  public/                   只给多文件站点用的静态页
  src/
    core/                   两侧共用层
      components/           GameIcon · Icon · RangeField · SelectBox · SiteFooter · TechStack
      useBuild.js           SINGLE / 入口判定与互相跳转
      useCopy.js            指令复制
      useMask.js            图标遮罩
      useRichText.js        游戏富文本（color / 换行）渲染
      useTheme.js           深 / 浅色主题
    games/
      hsr/                  崩铁：HsrApp.vue · components/ · composables/ · data/ · i18n/ · assets/
      gi/                   原神：GiApp.vue · components/ · composables/ · data/
  scripts/                  数据生成脚本（输出到 src/games/*/data/）
    gen_texts.py            通用文本表抽取
    hsr/gen_scenes.py       崩铁场景名录
    gi/gen_*.py             原神各类目（角色 / 武器 / 圣遗物 / 物品 / 怪物 / 任务 / 名称）
```

部署路径：`/` 主站、`/sr` 崩铁、`/gi` 原神。仓库根的 `sr.html` 是崩铁单文件构建产物，可直接离线打开；`web/sr.html` 是对应的源码入口，两者不是同一份东西。

## 数据源

**崩铁**

- 数据表 / TextMap：[Dimbreath · turnbasedgamedata](https://gitlab.com/Dimbreath/turnbasedgamedata)
- 图标与立绘：[Mar-7th · StarRailRes](https://github.com/Mar-7th/StarRailRes)、[Yatta](https://sr.yatta.moe)、[nanoka](https://nanoka.cc)（`static.nanoka.cc/assets/hsr`）

**原神**

- 词条、属性、效果：Yatta（`gi.yatta.moe/api/v2/chs`）、[Dimbreath · animegamedata2](https://gitlab.com/Dimbreath/animegamedata2)（ExcelBinOutput + TextMap）
- 名称：nanoka（`gi.nanoka.cc`，按版本同步，见 `scripts/gi/gen_nanoka_names.py`）
- 图标：Yatta `assets/UI` → enka.network → nanoka 兜底
- 圣遗物特殊副词条：jie65535 · GrasscutterTools 的 `ArtifactSubAttribution`
- 任务：animegamedata2 的 `MainQuestExcelConfigData` / `QuestExcelConfigData` / `QuestCodexExcelConfigData` + `TextMapCHS`

## 版权声明

个人自用项目，非官方作品，与米哈游及其关联方无任何关系。

游戏名称、角色、道具、图标等素材版权归原权利方所有；上游数据表与图标的版权归各自作者所有。本仓库不含游戏本体文件，也不提供破解或绕过付费的能力。

指令语法分别以 LunarCore、Grasscutter（development 分支）为准，不同服务端版本可能存在差异。
