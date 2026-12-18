<script setup>
import { ref, nextTick, computed, inject, watch } from 'vue'
import data from '../data/relics.json'
import GameIcon from '../../../core/components/GameIcon.vue'
import SelectBox from '../../../core/components/SelectBox.vue'
import { relicIcon } from '../composables/useGiIcon'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const rightCol = ref(null)
/* 手机单列：选完实体把视线带到右侧详情（与崩铁侧一致） */
function scrollToDetail() {
  if (window.innerWidth >= 768) return
  nextTick(() => requestAnimationFrame(() => {
    const el = rightCol.value
    if (!el) return
    const target = el.getBoundingClientRect().top + window.scrollY - 120
    if (target <= 8) return
    window.scrollTo({ top: target, behavior: 'smooth' })
    // 详情内容撑开后布局会变，稍后再校正一次
    setTimeout(() => {
      if (Math.abs(window.scrollY - target) > 60) window.scrollTo({ top: target })
    }, 420)
  }))
}

const q = inject('giSearch', null) || ref('')
const star = ref(0)   // 列表不再按星级筛，改到右侧选件星级
const picked = ref(null)
const part = ref('生之花')
const mainProp = ref(null)
const lv = ref(20)
const effOpen = ref(false)
const emptySub = () => ({ key: '', tier: 4, rolls: 1 })
/* 默认双暴 + 攻击力% + 充能，4 档各 1 段 */
const DEFAULT_SUB = ['CRITICAL', 'CRITICAL_HURT', 'ATTACK_PERCENT', 'CHARGE_EFFICIENCY']
function defaultSub() {
  const keys = DEFAULT_SUB.filter(k => (data.subProps['5'] || []).some(g => g.key === k))
  const slots = keys.map(k => ({ key: k, tier: 4, rolls: 1 }))
  while (slots.length < 4) slots.push(emptySub())
  return slots.slice(0, 4)
}
const sub = ref(defaultSub())

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(r =>
    !key || r[1].toLowerCase().includes(key) || String(r[0]).includes(key)
  )
})

const stars = computed(() => [...new Set(data.rows.map(r => r[2]))].sort((a, b) => b - a))

/* 每个位置后面跟 5 个部位的单件 id：花/羽/沙/杯/冠 */
const partIndex = computed(() => Math.max(0, data.parts.indexOf(part.value)))
const props = computed(() => data.mainProps[part.value] || [])
/* 套装各星级可选：数据里每套带 {星级: [花,羽,沙,杯,冠]} */
const LV_CAP = { 5: 20, 4: 16, 3: 12, 2: 8, 1: 4 }
const STAR_COLOR = { 5: '#e0a13c', 4: '#a876d8', 3: '#5a90d0', 2: '#57a877', 1: '#8a8f99' }
function starColor(n) { return STAR_COLOR[n] || STAR_COLOR[1] }
const starMap = computed(() => (picked.value ? picked.value[11] || {} : {}))
const rankOpts = computed(() => Object.keys(starMap.value).map(Number).sort((a, b) => b - a))
const maxRank = computed(() => rankOpts.value[0] || 5)
const rank = ref(5)
const lvMax = computed(() => LV_CAP[rank.value] || 20)
function artIdFor(pi) {
  const m = starMap.value
  if (!m) return 0
  const arr = m[String(rank.value)] || m[String(maxRank.value)]
  return arr ? arr[pi] : 0
}
const artId = computed(() => artIdFor(partIndex.value))

const lvNum = computed(() => Math.min(lvMax.value, Math.max(0, parseInt(lv.value, 10) || 0)))
/* 当前部位的单件名 + 描述 */
const pieceText = computed(() => {
  if (!picked.value) return ['', '']
  const arr = picked.value[12] || []
  return arr[partIndex.value] || ['', '']
})

/* 圣遗物故事：独立 json，选中套装后再按需加载（311KB，不进首屏） */
const storyMap = ref(null)
const storyOpen = ref(false)
watch(() => picked.value?.[0], (id) => {
  if (!id || storyMap.value) return
  import('../data/relic_stories.json')
    .then((m) => { storyMap.value = m.default || m })
    .catch(() => { storyMap.value = {} })
}, { immediate: true })
const story = computed(() => {
  const id = picked.value?.[0]
  if (!id || !storyMap.value) return ''
  return (storyMap.value[String(id)] || [])[partIndex.value] || ''
})
watch(() => part.value, () => { storyOpen.value = false })

/* 星级配色（与数据侧一致） */
const STAR_HEX = { 5: '#e0a13c', 4: '#a876d8', 3: '#5a90d0', 2: '#57a877', 1: '#8a8f99' }
const setStarColor = computed(() => STAR_HEX[rank.value] || 'var(--dim)')
function hexA(h, a) {
  const n = parseInt(h.slice(1), 16)
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`
}
const heroStyle = computed(() => {
  const c = STAR_HEX[rank.value] || '#8a8f99'
  const top = rank.value >= 5 ? 0.24 : 0.20
  return {
    background: `linear-gradient(135deg, ${hexA(c, top)} 0%, ${hexA(c, 0.05)} 55%, var(--panel2) 100%)`,
    borderColor: hexA(c, 0.45),
  }
})
/* 当前部位的单件图标 UI_RelicIcon_<setId>_<part>（花4 羽2 沙5 杯1 冠3） */
const PART_ICON_SUFFIX = [4, 2, 5, 1, 3]
const pieceIcon = computed(() => {
  if (!picked.value) return []
  const suf = PART_ICON_SUFFIX[partIndex.value]
  if (!suf) return relicIcon(picked.value[3])
  return [
    'https://enka.network/ui/UI_RelicIcon_' + picked.value[0] + '_' + suf + '.png',
    ...relicIcon(picked.value[3]),
  ]
})
/* 副词条：先选词条类型，再拨档位（1–4 档），数值随档位变 */
/* 副词条池随星级变：1★2档 2★3档 3★/4★/5★4档 */
const subGroups = computed(() => data.subProps[String(rank.value)] || data.subProps['5'] || [])
function groupOf(key) { return subGroups.value.find(g => g.key === key) || null }
function tierOf(v) {
  const g = groupOf(v.key)
  if (!g) return null
  const i = Math.min(g.tiers.length, Math.max(1, v.tier)) - 1
  return g.tiers[i]
}
function tierId(v) { const t = tierOf(v); return t ? t[0] : 0 }
function maxTier(v) { const g = groupOf(v.key); return g ? g.tiers.length : 4 }
/* 预估值：该词条单档数值 × 段数 */
function est(v) {
  const t = tierOf(v)
  if (!t) return ''
  const raw = t[1]
  const pct = raw.endsWith('%')
  const sum = parseFloat(raw) * v.rolls
  if (!isFinite(sum)) return ''
  return (pct || raw.includes('.') ? sum.toFixed(1) : String(Math.round(sum))) + (pct ? '%' : '')
}
function slotOptions(i) {
  const me = sub.value[i]
  const t = tierOf(me)
  const used = sub.value.filter((x, j) => j !== i && x.key).map(x => x.key)
  return subGroups.value.filter(g => !used.includes(g.key)).map(g => ({
    value: g.key,
    label: g.name
  }))
}
function stepTier(i, d) {
  const v = sub.value[i]
  v.tier = Math.min(maxTier(v), Math.max(1, v.tier + d))
}
function stepRolls(i, d) {
  const v = sub.value[i]
  v.rolls = Math.min(6, Math.max(1, v.rolls + d))
}
function resetSub() {
  const gs = subGroups.value
  sub.value = defaultSub().map(v => {
    const g = v.key ? gs.find(x => x.key === v.key) : null
    return g ? { ...v, tier: g.tiers.length } : v
  })
}
function clearSub() { sub.value = [emptySub(), emptySub(), emptySub(), emptySub()] }
const subTotal = computed(() => sub.value.filter(v => v.key).reduce((n, v) => n + v.rolls, 0))

const cmd = computed(() => {
  if (!picked.value) return ''
  const bits = [`/give ${artId.value} lv${lvNum.value}`]
  if (mainProp.value) bits.push(mainProp.value[0])
  for (const v of sub.value) {
    if (!v.key) continue
    const id = tierId(v)
    if (!id) continue
    bits.push(v.rolls > 1 ? `${id},${v.rolls}` : String(id))
  }
  return bits.join(' ')
})

function pick(r) {
  picked.value = r
  scrollToDetail()
}

watch([props, part], () => {
  mainProp.value = props.value[0] || null
  resetSub()
}, { immediate: true })

watch(picked, () => {
  rank.value = maxRank.value
  lv.value = LV_CAP[maxRank.value] || 20
  resetSub(); effOpen.value = false
}, { immediate: false })
watch(rank, r => { lv.value = LV_CAP[r] || 20; resetSub() })
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0 md:flex-row">
    <!-- 左：套装列表 -->
    <section class="card flex flex-col gap-2 md:min-h-0 md:w-[420px] md:flex-none">
      <h2 class="card-h">1 · 选择套装</h2>

      <div class="text-[11px]" :style="{ color: 'var(--dim)' }">
        共 {{ data.rows.length }} 套{{ rows.length !== data.rows.length ? '，筛出 ' + rows.length + ' 套' : '' }}
      </div>

      <div class="mt-1 max-h-[42vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <div class="flex flex-col gap-1.5">
        <button v-for="r in rows" :key="r[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked[0] === r[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(r)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="relicIcon(r[3])" :size="34" round>
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ r[1].slice(0, 1) }}</span>
            </GameIcon>
            <span class="text-[9px] leading-none" :style="{ color: starColor(r[2]) }">{{ '★'.repeat(r[2]) }}</span>
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ r[1] }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              {{ r[4] ? '2 件套 · ' + r[4].split('\n')[0] : '—' }}
            </em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ r[0] }}</span>
        </button>
        </div>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的套装
        </div>
      </div>
    </section>

    <!-- 右：部位 + 主词条 + 指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 部位、主词条与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一个套装
        </div>

        <template v-else>
          <div class="flex items-center justify-between gap-2">
            <b class="min-w-0 truncate text-[15.5px] leading-tight">{{ picked[1] }}</b>
            <span class="flex-none font-mono text-[10.5px]" :style="{ color: 'var(--dim)' }">ID {{ picked[0] }}</span>
          </div>

          <!-- 单件大卡：星级底色 + 部位 + 件名/描述 + 单件图标 -->
          <div class="mt-2 overflow-hidden rounded-[14px] border px-3 py-2.5" :style="heroStyle">
            <div class="flex items-start gap-2.5">
              <div class="min-w-0 flex-1">
                <div class="text-[10.5px] tracking-wider" :style="{ color: 'var(--dim)' }">{{ part }}</div>
                <div class="mt-0.5 text-[13px] font-semibold leading-snug">{{ pieceText[0] || picked[1] }}</div>
                <div v-if="pieceText[1]" class="mt-0.5 line-clamp-3 text-[11px] leading-relaxed"
                     :style="{ color: 'var(--dim)' }">{{ pieceText[1] }}</div>
                <div class="mt-1.5 text-[13px] leading-none tracking-[1.5px]" :style="{ color: setStarColor }">{{ '★'.repeat(rank) }}</div>
              </div>
              <GameIcon :cands="pieceIcon" :size="78" round>
                <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ picked[1].slice(0, 1) }}</span>
              </GameIcon>
            </div>
          </div>

          <div class="mt-2.5 rounded-[10px] border border-l-[2px] px-3 py-2" :style="{ borderColor: 'var(--line)', borderLeftColor: setStarColor, background: 'var(--panel2)' }">
            <div class="relative">
            <div class="space-y-1 overflow-hidden text-[11.5px] leading-relaxed"
                 :style="{ maxHeight: effOpen ? 'none' : '4.6em' }">
              <p v-if="picked[4]" class="whitespace-pre-line"><span :style="{ color: 'var(--acc)' }">2 件套 </span>{{ picked[4] }}</p>
              <p v-if="picked[5]" class="whitespace-pre-line"><span :style="{ color: 'var(--acc)' }">4 件套 </span>{{ picked[5] }}</p>
            </div>
            <div v-if="!effOpen" class="pointer-events-none absolute inset-x-0 bottom-0 h-6"
                 :style="{ background: 'linear-gradient(to bottom, transparent, var(--panel2))' }"></div>
            </div>
            <button class="mt-1 text-[11px]" :style="{ color: 'var(--acc)' }" @click="effOpen = !effOpen">
              {{ effOpen ? '收起' : '展开全文' }}
            </button>
          </div>

          <div class="mt-3 text-[11px]" :style="{ color: 'var(--dim)' }">星级</div>
          <div class="mt-1 flex flex-wrap gap-1.5">
            <button v-for="s in rankOpts" :key="s" class="chip !text-[12px]" :class="{ on: rank === s }"
                    @click="rank = s">{{ s }}★</button>
            <span class="self-center text-[11px]" :style="{ color: 'var(--dim)' }">
              {{ rankOpts.length > 1 ? rank + '★ 件（上限 ' + lvMax + ' 级）' : '该套只有 ' + rank + '★' }}
            </span>
          </div>

          <div class="mt-3 text-[11px]" :style="{ color: 'var(--dim)' }">部位</div>
          <div class="mt-1 flex flex-wrap gap-1.5">
            <button v-for="(p, pi) in data.parts" :key="p" class="chip !px-2 !py-1 leading-tight" :class="{ on: part === p }"
                    @click="part = p">
              <span class="block text-[12px]">{{ p }}</span>
              <span class="block font-mono text-[10px]" :style="{ color: 'var(--dim)' }">{{ artIdFor(pi) }}</span>
            </button>
          </div>

          <div class="mt-3 text-[11px]" :style="{ color: 'var(--dim)' }">主词条</div>
          <div class="mt-1 flex flex-wrap gap-1.5">
            <button v-for="m in props" :key="m[0]" class="chip !text-[12px]"
                    :class="{ on: mainProp && mainProp[0] === m[0] }" @click="mainProp = m">{{ m[1] }}</button>
          </div>

          <div class="mt-3 flex flex-wrap items-center gap-2 text-[12px]" :style="{ color: 'var(--dim)' }">
            <span>等级</span>
            <input v-model="lv" inputmode="numeric"
                   class="w-[64px] rounded-[10px] border px-2 py-1 text-center font-mono text-[12px] outline-none"
                   :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
            <span class="text-[11px]">0–{{ lvMax }}</span>
          </div>

          <div class="mt-3 flex items-center justify-between text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>副词条（最多 4 条，共 {{ subTotal }} 段，{{ rank }}★+{{ lvMax }} 一般 8–9 段）</span>
            <button class="chip !py-0.5 !text-[11px]" @click="clearSub">清空</button>
          </div>
          <div class="mt-1 flex flex-col gap-1.5">
            <div v-for="(v, i) in sub" :key="i" class="flex items-center gap-1">
              <div class="stepper" :class="{ off: !v.key }" title="档位">
                <button type="button" :disabled="!v.key || v.tier <= 1" @click="stepTier(i, -1)">−</button>
                <span class="w-[14px] text-center font-mono">{{ v.tier }}</span>
                <button type="button" :disabled="!v.key || v.tier >= maxTier(v)" @click="stepTier(i, 1)">+</button>
              </div>
              <SelectBox v-model="v.key" :options="slotOptions(i)" :placeholder="'副词条 ' + (i + 1)"
                         class="min-w-0 flex-1" :min-height="'1.7rem'" wide />
              <div class="stepper" :class="{ off: !v.key }" title="强化段数">
                <button type="button" :disabled="!v.key || v.rolls <= 1" @click="stepRolls(i, -1)">−</button>
                <span class="w-[14px] text-center font-mono">{{ v.rolls }}</span>
                <button type="button" :disabled="!v.key || v.rolls >= 6" @click="stepRolls(i, 1)">+</button>
              </div>
              <span class="w-[54px] flex-none pl-1.5 text-right font-mono text-[10.5px]"
                    :style="{ color: v.key ? 'var(--acc2)' : 'var(--dim)' }">{{ v.key ? '≈ ' + est(v) : '' }}</span>
            </div>
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'gi')">
            {{ done === 'gi' ? '已复制 ✓' : '复制指令' }}
          </button>

        </template>

      </section>

      <section v-if="story" class="card">
        <div class="flex items-baseline justify-between gap-2">
          <h2 class="card-h !mb-0">圣遗物故事</h2>
          <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ part }} · {{ pieceText[0] }}</span>
        </div>
        <div class="relative mt-1.5">
          <div class="whitespace-pre-line text-[11.5px] leading-[1.9]"
               :style="{ maxHeight: storyOpen ? 'none' : '7.6em', overflow: 'hidden' }">{{ story }}</div>
          <div v-if="!storyOpen" class="pointer-events-none absolute inset-x-0 bottom-0 h-7"
               :style="{ background: 'linear-gradient(to bottom, transparent, var(--panel))' }"></div>
        </div>
        <button class="mt-1 text-[11px]" :style="{ color: 'var(--acc)' }" @click="storyOpen = !storyOpen">
          {{ storyOpen ? '收起' : '展开全文' }}
        </button>
      </section>

      <section class="card">
        <h2 class="card-h">格式说明</h2>
        <div class="space-y-1.5 font-mono text-[12px]" :style="{ color: 'var(--dim)' }">
          <p>/give &lt;单件ID&gt; lv20 &lt;主词条ID&gt; — 指定部位与主词条</p>
          <p>/give &lt;单件ID&gt; lv20 14001 501201 501061 — 追加副词条 ID</p>
          <p>同一个副词条想多强化一次，可写成 501201,2（逗号后是段数）</p>
          <p>不写主词条 ID 时服务端随机；不带 lv 时默认 0 级。</p>
          <p class="font-sans">星级上限：5★ 20 级、4★ 16、3★ 12、2★ 8、1★ 4；低星件的单件 ID 与 5★ 不同，切星级会自动换。</p>
        </div>
      </section>
    </div>
  </div>
</template>
<style scoped>
.stepper {
  display: flex;
  align-items: center;
  flex: none;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--input);
  font-size: 11px;
  line-height: 1;
  height: 1.7rem;
  padding: 0 1px;
  color: var(--txt);
}
.stepper.off { opacity: .45; }
.stepper button {
  width: 20px;
  height: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  border-radius: 6px;
  color: var(--dim);
  font-size: 13px;
  line-height: 1;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}
.stepper button:not(:disabled):active { background: var(--sel); color: var(--acc); }
.stepper button:disabled { opacity: .35; }
</style>

