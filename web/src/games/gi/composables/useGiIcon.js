/* 原神图标：enka.network 的 UI 资源（文件名即游戏内 icon 字段） */
const UI = 'https://enka.network/ui/'

export function cands(icon) {
  return icon ? [UI + icon + '.png'] : []
}

export function itemIcon(icon) {
  return cands(icon)
}
