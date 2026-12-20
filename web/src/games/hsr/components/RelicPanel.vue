<script setup>
import { ref, computed, watch , inject} from 'vue'
import data from '../data/relics.json'
import relicsets from '../data/relicsets.json'
import relicstory from '../data/relicstory.json'
import subaffix from '../data/subaffix.json'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'
import { tm } from '../composables/useTextMap'
import { aliasHit, aliasShort, aliasText } from '../composables/useAlias'
import { relicIcons, propIcon, maskStyle } from '../composables/useIcon'
import Stars from './Stars.vue'
import SelectBox from '../../../core/components/SelectBox.vue'
import GameIcon from '../../../core/components/GameIcon.vue'

const { t } = useI18n()
const { copy, done } = useCopy()

const SLOTS = ['头', '手', '躯干', '脚', '位面球', '连结绳']

const q = inject('getSearch') // 搜索框在 GetPanel 里统一渲染
const rarity = ref(5)
/* 外圈 = 隧洞遗器（头手躯干脚），内圈 = 位面饰品（位面球连结绳） */
const ring = ref('全部')
const rightCol = ref(null)

/* 先选套装、再选部位；picked 由二者推导 */
const pickedSet = ref(null)
const pickedSlot = ref('')
const override = ref(null)   // 手填 ID 的自定义遗器
const picked = computed(() => {
  if (override.value) return override.value
  const st = pickedSet.value
  if (!st || !pickedSlot.value) return null
  const cell = st.slots[pickedSlot.value]
  if (!cell) return null
  if (rarity.value && cell.byRar[rarity.value]) return cell.byRar[rarity.value]
  return cell.best
})
/* 当前套装里真实存在的星级（降序），用于右侧星级选择 */
const setRarities = computed(() => {
  const st = pickedSet.value
  if (!st) return []
  const set = new Set()
  Object.values(st.slots).forEach(c => Object.keys(c.byRar).forEach(k => set.add(Number(k))))
  return [...set].sort((a, b) => b - a)
})

const setSlots = computed(() => {
  const st = pickedSet.value
  if (!st) return []
  return SLOTS.filter(x => st.slots[x])
})

const lv = ref(15)
const mainId = ref(0)
const subs = ref([])
/* 套装 2 / 4 件效果，来自 RelicSetSkillConfig + TextMap */
const setBonus = computed(() => (picked.value && relicsets[String(picked.value[2])]?.b) || [])

/* 遗器故事：RelicDataInfo 的 BGStoryTitle / BGStoryContent，按 套装ID_部位 索引 */
const SLOT_EN = { 头: 'HEAD', 手: 'HAND', 躯干: 'BODY', 脚: 'FOOT', 位面球: 'NECK', 连结绳: 'OBJECT' }
const story = computed(() => {
  const p = picked.value
  if (!p) return null
  return relicstory[p[2] + '_' + (SLOT_EN[p[5]] || '')] || null
})
const storyOpen = ref(false)
watch(picked, () => { storyOpen.value = false })
/* 遗器可以只有 1–4 条副词条，默认 4 条 */
const subCount = ref(4)
/* lv15 遗器可加 -maxsteps：服务端把每条副词条档位推到当前星级上限 */
const maxSteps = ref(true)
const DEFAULT_SUBS = [8, 9, 5, 7]
/* 档位快捷值：游戏默认最高档 2、18、44、int32 顶 */
const STEP_PRESETS = [
  { label: '0', v: 0 },
  { label: '1', v: 1 },
  { label: '2', v: 2 },
  { label: '18', v: 18 },
  { label: '44', v: 44 },
  { label: '离谱', v: 2147483647 }
]

function setSubCount(n) {
  subCount.value = n
  const pool = subPool.value
  subs.value.forEach((s, i) => {
    if (i < n && !s.id) {
      const d = DEFAULT_SUBS[i]
      s.id = pool.some(o => o[0] === d) ? d : (pool[0] ? pool[0][0] : 0)
    }
    if (i >= n) s.id = 0
  })
}

function fmt(v, isPct) {
  if (isPct) return (v * 100).toFixed(2) + '%'
  return String(Math.round(v * 100) / 100)
}

const sets = computed(() => {
  const map = new Map()
  for (const r of data.relics) {
    let st = map.get(r[2])
    if (!st) {
      st = { sid: r[2], name: r[3], hash: r[9], rarity: r[4], slots: {}, rows: [], planar: false }
      map.set(r[2], st)
    }
    st.rarity = Math.max(st.rarity, r[4])
    st.rows.push(r)
    if (r[5] === '位面球' || r[5] === '连结绳') st.planar = true
    const cell = st.slots[r[5]] || (st.slots[r[5]] = { best: r, byRar: {} })
    cell.byRar[r[4]] = r
    if (r[4] > cell.best[4]) cell.best = r
  }
  return [...map.values()]
})

const list = computed(() => {
  const key = q.value.trim().toLowerCase()
  const rows = sets.value.filter(st => {
    if (ring.value === '外圈' && st.planar) return false
    if (ring.value === '内圈' && !st.planar) return false
    if (!key) return true
    if (String(st.sid).includes(key)) return true
    if (tm(String(st.hash), st.name).toLowerCase().includes(key) || st.name.toLowerCase().includes(key)) return true
    if (aliasHit('relic', st.sid, key)) return true
    /* 也可以直接搜某一件遗器的名字，命中后点进去会落到对应部位 */
    return st.rows.some(r => tm(r[8], r[1]).toLowerCase().includes(key) || r[1].toLowerCase().includes(key))
  })
  rows.sort((a, b) => a.sid - b.sid)
  return rows.slice(0, 300)
})

const idHint = computed(() => {
  const key = q.value.trim()
  return !list.value.length && /^\d{5,6}$/.test(key) ? key : ''
})

const isFixed = computed(() => picked.value && (picked.value[5] === '头' || picked.value[5] === '手'))
const mains = computed(() => (picked.value ? data.main[String(picked.value[6])] || [] : []))
const subOptions = computed(() => [
  { value: 0, label: `— ${t('空')} —` },
  ...subPool.value.map(o => ({
    value: o[0],
    label: `${o[0]} · ${t(o[1])}${o[3] ? ` (${fmt(o[3], o[2])})` : ''}`,
    icon: propIcon(o[1])
  }))
])

const subPool = computed(() =>
  picked.value ? data.sub[String(picked.value[7])] || data.sub['5'] || [] : []
)

const rarKey = computed(() => String(picked.value ? picked.value[4] : 5))
function subPack() { return subaffix[rarKey.value] || subaffix['5'] }
function stepVal(id, k) {
  const p = subPack()
  const b = p.base[id - 1], st = p.step[id - 1]
  if (b == null || st == null) return null
  return b + st * k
}
/* 任意档位都能算：正常档位是 1..n，超过就往公式外推 */
function onStep(s, e) {
  const el = e.target
  // 实测档位按 int32 存：2147483647 正常，再 +1 溢出成负数，那条词条就废了
  let raw = String(el.value).split(/[.,，。]/)[0].replace(/[^\d]/g, '').slice(0, 10)
  if (raw !== '' && Number(raw) > 2147483647) raw = '2147483647'
  if (el.value !== raw) el.value = raw
  s.step = raw === '' ? null : Number(raw)
}
function stepText(s, v) {
  const meta = subPool.value.find(o => o[0] === s.id)
  const val = stepVal(s.id, v)
  if (!meta || val == null) return String(v)
  return `${v} · ${fmt(val, meta[2])}${v > subPack().n ? '*' : ''}`
}

function stepLabel(s) {
  const meta = subPool.value.find(o => o[0] === s.id)
  if (!meta) return ''
  if (lvLocked.value) return t('等级≥3 不可设')
  const k = s.step
  if (k == null) return t('服务端默认')
  const v = stepVal(s.id, k)
  if (v == null) return ''
  return fmt(v, meta[2]) + (k > subPack().n ? '*' : '')
}

/* 单条副词条的估算合计：每次强化都取当前档位 */
function subSum(s) {
  const meta = subPool.value.find(o => o[0] === s.id)
  if (!meta) return null
  const step = s.step ?? subPack().n ?? 1
  const unit = stepVal(s.id, step)
  if (unit == null) return null
  const cnt = clampCnt(s.cnt)
  return { unit, cnt, total: unit * cnt, isPct: meta[2], step }
}

const fixedInfo = computed(() => {
  const r = picked.value
  if (!r) return null
  const ms = data.main[String(r[6])] || []
  if (!ms.length) return { name: '', val: '' }
  return { name: ms[0][1], val: ms[0][3] ? fmt(ms[0][3] * 6.25, ms[0][2]) : '' }
})

function pickSet(st) {
  override.value = null
  pickedSet.value = st
  rarity.value = 0
  /* 搜索词命中某一件遗器时，直接落到它所在的部位 */
  const key = q.value.trim().toLowerCase()
  const hit = key && st.rows.find(r => tm(r[8], r[1]).toLowerCase().includes(key) || r[1].toLowerCase().includes(key))
  pickedSlot.value = (hit && hit[5]) || SLOTS.find(x => st.slots[x]) || ''
  if (window.innerWidth < 768) rightCol.value && rightCol.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function pickSlot(name) {
  pickedSlot.value = name
}

function useId() {
  const id = parseInt(idHint.value, 10)
  pickedSet.value = null
  pickedSlot.value = ''
  override.value = [id, '自定义遗器 ' + id, 0, '', 5, '躯干', 53, 5]
}

/* 换遗器/换部位时重置主词条与副词条 */
watch(picked, r => {
  if (!r) return
  const ms = data.main[String(r[6])] || []
  mainId.value = ms.length ? ms[0][0] : 0
  const pool = data.sub[String(r[7])] || data.sub['5'] || []
  const topStep = (subaffix[String(r[4])] || subaffix['5']).n || 3
  subs.value = DEFAULT_SUBS.map((id, i) => ({
    id: i < subCount.value && pool.some(x => x[0] === id) ? id : 0,
    cnt: 1,
    step: topStep
  }))
})

/* 服务端限制：lv ≥ 3 时不能带档位，此时档位整体置灰、指令只出两段式 */
const hasStep = computed(() => subs.value.slice(0, subCount.value).some(s => s.id && s.step != null))
const lvLocked = computed(() => Number(lv.value) >= 3)

const cmd = computed(() => {
  const r = picked.value
  if (!r) return ''
  const parts = ['/give ' + r[0]]
  if (!isFixed.value && mainId.value) parts.push('s' + mainId.value)
  subs.value.forEach(s => {
    if (!s.id) return
    const cnt = clampCnt(s.cnt)
    parts.push(s.step != null && !lvLocked.value ? `${s.id}:${cnt}:${s.step}` : `${s.id}:${cnt}`)
  })
  parts.push('lv' + lv.value)
  if (Number(lv.value) >= 15 && maxSteps.value) parts.push('-maxsteps')
  return parts.join(' ')
})

const meta = computed(() => {
  const n = subs.value.filter(s => s.id).length
  const total = subs.value.reduce((a, s) => a + (s.id ? clampCnt(s.cnt) : 0), 0)
  return { n, total, ideal: picked.value && picked.value[4] === 5 ? 9 : null }
})

const warns = computed(() => {
  const out = []
  if (meta.value.n && meta.value.total > 9) out.push(t('合计超过 9：5★ 满级正常最多 9（4 初始 + 5 次强化）'))
  return out
})

function clampCnt(v) {
  return Math.max(1, Math.min(6, Math.round(Number(v) || 1)))
}
/* 只允许整数：小数点后的内容直接丢掉，非法字符一律清掉 */
function onCnt(s, e) {
  const el = e.target
  const raw = String(el.value).split(/[.,，。]/)[0].replace(/[^\d]/g, '').slice(0, 1)
  const n = raw === '' ? '' : Math.min(6, Number(raw))
  const shown = n === '' ? '' : String(n)
  if (el.value !== shown) el.value = shown
  s.cnt = n
}

function bump(i, d) {
  const s = subs.value[i]
  s.cnt = clampCnt((Number(s.cnt) || 1) + d)
}
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0">
    <div class="grid gap-3.5 md:min-h-0 md:flex-1 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <!-- 左：选择遗器 -->
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 选择套装') }}</h2>
      <div class="mb-2 flex flex-wrap gap-1.5">
        <button v-for="r in ['全部', '外圈', '内圈']" :key="r" class="chip"
                :class="{ on: ring === r }" @click="ring = r">{{ t(r) }}</button>
      </div>
      <div class="mt-2.5 max-h-[38vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="st in list" :key="st.sid"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="pickedSet && pickedSet.sid === st.sid
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pickSet(st)">
          <span class="flex w-12 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="relicIcons(st.sid, (Object.keys(st.slots)[0] || '头'))" :size="36">
              <span class="text-[11px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('套') }}</span>
            </GameIcon>
            <Stars :n="st.rarity" :size="9" :gap="0.5" class="mt-0.5" />
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ tm(String(st.hash), st.name) }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              {{ Object.keys(st.slots).length }}{{ t('件') }} · {{ st.sid }}
            </em>
          </span>
        </button>

        <div v-if="!list.length" class="py-5 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配的套装') }}
        </div>
        <button v-if="idHint" class="btn-soft mt-1 w-full" @click="useId">
          {{ t('直接使用 ID') }} {{ idHint }}
        </button>
      </div>
    </section>

    <!-- 右：词条与指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 配置词条') }}</h2>

        <div v-if="setRarities.length" class="mb-2.5 flex flex-wrap items-center gap-1.5">
          <span class="mr-0.5 text-[11px]" :style="{ color: 'var(--dim)' }">{{ t('星级') }}</span>
          <button class="chip !h-6 !px-2 text-[11px]" :class="{ on: rarity === 0 }" @click="rarity = 0">{{ t('最高') }}</button>
          <button v-for="r in setRarities" :key="r" class="chip !h-6 !px-2 text-[11px]"
                  :class="{ on: rarity === r }" @click="rarity = r">{{ r }}★</button>
        </div>
        <div v-if="setSlots.length" class="mb-2 flex flex-wrap items-center gap-1.5">
          <span class="mr-0.5 text-[11px]" :style="{ color: 'var(--dim)' }">{{ t('部位') }}</span>
          <button v-for="x in setSlots" :key="x" class="chip !h-6 !px-2 text-[11px]"
                  :class="{ on: pickedSlot === x }" @click="pickSlot(x)">{{ t(x) }}</button>
        </div>

        <div v-if="!picked" class="py-2 text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('← 先在左侧选一个套装') }}
        </div>

        <template v-else>
          <div class="mb-2.5 flex items-center gap-2.5">
            <span class="flex flex-none flex-col items-center gap-0.5">
              <GameIcon :cands="relicIcons(picked[2], picked[5])" :size="60"></GameIcon>
              <Stars :n="picked[4]" :size="12" :gap="1" />
            </span>
            <div class="flex min-w-0 flex-wrap items-center gap-2">
            <b class="text-[15px]">{{ tm(picked[8], picked[1]) }}</b>
            <span class="rounded-md px-1.5 py-0.5 text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">{{ t(picked[5]) }}</span>
            <span class="text-[11px]" :style="{ color: 'var(--acc2)' }">{{ picked[0] }}</span>
            <span v-if="picked[3]" class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ tm(picked[9], picked[3]) }}</span>
            <span v-if="aliasText('relic', picked[2])" class="text-[11px]" :style="{ color: 'var(--dim)' }" :title="aliasText('relic', picked[2])">· {{ aliasShort('relic', picked[2]) }}</span>
            </div>
          </div>

          <div v-if="setBonus.length" class="mb-2.5 rounded-[10px] border px-2.5 py-2 text-[12px] leading-relaxed"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
            <div class="mb-1 text-[11px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('套装效果') }}</div>
            <div v-for="b in setBonus" :key="b[0]" class="mb-0.5 flex gap-1.5 last:mb-0">
              <span class="shrink-0 font-medium" :style="{ color: 'var(--acc)' }">{{ b[0] }}{{ t('件') }}</span>
              <span>{{ b[1] }}</span>
            </div>
          </div>

          <div v-if="story" class="mb-2.5 rounded-[10px] border px-2.5 py-2 text-[12px] leading-relaxed"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
            <div class="mb-1 flex items-center justify-between gap-2">
              <div class="text-[11px] font-medium" :style="{ color: 'var(--dim)' }">
                {{ t('遗器故事') }}<template v-if="story[0]"> · {{ story[0] }}</template>
              </div>
              <button class="text-[11px] hover:underline" :style="{ color: 'var(--acc)' }" @click="storyOpen = !storyOpen">
                {{ storyOpen ? t('收起') : t('展开') }}
              </button>
            </div>
            <div v-if="story[1]" class="mb-1.5 text-[11.5px] italic" :style="{ color: 'var(--dim)' }">{{ story[1] }}</div>
            <div :class="storyOpen ? '' : 'line-clamp-3'" style="white-space: pre-line">{{ story[3] }}</div>
          </div>

          <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('等级') }}</div>
          <div class="flex flex-wrap items-center gap-1.5">
            <label class="flex items-center gap-1.5 text-[12px]">
              <span>lv</span>
              <input v-model.number="lv" type="number" min="0" max="15"
                     class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                     :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
            </label>
          </div>
          <div class="mt-1.5 flex flex-wrap items-center gap-1">
            <button v-for="v in [0, 3, 6, 9, 12, 15]" :key="v" class="chip !h-6 !min-w-7 !px-2 text-[11px]"
                    :class="{ on: Number(lv) === v }" @click="lv = v">{{ v }}</button>
          </div>
          <div v-if="lvLocked" class="mt-1 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
            {{ t('等级 ≥ 3 时不能带档位（服务端会报错），下面档位已置灰，指令只出两段式 词条:条数') }}
          </div>
          <label v-if="Number(lv) >= 15" class="mt-1.5 flex cursor-pointer items-start gap-1.5 text-[11.5px] leading-snug">
            <input v-model="maxSteps" type="checkbox" class="mt-0.5" />
            <span>
              <b class="font-mono">-maxsteps</b> {{ t('：副词条按满档塞满，指令变成 lv15 -maxsteps') }}
            </span>
          </label>

          <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('主词条（s 参数）') }}</div>
          <div v-if="isFixed" class="rounded-[10px] px-3 py-2 text-[13px]" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
            <span class="flex items-center gap-1"><i v-if="propIcon(fixedInfo.name)"
                 class="inline-block h-3.5 w-3.5 flex-none" :style="maskStyle(propIcon(fixedInfo.name))"></i>{{ t(fixedInfo.name) }}</span> · {{ t('固定') }}<template v-if="fixedInfo.val"> · {{ t('满级') }} {{ fixedInfo.val }}</template>
            <span class="ml-1">（{{ t('指令不带 s 参数') }}）</span>
          </div>
          <div v-else-if="!mains.length" class="rounded-[10px] px-3 py-2 text-[13px]" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
            {{ t('该部位主词条数据缺失，可手动在指令里补 s 值') }}
          </div>
          <div v-else class="flex flex-wrap gap-1.5">
            <button v-for="m in mains" :key="m[0]" class="chip !h-auto !flex-col !items-start !gap-0.5 !px-2.5 !py-1.5"
                    :class="{ on: mainId === m[0] }" @click="mainId = m[0]">
              <span class="flex items-center gap-1">
                <i v-if="propIcon(m[1])" class="inline-block h-3.5 w-3.5 flex-none"
                   :style="maskStyle(propIcon(m[1]))"></i>
                {{ t(m[1]) }}
              </span>
              <small class="text-[10px] opacity-70">
                s{{ m[0] }}<template v-if="m[3]"> · {{ t('满级') }} {{ fmt(m[3] * 6.25, m[2]) }}</template>
              </small>
            </button>
          </div>

          <div class="mb-1.5 mt-3 flex items-center justify-between gap-2">
            <span class="text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('副词条（最多 4 条）') }}</span>
            <span class="flex items-center gap-1">
              <span class="text-[10px]" :style="{ color: 'var(--dim)' }">{{ t('条数') }}</span>
              <button v-for="n in [1, 2, 3, 4]" :key="n" class="chip !h-6 !px-2 text-[11px]"
                      :class="{ on: subCount === n }" @click="setSubCount(n)">{{ n }}</button>
            </span>
          </div>
          <div class="grid gap-2 sm:grid-cols-2">
            <div v-for="(s, i) in subs.slice(0, subCount)" :key="i" class="rounded-[10px] p-2"
                 :style="{ background: 'var(--panel2)' }">
              <div class="mb-1 flex items-center justify-between text-[11px]" :style="{ color: 'var(--dim)' }">
                <span>{{ t('副词条') }} {{ i + 1 }}</span>
                <span class="hidden sm:inline">{{ t('词条:条数:档位') }}</span>
              </div>
              <SelectBox v-model="s.id" :options="subOptions" :empty-text="t('没有匹配')" />
              <div class="mt-1 flex items-center gap-1.5">
                <button class="chip !h-6 !px-2" @click="bump(i, -1)">−</button>
                <input :value="s.cnt" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1"
                       class="w-10 rounded-md border-0 bg-transparent px-0 text-center font-mono text-[12px] outline-none"
                       :style="{ color: 'var(--txt)', border: '1px solid var(--line)', background: 'var(--input)' }"
                       @input="onCnt(s, $event)"
                       @blur="s.cnt = clampCnt(s.cnt)" />
                <button class="chip !h-6 !px-2" @click="bump(i, 1)">+</button>
              </div>
              <div class="mt-1 flex flex-wrap items-center gap-x-1 gap-y-0.5">
                <span class="whitespace-nowrap text-[10px]" :style="{ color: 'var(--dim)' }">{{ t('档位') }}</span>
                  <input :value="s.step ?? ''" type="text" inputmode="numeric" pattern="[0-9]*"
                         class="rounded-md px-1 py-0.5 text-center font-mono text-[11px] outline-none"
                         style="min-width: 1.9rem; field-sizing: content;"
                         :disabled="lvLocked"
                         :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)', opacity: lvLocked ? 0.4 : 1 }"
                         :placeholder="t('自动')"
                         @input="onStep(s, $event)" />
                  <span class="whitespace-nowrap text-[10.5px] font-mono" :style="{ color: 'var(--acc)' }">
                    {{ stepLabel(s) }}
                  </span>
              </div>
              <div class="mt-1 flex flex-wrap items-center gap-1">
                <button v-for="pr in STEP_PRESETS" :key="pr.label" class="chip !h-5 !px-1.5 text-[10px]"
                        :class="{ on: Number(s.step) === pr.v }"
                        :disabled="lvLocked"
                        :style="lvLocked ? { opacity: 0.35, cursor: 'not-allowed' } : {}"
                        @click="s.step = pr.v">{{ t(pr.label) }}</button>
              </div>
              <div v-if="subSum(s)" class="mt-1 flex flex-wrap items-baseline gap-x-1.5 text-[11px]"
                   :style="{ color: 'var(--dim)' }">
                <span>{{ t('预估值') }}</span>
                <b class="font-mono text-[12px]" :style="{ color: 'var(--acc)' }">
                  {{ fmt(subSum(s).total, subSum(s).isPct) }}
                </b>
                <span class="opacity-75">
                  （{{ fmt(subSum(s).unit, subSum(s).isPct) }} × {{ subSum(s).cnt }}）
                </span>
              </div>
            </div>
          </div>

          <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('指令格式') }}</div>

          <div class="mt-3 rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
            <div class="break-all font-mono text-[13px]" data-noi18n>{{ cmd || '—' }}</div>
            <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
              <span>{{ t('副词条') }} <b>{{ meta.n }}</b> {{ t('条 / 条数合计') }} <b>{{ meta.total }}</b></span>
              <span v-if="meta.ideal" class="ml-2">· 5★ {{ t('满级常见合计') }} <b>{{ meta.ideal }}</b></span>
            </div>
            <div v-for="w in warns" :key="w" class="mt-1 text-[11px] leading-relaxed"
                 :style="{ color: 'var(--dim)' }">ℹ {{ w }}</div>
            <button class="btn-primary mt-2 w-full"
                    :style="!cmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : {}"
                    :disabled="!cmd" @click="copy(cmd)">
              {{ done ? t('已复制') : t('复制指令') }}
            </button>
          </div>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('格式说明') }}</h2>
        <div class="grid gap-1 text-[12px]" :style="{ color: 'var(--dim)' }">
          <div>· <code class="font-mono">/give 61013 s4 8:1:3 9:1:3 lv15</code> — {{ t('遗器ID + 主词条 s + 副词条 词条ID:条数:档位') }}</div>
          <div>· {{ t('不写档位就是 id:条数 两段式，档位交给服务端随机；要写档位时 lv 必须小于 3') }}</div>
          <div>· {{ t('副词条 ID：1生命 2攻击 3防御 4生命% 5攻击% 6防御% 7速度 8暴击率 9暴击伤害 10效果命中 11效果抵抗 12击破特攻') }}</div>
          <div>· {{ t('头和手主词条固定（生命值 / 攻击力），不写 s；单条最多 6，一件合计最多 24') }}</div>
          <div>· <code class="font-mono">/give 61231 8:1 9:6 5:1 7:1 lv15 -maxsteps</code> — {{ t('lv15 时追加 -maxsteps，服务端按满档塞副词条') }}</div>
          <div>· {{ t('旁边的数值是 lv15 满级值；带 * 表示超出正常 1–2 档的外推值') }}</div>
          <div>· <b>{{ t('档位上限 2147483647') }}</b>{{ t('：再多就溢出成负数，服务端会把档位写成 0，只剩基础值（暴伤 5.184% × 6 = 31.1%）') }}</div>
          <div>· {{ t('0 档 = 只有基础值，也是游戏里最低那格；重登被重置后同样是 0 档（44、255、65536 都能保留）') }}</div>
          <div>· {{ t('预估值 = 档位数值 × 条数，按每次强化同一档推算，实际有随机浮动') }}</div>
        </div>
      </section>
    </div>
    </div>
  </div>
</template>
