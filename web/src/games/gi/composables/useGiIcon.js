/* 原神图标：优先 gi.yatta.moe 的 UI 资源（enka 近期频繁 403），enka 兜底，nanoka 补新素材
   nanoka 的资源名与游戏内 icon 字段一一对应，路径固定为 assets/gi/<icon>.webp */
const YATTA = 'https://gi.yatta.moe/assets/UI/'
const ENKA = 'https://enka.network/ui/'
const NK = 'https://static.nanoka.cc/assets/gi/'

export function cands(icon) {
  // 非 UI_ 开头的是占位名（Sword_Template、带 {0} 的模板名），任何源都没有图，直接走首字回退
  if (!icon || !/^UI_/.test(icon)) return []
  return [YATTA + icon + '.png', ENKA + icon + '.png', NK + icon + '.webp']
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

/* 武器类型图标：nanoka 直接提供 WEAPON_* 枚举同名的分类图标（不是具体武器图）
   「特殊」在游戏里没有正式类型（CROSSBOW 是 TPS 玩法残留，无类型图），用步枪武器图代替 */
const WEAPON_TYPE_ICON = {
  单手剑: 'WEAPON_SWORD_ONE_HAND',
  双手剑: 'WEAPON_CLAYMORE',
  长柄武器: 'WEAPON_POLE',
  弓: 'WEAPON_BOW',
  法器: 'WEAPON_CATALYST'
}
export function weaponTypeIcon(zh) {
  if (zh === '特殊') return cands('UI_EquipIcon_AssaultRifle_Glacia')
  const i = WEAPON_TYPE_ICON[zh]
  return i ? [NK + i + '.webp'] : []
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

/* 圣遗物套装图标：yatta 的 assets/UI 里没有 UI_RelicIcon_*，用 enka，nanoka 兜底 */
export function relicIcon(icon) {
  if (!icon || !/^UI_/.test(icon)) return []
  return [ENKA + icon + '.png', NK + icon + '.webp']
}

/* 怪物图标：yatta assets/UI/monster/UI_MonsterIcon_*，nanoka 兜底 */
export function monsterIcon(icon) {
  if (!icon || !/^UI_/.test(icon)) return []
  return [YATTA + 'monster/' + icon + '.png', NK + icon + '.webp']
}
