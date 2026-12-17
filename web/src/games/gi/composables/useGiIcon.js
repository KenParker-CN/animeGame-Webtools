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
  return e ? cands('UI_Buff_Element_' + e) : []
}
