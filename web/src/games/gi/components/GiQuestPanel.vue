<script setup>
import { ref, computed, nextTick, inject } from 'vue'
import data from '../data/quests.json'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const q = inject('giSearch', null) || ref('')
const type = ref('全部')
const picked = ref(null)
const act = ref('add')
const subId = ref(0)
const rightCol = ref(null)

const TYPES = data.types
const MAX_SHOW = 300

const counts = computed(() => {
  const c = {}
  data.rows.forEach(r => { c[TYPES[r[2]]] = (c[TYPES[r[2]]] || 0) + 1 })
  return c
})
const typeOpts = computed(() => ['全部', ...TYPES.filter(t => counts.value[t])])

const filtered = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(r =>
    (type.value === '全部' || TYPES[r[2]] === type.value) &&
    (!key || r[1].toLowerCase().includes(key) || String(r[0]).includes(key))
  )
})
const rows = computed(() => filtered.value.slice(0, MAX_SHOW))

const steps = computed(() => (picked.value ? data.steps[String(picked.value[0])] || [] : []))
const cmd = computed(() => (picked.value && subId.value ? `/quest ${act.value} ${subId.value}` : ''))

function pick(r) {
  picked.value = r
  subId.value = r[3] || 0
  scrollToDetail()
}

function pickStep(s) {
  subId.value = s[0]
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
      <h2 class="card-h">1 · 选择任务</h2>

      <input v-model="q" class="field" placeholder="搜索任务名 / ID" />

      <div class="mt-2 flex flex-wrap gap-1.5">
        <button v-for="tp in typeOpts" :key="tp" class="chip !py-0.5 !text-[11.5px]" :class="{ on: type === tp }"
                @click="type = tp">
          {{ tp }}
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
          <span class="min-w-0 flex-1">
            <span class="block truncate text-[12.5px]">{{ r[1] }}</span>
            <span class="block text-[10px]" :style="{ color: 'var(--dim)' }">
              {{ TYPES[r[2]] }}{{ r[4] ? ' · ' + r[4] + ' 段' : ' · 无子任务' }}
            </span>
          </span>
          <span class="flex-none font-mono text-[10.5px]" :style="{ color: 'var(--dim)' }">{{ r[0] }}</span>
        </button>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的任务
        </div>
        <div v-else-if="filtered.length > MAX_SHOW" class="py-2 text-center text-[11px]" :style="{ color: 'var(--dim)' }">
          共 {{ filtered.length }} 条，仅显示前 {{ MAX_SHOW }} 条，输入关键词继续筛选
        </div>
      </div>
    </section>

    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 任务与子任务</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一个任务
        </div>

        <template v-else>
          <div class="flex items-start gap-2.5">
            <div class="min-w-0 flex-1">
              <div class="text-[15px] font-semibold">{{ picked[1] }}</div>
              <div class="mt-0.5 text-[11.5px]" :style="{ color: 'var(--dim)' }">
                {{ TYPES[picked[2]] }} · 主任务 ID {{ picked[0] }} · {{ steps.length }} 段
              </div>
            </div>

          </div>

          <div v-if="!steps.length" class="mt-3 rounded-[10px] border px-3 py-2.5 text-[12px]"
               :style="{ borderColor: 'var(--line)', color: 'var(--dim)' }">
            这条任务在当前版本里没有可接取的子任务（可能已废弃或仅存在于文本表），指令没有能用的 questId。
          </div>

          <template v-else>
            <div class="mt-3 text-[11.5px]" :style="{ color: 'var(--dim)' }">子任务（点一段用它的 ID 发指令）</div>
            <div class="mt-1.5 flex max-h-[34vh] flex-col gap-1 overflow-y-auto pr-0.5">
              <button v-for="(s, i) in steps" :key="s[0]"
                      class="flex w-full items-center gap-2 rounded-[9px] border px-2 py-1.5 text-left"
                      :style="subId === s[0]
                        ? { borderColor: 'var(--acc)', background: 'var(--panel2)' }
                        : { borderColor: 'transparent' }"
                      @click="pickStep(s)">
                <span class="min-w-0 flex-1">
                  <span class="block text-[12px] leading-[1.5]">{{ s[1] || '第 ' + (i + 1) + ' 段' }}</span>
                  <span v-if="s[1]" class="block text-[10px]" :style="{ color: 'var(--dim)' }">第 {{ i + 1 }} 段</span>
                </span>
                <span class="flex-none font-mono text-[10.5px]" :style="{ color: 'var(--dim)' }">{{ s[0] }}</span>
              </button>
            </div>
          </template>
        </template>
      </section>

      <section v-if="picked && steps.length" class="card">
        <h2 class="card-h">3 · 动作与指令</h2>

        <div class="flex flex-wrap gap-1.5">
          <button class="chip" :class="{ on: act === 'add' }" @click="act = 'add'">接取任务</button>
          <button class="chip" :class="{ on: act === 'finish' }" @click="act = 'finish'">完成这一段</button>
        </div>

        <div class="mt-2.5 flex items-center gap-2">
          <span class="text-[11.5px]" :style="{ color: 'var(--dim)' }">questId</span>
          <input class="field !w-[130px] font-mono" :value="subId" readonly />
          <span class="text-[11px]" :style="{ color: 'var(--dim)' }">/quest 只认子任务 ID</span>
        </div>

        <pre class="cmd mt-2.5">{{ cmd }}</pre>

        <button class="btn-primary mt-2 w-full" @click="copy(cmd)">{{ done ? '已复制' : '复制指令' }}</button>

        <div class="mt-2 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          /quest add 会把这一段挂到接取状态；整条任务要逐段接取。已接取的段可以用「完成这一段」直接结算。
        </div>
      </section>
    </div>
  </div>
</template>
