<script setup>
import { ref, computed, nextTick, inject } from 'vue'
import data from '../data/quests.json'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const q = inject('giSearch', null) || ref('')
const type = ref('全部')
const picked = ref(null)
/* Yuuki 端的 /quest 子命令：前五个针对任务（带 id），后四个是状态查询/清理（不带 id） */
const ACTS = [
  { id: 'accept', zh: '接取任务', need: true },
  { id: 'finish', zh: '完成这一段', need: true },
  { id: 'father', zh: '整条接取', need: true },
  { id: 'fail', zh: '标记失败', need: true },
  { id: 'failfather', zh: '整条失败', need: true },
  { id: 'running', zh: '进行中', need: false },
  { id: 'state', zh: '任务状态', need: false },
  { id: 'cancel', zh: '取消', need: false },
  { id: 'clear', zh: '清空', need: false }
]
const act = ref('accept')
const subId = ref('')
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
const actNeed = computed(() => ACTS.find(a => a.id === act.value).need)
const cmd = computed(() => {
  const a = ACTS.find(x => x.id === act.value)
  if (!a) return ''
  const id = String(subId.value).trim()
  if (!a.need) return `/quest ${a.id}`
  return id ? `/quest ${a.id} ${id}` : ''
})

function pick(r) {
  picked.value = r
  subId.value = r[3] ? String(r[3]) : ''
  scrollToDetail()
}

function pickStep(s) {
  subId.value = String(s[0])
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
                      :style="String(subId) === String(s[0])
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
          <button v-for="a in ACTS.filter(x => x.need)" :key="a.id" class="chip"
                  :class="{ on: act === a.id }" @click="act = a.id">{{ a.zh }}</button>
        </div>

        <div class="mt-2 flex items-center gap-2">
          <span class="text-[11.5px]" :style="{ color: 'var(--dim)' }">questId</span>
          <input v-model="subId" class="field !w-[140px] font-mono" inputmode="numeric"
                 :disabled="!actNeed" placeholder="子任务 ID" />
          <span v-if="!actNeed" class="text-[10.5px]" :style="{ color: 'var(--dim)' }">这条子命令不需要 ID</span>
        </div>

        <div class="mt-2 flex flex-wrap items-center gap-1.5">
          <span class="text-[11px]" :style="{ color: 'var(--dim)' }">查询 / 清理</span>
          <button v-for="a in ACTS.filter(x => !x.need)" :key="a.id" class="chip !py-0.5 !text-[11.5px]"
                  :class="{ on: act === a.id }" @click="act = a.id">{{ a.zh }}</button>
        </div>

        <pre class="cmd mt-2.5">{{ cmd }}</pre>

        <button class="btn-primary mt-2 w-full" :disabled="!cmd" @click="copy(cmd)">{{ done ? '已复制' : '复制指令' }}</button>

        <div class="mt-2 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          accept / finish 用子任务 ID，father / failfather 走整条父任务；ID 框可手改。
        </div>
      </section>
    </div>
  </div>
</template>
