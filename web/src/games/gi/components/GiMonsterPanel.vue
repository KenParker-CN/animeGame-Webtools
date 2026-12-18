<script setup>
import { ref, computed, nextTick, inject } from 'vue'
import data from '../data/monsters.json'
import GameIcon from '../../../core/components/GameIcon.vue'
import { monsterIcon } from '../composables/useGiIcon'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const q = inject('giSearch', null) || ref('')
const type = ref('全部')
const picked = ref(null)
const varId = ref(0)
const amount = ref(1)
const level = ref(90)
const hp = ref('')
const rightCol = ref(null)

const TYPE_ZH = data.typeZh
const TYPE_COLOR = {
  BOSS: '#e0a13c', HILICHURL: '#8fa65a', ABYSS: '#7b5ec9', FATUI: '#4b7fd4',
  AUTOMATRON: '#6b8fa8', BEAST: '#c97a4a', ELEMENTAL: '#3fb6a8', HUMAN: '#9a8f7a',
  AVIARY: '#6bb0e0', ANIMAL: '#a78b5a', FISH: '#4a9bc9', CRITTER: '#8a8a8a',
}

const counts = computed(() => {
  const c = {}
  data.rows.forEach(r => { c[r[3]] = (c[r[3]] || 0) + 1 })
  return c
})
const typeOpts = computed(() => ['全部', ...data.types.filter(t => counts.value[t])])

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(r =>
    (type.value === '全部' || r[3] === type.value) &&
    (!key || r[1].toLowerCase().includes(key) || String(r[0]).includes(key) || (r[4] || []).some(id => String(id).includes(key)))
  )
})

const variants = computed(() => (picked.value ? picked.value[4] || [] : []))
const cmd = computed(() => {
  if (!picked.value || !varId.value) return ''
  const a = Math.max(1, parseInt(amount.value, 10) || 1)
  const lv = Math.min(200, Math.max(1, parseInt(level.value, 10) || 1))
  const out = [`/spawn ${varId.value}`, `x${a}`, `lv${lv}`]
  const h = String(hp.value).trim()
  if (h !== '' && /^\d+$/.test(h)) out.push(`hp${h}`)
  return out.join(' ')
})

function pick(r) {
  picked.value = r
  const ids = r[4] || []
  /* 优先选普通版本（id 越小越基础） */
  varId.value = ids[0] || 0
  scrollToDetail()
}

function scrollToDetail() {
  if (window.innerWidth >= 768) return
  nextTick(() => requestAnimationFrame(() => {
    const el = rightCol.value
    if (!el) return
    const target = el.getBoundingClientRect().top + window.scrollY - 120
    if (target <= 8) return
    window.scrollTo({ top: target, behavior: 'smooth' })
    setTimeout(() => {
      if (Math.abs(window.scrollY - target) > 60) window.scrollTo({ top: target })
    }, 420)
  }))
}
</script>

<template>
  <div class="grid gap-3.5 md:h-full md:min-h-0 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">1 · 选择怪物</h2>

      <div class="flex flex-wrap gap-1.5">
        <button v-for="tp in typeOpts" :key="tp" class="chip !py-0.5 !text-[11.5px]" :class="{ on: type === tp }"
                @click="type = tp">
          {{ tp === '全部' ? '全部' : TYPE_ZH[tp] }}
          <span class="ml-0.5 font-mono text-[10px]" :style="{ color: 'var(--dim)' }">{{ tp === '全部' ? data.rows.length : counts[tp] }}</span>
        </button>
      </div>

      <div class="mt-1.5 flex flex-col gap-1 overflow-y-auto pr-0.5 max-h-[42vh] md:max-h-none md:min-h-0 md:flex-1">
        <button v-for="r in rows" :key="r[0]"
                class="flex w-full items-center gap-2 rounded-[9px] border px-2 py-1.5 text-left"
                :style="picked && picked[0] === r[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--panel2)' }
                  : { borderColor: 'transparent' }"
                @click="pick(r)">
          <GameIcon :cands="monsterIcon(r[2])" :size="30" round>
            <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ r[1].slice(0, 1) }}</span>
          </GameIcon>
          <span class="min-w-0 flex-1">
            <span class="block truncate text-[12.5px]">{{ r[1] }}</span>
            <span class="block text-[10px]" :style="{ color: 'var(--dim)' }">{{ TYPE_ZH[r[3]] }} · {{ (r[4] || []).length }} 个变体</span>
          </span>
          <span class="flex-none font-mono text-[10.5px]" :style="{ color: 'var(--dim)' }">{{ (r[4] || [])[0] }}</span>
        </button>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的怪物
        </div>
      </div>
    </section>

    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 数量与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一个怪物
        </div>

        <template v-else>
          <div class="flex items-center gap-2.5">
            <GameIcon :cands="monsterIcon(picked[2])" :size="44" round>
              <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ picked[1].slice(0, 1) }}</span>
            </GameIcon>
            <div class="min-w-0">
              <b class="block text-[14px]">{{ picked[1] }}</b>
              <span class="text-[11px]" :style="{ color: TYPE_COLOR[picked[3]] || 'var(--dim)' }">
                {{ TYPE_ZH[picked[3]] }}
                <span :style="{ color: 'var(--dim)' }"> · ID {{ picked[0] }}</span>
              </span>
            </div>
          </div>

          <div class="mt-3 flex items-center justify-between text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>怪物 ID（变体）</span>
            <span class="font-mono">{{ variants.length }} 个</span>
          </div>
          <div class="mt-1 flex max-h-[8.5rem] flex-wrap gap-1.5 overflow-y-auto pr-0.5">
            <button v-for="v in variants" :key="v" class="chip !py-0.5 font-mono !text-[11px]"
                    :class="{ on: varId === v }" @click="varId = v">{{ v }}</button>
          </div>

          <div class="mt-3 flex flex-wrap items-center gap-2 text-[12px]" :style="{ color: 'var(--dim)' }">
            <span>数量</span>
            <input v-model="amount" inputmode="numeric"
                   class="w-[56px] rounded-[10px] border px-2 py-1 text-center font-mono text-[12px] outline-none"
                   :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
            <span class="ml-1">等级</span>
            <input v-model="level" inputmode="numeric"
                   class="w-[56px] rounded-[10px] border px-2 py-1 text-center font-mono text-[12px] outline-none"
                   :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
            <span class="ml-1">血量</span>
            <input v-model="hp" inputmode="numeric" placeholder="不限"
                   class="w-[74px] rounded-[10px] border px-2 py-1 text-center font-mono text-[12px] outline-none placeholder:opacity-50"
                   :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
          </div>
          <div class="mt-1 text-[10.5px]" :style="{ color: 'var(--dim)' }">
            血量填 0 = 无限血；留空则不写 hp 参数
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'mon' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'mon')">
            {{ done === 'mon' ? '已复制 ✓' : '复制指令' }}
          </button>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">格式说明</h2>
        <div class="space-y-1.5 font-mono text-[12px]" :style="{ color: 'var(--dim)' }">
          <p>/spawn &lt;ID&gt; — 在脚下刷 1 只（1 级）</p>
          <p>/spawn &lt;ID&gt; x5 — 刷 5 只</p>
          <p>/spawn &lt;ID&gt; x1 lv90 — 90 级</p>
          <p>/spawn &lt;ID&gt; x1 lv90 hp200000 — 指定血量（hp0 无限）</p>
          <p>/spawn &lt;ID&gt; x1 lv90 &lt;x&gt; &lt;y&gt; &lt;z&gt; — 指定坐标</p>
          <p class="font-sans">参数带前缀：x 数量、lv 等级、hp 血量、maxhp、atk、def、ai、grp/cfg/blk（场景组）。/drop 是别名，ID 也能填 gadget 或物品 ID。</p>
        </div>
      </section>
    </div>
  </div>
</template>
