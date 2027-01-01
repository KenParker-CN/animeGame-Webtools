import ICO from '../data/itemicons.json'

/* 游戏图标地址（Yatta 优先，StarRailRes 兜底；失败则由组件回退到占位块） */
const Y = 'https://sr.yatta.moe/hsr/assets/UI/'
/* nanoka：Yatta 还没出 4.8 之后的角色 / 光锥图，用它兜底 */
const NK = 'https://static.nanoka.cc/assets/hsr/'
const S = 'https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/icon/'
/* StarRailRes 的 item 图标按「图标名」命名（≠ 道具 id），故走 itemicons.json 映射；
   fastly / cdn 两个 jsDelivr 节点在前，raw 兜底 */
/* 注意：jsDelivr 对该仓库体积超限，只做 301 转发到 raw，并不真正缓存，
   所以国内加速交给 gh-proxy，raw 与 jsDelivr 依次兜底 */
const R = 'https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/'
const SRR = [
  'https://gh-proxy.com/' + R,
  R,
  'https://fastly.jsdelivr.net/gh/Mar-7th/StarRailRes@master/'
]

export function charIcons(id) {
  if (!id) return []
  return [Y + 'avatar/' + id + '.png', S + 'avatar/' + id + '.png', NK + 'avatarshopicon/' + id + '.webp']
}

/* isLC：0=光锥，其余为普通道具（Yatta 的 item/ 路径已 404，改为 StarRailRes 映射优先） */
export function itemIcons(id, typeIdx) {
  if (!id) return []
  const out = []
  const rel = ICO[String(id)]
  if (typeIdx === 0) {
    /* 光锥：nanoka 覆盖 179/179 且体积更小（平均 64KB），放首位 */
    out.push(NK + 'lightconemediumicon/' + id + '.webp')
    if (rel) for (const b of SRR) out.push(b + rel)
    out.push(Y + 'equipment/medium/' + id + '.png')
    return out
  }
  if (rel) for (const b of SRR) out.push(b + rel)
  out.push(Y + 'item/' + id + '.png')
  return out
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

/* ---------- 元素 / 命途图标（本地资产，随包内联） ---------- */
const LOCAL = import.meta.glob('../assets/icons/*.webp', { eager: true, query: '?url', import: 'default' })
const pick = (n) => LOCAL['../assets/icons/' + n + '.webp'] || ''

const ELEM_FILE = {
  物理: 'Physical', 火: 'Fire', 冰: 'Ice', 雷: 'Thunder',
  风: 'Wind', 量子: 'Quantum', 虚数: 'Imaginary'
}
const PATH_FILE = {
  毁灭: 'Destruction', 巡猎: 'Hunt', 智识: 'Erudition', 同谐: 'Harmony', 虚无: 'Nihility',
  存护: 'Preservation', 丰饶: 'Abundance', 记忆: 'Remembrance', 欢愉: 'Elation', 终末: 'Finality', 终焉: 'Finality'
}

/* 星级：游戏内的金色星芒贴图（StarRailRes / icon/deco/Star{n}.png），按颗数切换 */
export function starIcon(n) {
  const k = Math.max(0, Math.min(5, Math.round(Number(n) || 0)))
  return k ? pick('star' + k) : ''
}

export function elemIcon(zh) {
  const f = ELEM_FILE[zh]
  return f ? pick('element_' + f) : ''
}

/* 命途原图是纯白线条，用作 mask 由 currentColor 着色 */
export function pathIcon(zh) {
  const f = PATH_FILE[zh]
  return f ? pick('path_' + f) : ''
}

/* 遗器词条图标：取自 StarRailRes icon/property */
const PROP_FILE = {
  生命值: 'IconMaxHP', '生命值%': 'IconMaxHP',
  攻击力: 'IconAttack', '攻击力%': 'IconAttack',
  防御力: 'IconDefence', '防御力%': 'IconDefence',
  速度: 'IconSpeed',
  暴击率: 'IconCriticalChance',
  暴击伤害: 'IconCriticalDamage',
  效果命中: 'IconStatusProbability',
  效果抵抗: 'IconStatusResistance',
  击破特攻: 'IconBreakUp',
  治疗量加成: 'IconHealRatio',
  能量恢复效率: 'IconEnergyRecovery',
  能量上限: 'IconEnergyLimit',
  物理属性伤害提高: 'IconPhysicalAddedRatio',
  火属性伤害提高: 'IconFireAddedRatio',
  冰属性伤害提高: 'IconIceAddedRatio',
  雷属性伤害提高: 'IconThunderAddedRatio',
  风属性伤害提高: 'IconWindAddedRatio',
  量子属性伤害提高: 'IconQuantumAddedRatio',
  虚数属性伤害提高: 'IconImaginaryAddedRatio'
}
export function propIcon(zh) {
  const f = PROP_FILE[zh]
  return f ? pick('prop_' + f) : ''
}

export { maskStyle } from '../../../core/useMask'

/* 角色半身立绘：nanoka 优先（4.8 之后的新角色也有图，webp 更轻），StarRailRes 兜底 */
const SR = 'https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/image/character_preview/'
export function charPortraits(id) {
  return id ? [NK + 'avatarshopicon/' + id + '.webp', SR + id + '.png'] : []
}
export function charPortrait(id) {
  return charPortraits(id)[0] || ''
}
