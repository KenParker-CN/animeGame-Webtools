/* 游戏图标地址（Yatta 优先，StarRailRes 兜底；失败则由组件回退到占位块） */
const Y = 'https://sr.yatta.moe/hsr/assets/UI/'
const S = 'https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/icon/'

export function charIcons(id) {
  if (!id) return []
  return [Y + 'avatar/' + id + '.png', S + 'avatar/' + id + '.png']
}

/* isLC：0=光锥，其余为普通道具 */
export function itemIcons(id, typeIdx) {
  if (!id) return []
  if (typeIdx === 0) return [Y + 'equipment/medium/' + id + '.png', S + 'light_cone/' + id + '.png']
  return [Y + 'item/' + id + '.png', S + 'item/' + id + '.png']
}

const RELIC_P = { 头: 1, 手: 2, 躯干: 3, 脚: 4, 位面球: 5, 连结绳: 6 }

/* setIconId 是套装图标编号（不是遗器 id） */
export function relicIcons(setIconId, slot) {
  const p = RELIC_P[slot]
  if (!p || !setIconId) return []
  return [Y + 'relic/IconRelic_' + setIconId + '_' + p + '.png']
}

/* 怪物图标：gacha.gg 用「怪物模板 id」命名（注意拼写是 mostericon） */
const G = 'https://www.gacha.gg/img/honkai-star-rail/dm/monster/'

export function monsterIcons(tplId, id) {
  const out = []
  if (tplId) out.push(G + 'mostericon-monster_' + tplId + '.webp')
  if (id && String(id) !== String(tplId)) out.push(G + 'mostericon-monster_' + id + '.webp')
  return out
}
