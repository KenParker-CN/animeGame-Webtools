<script setup>
import { ref, nextTick, computed, inject } from 'vue'
import data from '../data/items.json'
import GameIcon from '../../../core/components/GameIcon.vue'
import { itemIcon } from '../composables/useGiIcon'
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
const type = ref('全部')
const rarity = ref(0)
const picked = ref(null)
const amount = ref(1)
const custom = ref('')

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.items.filter(it =>
    (type.value === '全部' || it[2] === type.value) &&
    (rarity.value === 0 || it[3] === rarity.value) &&
    (!key || it[1].toLowerCase().includes(key) || String(it[0]).includes(key))
  )
})
const shown = computed(() => rows.value.slice(0, 300))

const num = computed(() => {
  const v = parseInt(String(custom.value).replace(/[^\d]/g, ''), 10)
  return Number.isFinite(v) && v > 0 ? v : 0
})

const cmd = computed(() => {
  if (!picked.value) return ''
  const n = num.value || amount.value
  return `/give ${picked.value[0]} x${n}`
})

function pick(it) {
  picked.value = it
  custom.value = ''
  scrollToDetail()
}

/* 原神星级配色：5 金 / 4 紫 / 3 蓝 / 2 绿 / 1 灰 */
const STAR_COLOR = { 5: '#e0a13c', 4: '#a876d8', 3: '#5a90d0', 2: '#57a877', 1: '#8a8f99' }
function starColor(n) { return STAR_COLOR[n] || STAR_COLOR[1] }
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0 md:flex-row">
    <!-- 左：筛选 + 列表 -->
    <section class="card flex flex-col gap-2 md:min-h-0 md:w-[420px] md:flex-none">
      <h2 class="card-h">1 · 选择物品</h2>

      <div class="flex gap-1.5 overflow-x-auto pb-0.5 [scrollbar-width:none]">
        <button class="chip !flex-none whitespace-nowrap" :class="{ on: type === '全部' }" @click="type = '全部'">全部</button>
        <button v-for="t in data.types" :key="t" class="chip !flex-none whitespace-nowrap" :class="{ on: type === t }"
                @click="type = t">{{ t }}</button>
      </div>

      <div class="flex gap-1.5">
        <button class="chip" :class="{ on: rarity === 0 }" @click="rarity = 0">全部星级</button>
        <button v-for="r in [5, 4, 3, 2, 1]" :key="r" class="chip" :class="{ on: rarity === r }"
                @click="rarity = r">{{ r }}★</button>
      </div>

      <div class="text-[11px]" :style="{ color: 'var(--dim)' }">
        共 {{ data.items.length }} 种，筛出 {{ rows.length }} 种{{ rows.length > 300 ? '（显示前 300）' : '' }}
      </div>

      <div class="mt-1 max-h-[42vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="it in shown" :key="it[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked[0] === it[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(it)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="itemIcon(it[4])" :size="32">
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ it[1].slice(0, 1) }}</span>
            </GameIcon>
            <span v-if="it[3] > 0" class="text-[9px] leading-none" :style="{ color: starColor(it[3]) }">
              {{ '★'.repeat(Math.max(1, Math.min(5, it[3]))) }}
            </span>
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ it[1] }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">{{ it[2] }}</em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ it[0] }}</span>
        </button>
        <div v-if="!shown.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的物品
        </div>
      </div>
    </section>

    <!-- 右：数量与指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 数量与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一件物品
        </div>

        <template v-else>
          <div class="flex items-start gap-3">
            <div class="flex w-[104px] flex-none flex-col items-center gap-1 rounded-[14px] p-2"
                 :style="{ background: 'var(--panel2)' }">
              <GameIcon :cands="itemIcon(picked[4])" :size="64">
                <span class="text-[18px]" :style="{ color: 'var(--dim)' }">{{ picked[1].slice(0, 1) }}</span>
              </GameIcon>
              <span v-if="picked[3] > 0" class="text-[10px]" :style="{ color: starColor(picked[3]) }">
                {{ '★'.repeat(Math.max(1, Math.min(5, picked[3]))) }}
              </span>
            </div>
            <div class="flex min-w-0 flex-1 flex-col">
              <div class="flex flex-wrap items-center gap-2">
                <b class="text-[15px]">{{ picked[1] }}</b>
                <span class="rounded-md px-1.5 py-0.5 text-[11px]"
                      :style="{ background: 'var(--badge)', color: 'var(--dim)' }">{{ picked[2] }}</span>
              </div>
              <div class="mt-1 flex items-center gap-1.5 text-[12px]">
                <span :style="{ color: 'var(--dim)' }">ID</span>
                <span class="font-mono" :style="{ color: 'var(--acc)' }">{{ picked[0] }}</span>
                <span v-if="picked[6]" class="ml-2 text-[11px]" :style="{ color: 'var(--dim)' }">
                  堆叠上限 {{ picked[6] }}
                </span>
              </div>

              <div class="mt-2.5 text-[12px]" :style="{ color: 'var(--dim)' }">数量</div>
              <div class="mt-1.5 flex flex-wrap items-center gap-1.5">
                <button v-for="v in [1, 10, 100, 1000, 9999]" :key="v" class="chip"
                        :class="{ on: !num && amount === v }" @click="amount = v; custom = ''">{{ v }}</button>
                <input v-model="custom" inputmode="numeric"
                       class="w-[92px] rounded-[10px] border px-2 py-1 text-[12px] outline-none"
                       :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }"
                       placeholder="自定义" />
              </div>
            </div>
          </div>

          <div v-if="picked[5]" class="mt-2.5 rounded-[10px] px-2.5 py-2 text-[12px] leading-relaxed"
               :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
            <span class="whitespace-pre-line">{{ picked[5] }}</span>
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'gi')">
            {{ done === 'gi' ? '已复制 ✓' : '复制指令' }}
          </button>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">格式说明</h2>
        <ul class="flex flex-col gap-1 text-[12px]" :style="{ color: 'var(--dim)' }">
          <li><code>/give &lt;物品ID&gt; x&lt;数量&gt;</code> — 物品、材料、食物</li>
          <li><code>/give &lt;角色ID&gt; lv90 c6</code> — 直接把角色塞进队伍</li>
          <li><code>/give &lt;武器ID&gt; lv90 r5</code> — 武器等级 / 精炼</li>
          <li><code>/give &lt;圣遗物ID&gt; lv20 主词条 副词条,次数</code> — 自定义词条</li>
          <li><code>/give all</code> / <code>weapons</code> / <code>mats</code> / <code>avatars</code> — 批量发放</li>
        </ul>
      </section>
    </div>
  </div>
</template>
