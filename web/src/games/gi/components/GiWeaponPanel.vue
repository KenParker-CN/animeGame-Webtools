<script setup>
import { ref, nextTick, computed, inject, onMounted } from 'vue'
import data from '../data/weapons.json'
import RangeField from '../../../core/components/RangeField.vue'
import GameIcon from '../../../core/components/GameIcon.vue'
import { weaponIcon, weaponTypeIcon } from '../composables/useGiIcon'
import { renderParamText } from '../../../core/useRichText'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

/* 武器被动（精炼 1-5）：按需加载 */
const effs = ref({})
import('../data/weapon_effects.json').then(m => { effs.value = m.default }).catch(() => {})
const eff = computed(() => (picked.value ? effs.value[String(picked.value[0])] : null))
const effHtml = computed(() => {
  const e = eff.value
  if (!e) return ''
  return renderParamText((e.p && e.p[String(refNum.value)]) || '', [])
})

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
const type = ref('全部')
const rarity = ref(0)
const picked = ref(null)
const lv = ref(90)
const ref5 = ref(5)

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(w =>
    (type.value === '全部' || w[3] === type.value) &&
    (rarity.value === 0 || w[2] === rarity.value) &&
    (!key || w[1].toLowerCase().includes(key) || String(w[0]).includes(key))
  )
})
const shown = computed(() => rows.value.slice(0, 300))

const lvNum = computed({
  get: () => Math.min(90, Math.max(1, parseInt(lv.value, 10) || 90)),
  set: v => (lv.value = v)
})
const refNum = computed({
  get: () => Math.min(5, Math.max(1, parseInt(ref5.value, 10) || 5)),
  set: v => (ref5.value = v)
})

const cmd = computed(() => picked.value ? `/give ${picked.value[0]} lv${lvNum.value} r${refNum.value}` : '')

/* 副属性值：小于 1 的按百分比显示（0.096 → 9.6%），元素精通这类绝对值原样显示 */
const subVal = computed(() => {
  const v = picked.value ? picked.value[6] : 0
  if (!v) return ''
  return v < 1 ? (Math.round(v * 1000) / 10) + '%' : String(v)
})

/* 基础词条随等级：等级成长曲线 × 基础值 + 突破阶加成 */
const growth = ref(null)
onMounted(async () => {
  try { growth.value = (await import('../data/weapon_growth.json')).default } catch (e) { growth.value = null }
})
const grow = computed(() => (picked.value && growth.value && growth.value.rows[String(picked.value[0])]) || null)
function stageOf(n) {
  return n <= 20 ? 0 : n <= 40 ? 1 : n <= 50 ? 2 : n <= 60 ? 3 : n <= 70 ? 4 : n <= 80 ? 5 : 6
}
function curveVal(name, n) {
  const c = growth.value && growth.value.curves[name]
  return (c && c[String(n)]) || null
}
const atkNow = computed(() => {
  const g = grow.value
  if (!g) return picked.value ? picked.value[5] : ''
  const m = curveVal(g.a[1], lvNum.value)
  if (!m) return picked.value[5]
  return Math.floor(g.a[0] * m + ((g.asc && g.asc[stageOf(lvNum.value)]) || 0))
})
const subNow = computed(() => {
  const g = grow.value
  if (!g) return subVal.value
  if (!g.s || !g.s[1]) return subVal.value
  const m = curveVal(g.s[1], lvNum.value)
  if (!m) return subVal.value
  const v = g.s[0] * m
  return v < 1 ? (Math.round(v * 1000) / 10) + '%' : String(Math.round(v * 10) / 10)
})

function pick(w) {
  picked.value = w
  scrollToDetail()
}

const STAR_COLOR = { 5: '#e0a13c', 4: '#a876d8', 3: '#5a90d0', 2: '#57a877', 1: '#8a8f99' }
function starColor(n) { return STAR_COLOR[n] || STAR_COLOR[1] }
/* 无图标时的首字：跳过 (test) 前缀 */
function initial(n) { return String(n || '').replace(/^\(test\)/, '').trim().slice(0, 1) || '?' }
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0 md:flex-row">
    <!-- 左：筛选 + 列表 -->
    <section class="card flex flex-col gap-2 md:min-h-0 md:w-[420px] md:flex-none">
      <h2 class="card-h">1 · 选择武器</h2>

      <div class="flex gap-1.5 overflow-x-auto pb-0.5 [scrollbar-width:none]">
        <button class="chip !flex-none whitespace-nowrap" :class="{ on: type === '全部' }" @click="type = '全部'">全部</button>
        <button v-for="t in data.types" :key="t" class="chip !flex-none !px-1.5 items-center whitespace-nowrap" :class="{ on: type === t }"
                :title="t" @click="type = t">
          <GameIcon v-if="weaponTypeIcon(t).length" :cands="weaponTypeIcon(t)" :size="20"
                    :contain="t !== '特殊'" :round="t !== '特殊'"
                    :bg="t === '特殊' ? 'transparent' : 'rgba(70,76,98,.9)'"
                    :imgStyle="{ transform: t === '特殊' ? 'none' : 'scale(.8)' }" />
          <span v-else>{{ t }}</span>
        </button>
      </div>

      <div class="flex gap-1.5">
        <button class="chip" :class="{ on: rarity === 0 }" @click="rarity = 0">全部星级</button>
        <button v-for="r in [5, 4, 3, 2, 1]" :key="r" class="chip" :class="{ on: rarity === r }"
                @click="rarity = r">{{ r }}★</button>
      </div>

      <div class="text-[11px]" :style="{ color: 'var(--dim)' }">
        共 {{ data.rows.length }} 把，筛出 {{ rows.length }} 把{{ rows.length > 300 ? '（显示前 300）' : '' }}
      </div>

      <div class="mt-1 max-h-[42vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="w in shown" :key="w[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked[0] === w[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(w)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="weaponIcon(w[7])" :size="34">
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ initial(w[1]) }}</span>
            </GameIcon>
            <span class="text-[9px] leading-none" :style="{ color: starColor(w[2]) }">
              {{ '★'.repeat(Math.max(1, Math.min(5, w[2]))) }}
            </span>
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ w[1] }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              {{ w[3] }}<template v-if="w[4]"> · {{ w[4] }}</template>
            </em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ w[0] }}</span>
        </button>
        <div v-if="!shown.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的武器
        </div>
      </div>
    </section>

    <!-- 右：属性与指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 等级精炼与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一把武器
        </div>

        <template v-else>
          <div class="flex items-start gap-3">
            <div class="flex w-[104px] flex-none flex-col items-center gap-1 rounded-[14px] p-2"
                 :style="{ background: 'var(--panel2)' }">
              <GameIcon :cands="weaponIcon(picked[7])" :size="72">
                <span class="text-[18px]" :style="{ color: 'var(--dim)' }">{{ initial(picked[1]) }}</span>
              </GameIcon>
              <span class="text-[10px]" :style="{ color: starColor(picked[2]) }">
                {{ '★'.repeat(Math.max(1, Math.min(5, picked[2]))) }}
              </span>
            </div>
            <div class="flex min-w-0 flex-1 flex-col">
              <div class="flex flex-wrap items-center gap-2">
                <b class="text-[15px]">{{ picked[1] }}</b>
                <span class="rounded-md px-1.5 py-0.5 text-[11px]"
                      :style="{ background: 'var(--badge)', color: 'var(--dim)' }">{{ picked[3] }}</span>
              </div>
              <div class="mt-1 flex items-center gap-1.5 text-[12px]">
                <span :style="{ color: 'var(--dim)' }">ID</span>
                <span class="font-mono" :style="{ color: 'var(--acc)' }">{{ picked[0] }}</span>
              </div>
              <div class="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 text-[12px]">
                <span v-if="picked[5]">
                  <span :style="{ color: 'var(--dim)' }">{{ grow ? '基础攻击' : '1 级基础攻击' }} </span>
                  <b>{{ atkNow }}</b>
                </span>
                <span v-else :style="{ color: 'var(--dim)' }">幻形 / 活动武器 · 无独立面板</span>
                <span v-if="picked[4]">
                  <span :style="{ color: 'var(--dim)' }">副属性 </span><b>{{ picked[4] }}</b>
                  <span class="ml-1 text-[11px]" :style="{ color: 'var(--dim)' }">{{ subNow }}</span>
                </span>
              </div>

              <div class="mt-2.5 flex flex-col gap-1.5">
                <RangeField v-model="lvNum" :min="1" :max="90" label="等级 lv" />
                <RangeField v-model="refNum" :min="1" :max="5" label="精炼 R" />
              </div>
            </div>
          </div>

          <div v-if="eff && effHtml" class="mt-2.5 rounded-[10px] px-2.5 py-2 text-[12px]"
               :style="{ background: 'var(--panel2)' }">
            <div class="mb-1 flex items-center gap-2">
              <b :style="{ color: 'var(--acc2)' }">{{ eff.n }}</b>
              <span class="ml-auto text-[10px]" :style="{ color: 'var(--dim)' }">精炼 R{{ refNum }}</span>
            </div>
            <div class="effect-text" :style="{ color: 'var(--txt)' }" v-html="effHtml"></div>
          </div>

          <div v-if="picked[8]" class="mt-2.5 rounded-[10px] px-2.5 py-2 text-[12px] leading-relaxed"
               :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
            <span class="whitespace-pre-line">{{ picked[8] }}</span>
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'gi')">
            {{ done === 'gi' ? '已复制 ✓' : '复制指令' }}
          </button>
        </template>
      </section>

    </div>
  </div>
</template>
