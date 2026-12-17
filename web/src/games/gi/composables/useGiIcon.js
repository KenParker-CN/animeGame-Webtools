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
