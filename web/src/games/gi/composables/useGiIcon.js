/* 原神图标：优先 gi.yatta.moe 的 UI 资源（enka 近期频繁 403），enka 兜底 */
const YATTA = 'https://gi.yatta.moe/assets/UI/'
const ENKA = 'https://enka.network/ui/'

export function cands(icon) {
  if (!icon) return []
  return [YATTA + icon + '.png', ENKA + icon + '.png']
}

export function itemIcon(icon) {
  return cands(icon)
}

export function weaponIcon(icon) {
  return cands(icon)
}

export function avatarIcon(icon) {
  return cands(icon)
}

/* 元素图标：UI_Buff_Element_*（圆形元素符号） */
const ELEM_EN = { 火: 'Fire', 水: 'Water', 风: 'Wind', 雷: 'Electric', 草: 'Grass', 冰: 'Ice', 岩: 'Rock' }
export function elemIcon(zh) {
  const e = ELEM_EN[zh]
  // 用 guidebook/elements 那套线稿（UI_MessageIcon_*），配合 mask 染色更清晰；
  // 旧的 UI_Buff_Element_* 自带光晕，浅底上会发虚
  return e ? ['https://gi.yatta.moe/assets/UI/other/UI_MessageIcon_' + e + '.png'] : []
}

/* 地区徽记：/assets/UI/chapter/UI_ChapterIcon_*（章节/旅行日志里的国家 logo） */
const REGION_EN = {
  蒙德: 'Mengde', 璃月: 'Liyue', 稻妻: 'Inazuma', 须弥: 'Sumeru',
  枫丹: 'Fontaine', 纳塔: 'Natlan', 至冬: 'Snezhnaya', 挪德卡莱: 'NodKrai'
}
export function regionIcon(zh) {
  const r = REGION_EN[zh]
  return r ? ['https://gi.yatta.moe/assets/UI/chapter/UI_ChapterIcon_' + r + '.png'] : []
}

/* 圣遗物套装图标：yatta 的 assets/UI 里没有 UI_RelicIcon_*，用 enka */
export function relicIcon(icon) {
  return icon ? ['https://enka.network/ui/' + icon + '.png'] : []
}

/* 怪物图标：yatta assets/UI/monster/UI_MonsterIcon_* */
export function monsterIcon(icon) {
  return icon ? ['https://gi.yatta.moe/assets/UI/monster/' + icon + '.png'] : []
}
