/* 社区别名 / 黑话（StarRailRes index_new/cn/nickname.json）
 * 仅用于搜索命中与详情里的「又名」展示，不改写正式名 */
import NICK from '../data/nicknames.json'

const KIND = { char: 'characters', lc: 'light_cones', relic: 'relic_sets' }

export function aliases(kind, id) {
  const g = NICK[KIND[kind]]
  return (g && g[String(id)]) || []
}

export function aliasText(kind, id) {
  return aliases(kind, id).join('、')
}

/** 详情里展示用：太长只留前 n 个，避免一行铺满 */
export function aliasShort(kind, id, n = 5) {
  const a = aliases(kind, id)
  if (a.length <= n) return a.join('、')
  return a.slice(0, n).join('、') + ' …'
}

/** 关键词是否命中别名（key 已小写） */
export function aliasHit(kind, id, key) {
  if (!key) return false
  const a = aliases(kind, id)
  for (const s of a) if (s.toLowerCase().includes(key)) return true
  return false
}
