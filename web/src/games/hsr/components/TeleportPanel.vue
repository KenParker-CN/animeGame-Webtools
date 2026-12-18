<script setup>
import { ref, computed, nextTick } from 'vue'
import data from '../data/scenes.json'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'

const { t } = useI18n()
const { copy, done } = useCopy()

/* MazePlane 的 PlaneType -> 中文 / 配色 / 单字 */
const TYPE_LABEL = { Town: '城镇', Train: '列车', Raid: '周本', Maze: '区域', Rogue: '模拟宇宙' }
const TYPE_COLOR = { Town: '#5a90d0', Train: '#57a877', Raid: '#e0a13c', Maze: '#a876d8', Rogue: '#c85a8a' }
const TYPE_MARK = { Town: '城', Train: '车', Raid: '周', Maze: '区', Rogue: '宇' }

const q = ref('')
const type = ref('全部')
const picked = ref(null)
const floor = ref(0)
const rightCol = ref(null)

const counts = computed(() => {
  const c = {}
  data.rows.forEach(r => { c[r[2]] = (c[r[2]] || 0) + 1 })
  return c
})
const typeOpts = computed(() => ['全部', ...data.types.filter(tp => counts.value[tp])])

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(r =>
    (type.value === '全部' || r[2] === type.value) &&
    (!key || r[1].toLowerCase().includes(key) || String(r[0]).includes(key))
  )
})

const floors = computed(() => (picked.value ? picked.value[4] || [] : []))
const entryList = computed(() => (picked.value ? (data.entries[String(picked.value[0])] || []) : []))
const mode = ref('plane')        // plane | entry
const entryId = ref(0)
const nearN = ref(5)

const cmd = computed(() => {
  if (!picked.value) return ''
  if (mode.value === 'entry' && entryId.value) return `/scene entry ${entryId.value}`
  const useFloor = floors.value.length > 1 && floor.value && floor.value !== picked.value[3]
  return `/scene ${picked.value[0]}` + (useFloor ? ' ' + floor.value : '')
})
const curCmd = '/scene cur'
const nearCmd = computed(() => `/scene near ${Math.max(1, parseInt(nearN.value, 10) || 1)}`)

function pickEntry(id) { mode.value = 'entry'; entryId.value = id }
function pickFloor(f) { mode.value = 'plane'; floor.value = f }

function pick(r) {
  picked.value = r
  floor.value = r[3] || (r[4] && r[4][0]) || 0
  mode.value = 'plane'
  const es = data.entries[String(r[0])] || []
  entryId.value = es[0] || 0
  scrollToDetail()
}

/* 手机单列：选完场景把视线带到右侧详情 */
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
  <div class="grid gap-3.5 md:h-full md:min-h-0 md:flex-1 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 选择场景') }}</h2>

      <input v-model="q" class="w-full rounded-[10px] border px-2.5 py-1.5 text-[13px] outline-none"
             :placeholder="t('搜索场景名 / ID')"
             :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />

      <div class="mt-2 flex flex-wrap gap-1.5">
        <button v-for="tp in typeOpts" :key="tp" class="chip !py-0.5 !text-[11.5px]" :class="{ on: type === tp }"
                @click="type = tp">
          {{ tp === '全部' ? t('全部') : t(TYPE_LABEL[tp]) }}
          <span class="ml-0.5 font-mono text-[10px]" :style="{ color: 'var(--dim)' }">{{ tp === '全部' ? data.rows.length : counts[tp] }}</span>
        </button>
      </div>

      <div class="mt-1.5 flex flex-col gap-1 overflow-y-auto pr-0.5 max-h-[42vh] md:max-h-none md:min-h-0 md:flex-1">
        <button v-for="r in rows" :key="r[0]"
                class="flex w-full items-center gap-2 rounded-[9px] border px-2 py-1.5 text-left"
                :style="picked && picked[0] === r[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel, var(--panel2))' }
                  : { borderColor: 'transparent' }"
                @click="pick(r)">
          <span class="flex h-[26px] w-[26px] flex-none items-center justify-center rounded-[7px] text-[12px] font-bold"
                :style="{ background: TYPE_COLOR[r[2]] + '33', color: TYPE_COLOR[r[2]] }">{{ TYPE_MARK[r[2]] }}</span>
          <span class="min-w-0 flex-1 truncate text-[12.5px]">{{ r[1] }}</span>
          <span class="flex-none font-mono text-[10.5px]" :style="{ color: 'var(--dim)' }">{{ r[0] }}</span>
        </button>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配的场景') }}
        </div>
      </div>
    </section>

    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 传送指令') }}</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('← 先在左侧选一个场景') }}
        </div>

        <template v-else>
          <div class="flex items-center gap-2.5">
            <span class="flex h-[38px] w-[38px] flex-none items-center justify-center rounded-[10px] text-[15px] font-bold"
                  :style="{ background: TYPE_COLOR[picked[2]] + '2e', color: TYPE_COLOR[picked[2]] }">{{ TYPE_MARK[picked[2]] }}</span>
            <div class="min-w-0 flex-1">
              <b class="block truncate text-[14.5px]">{{ picked[1] }}</b>
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ t(TYPE_LABEL[picked[2]]) }} · PlaneID {{ picked[0] }}</span>
            </div>
          </div>

          <div v-if="entryList.length" class="mt-3 flex items-center justify-between text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>{{ t('入口点 entry') }}（{{ entryList.length }} 个）</span>
            <button class="text-[11px]" :style="{ color: mode === 'plane' ? 'var(--acc)' : 'var(--dim)' }"
                    @click="mode = 'plane'">{{ t('用场景 ID') }}</button>
          </div>
          <div v-if="entryList.length" class="mt-1 flex max-h-[9.5rem] flex-wrap gap-1.5 overflow-y-auto pr-0.5">
            <button v-for="e in entryList" :key="e" class="chip !py-0.5 font-mono !text-[11px]"
                    :class="{ on: mode === 'entry' && entryId === e }" @click="pickEntry(e)">{{ e }}</button>
          </div>

          <div v-if="floors.length > 1" class="mt-3 text-[11px]" :style="{ color: 'var(--dim)' }">
            {{ t('楼层') }}（{{ floors.length }} 层，默认 {{ picked[3] }}）
          </div>
          <div v-if="floors.length > 1" class="mt-1 flex flex-wrap gap-1.5">
            <button v-for="f in floors" :key="f" class="chip !py-0.5 font-mono !text-[11px]"
                    :class="{ on: mode === 'plane' && floor === f }" @click="pickFloor(f)">{{ f }}<span v-if="f === picked[3]" class="ml-0.5 text-[9px]">{{ t('起点') }}</span></button>
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'tp' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'tp')">
            {{ done === 'tp' ? t('已复制 ✓') : t('复制指令') }}
          </button>

          <p class="mt-2 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
            {{ mode === 'entry'
              ? t('按入口点落点，位置由该入口的锚点决定（比场景 ID 更准）。')
              : t('传送后会落在场景的起点锚点；想精确落点用坐标传送。') }}
          </p>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('随手指令') }}</h2>
        <div class="flex flex-col gap-2">
          <div class="flex items-center gap-2">
            <code class="min-w-0 flex-1 rounded-[9px] border px-2.5 py-1.5 font-mono text-[12.5px]"
                  :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ curCmd }}</code>
            <button class="btn-soft !px-2.5 !py-1.5 text-[12px]"
                    :style="done === 'cur' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                    @click="copy(curCmd, 'cur')">{{ done === 'cur' ? t('已复制 ✓') : t('复制') }}</button>
          </div>
          <div class="flex items-center gap-2">
            <div class="flex flex-1 items-center gap-1.5 rounded-[9px] border px-2.5 py-1.5"
                 :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">
              <span class="font-mono text-[12.5px]">/scene near</span>
              <input v-model="nearN" inputmode="numeric"
                     class="w-[46px] bg-transparent text-center font-mono text-[12.5px] outline-none"
                     :style="{ color: 'var(--txt)' }" />
            </div>
            <button class="btn-soft !px-2.5 !py-1.5 text-[12px]"
                    :style="done === 'near' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                    @click="copy(nearCmd, 'near')">{{ done === 'near' ? t('已复制 ✓') : t('复制') }}</button>
          </div>
        </div>
        <p class="mt-2 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          {{ t('/scene cur 回当前场景信息；/scene near N 列出附近最近的 N 个实体。') }}
        </p>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('格式说明') }}</h2>
        <div class="space-y-1.5 font-mono text-[12px]" :style="{ color: 'var(--dim)' }">
          <p>/scene &lt;PlaneID&gt; — {{ t('传送到该场景起点') }}</p>
          <p>/scene &lt;PlaneID&gt; &lt;FloorID&gt; — {{ t('指定楼层') }}</p>
          <p>/scene entry &lt;EntryID&gt; — {{ t('按入口点落点（精确到锚点）') }}</p>
          <p>/scene cur — {{ t('查看当前场景') }}</p>
          <p>/scene near &lt;N&gt; — {{ t('附近 N 个实体') }}</p>
          <p>/sc {{ t('是 /scene 的简写') }}</p>
          <p>/tp &lt;x&gt; &lt;y&gt; &lt;z&gt; — {{ t('按坐标传送（整数）') }}</p>
          <p class="font-sans">{{ t('场景 ID 取自 MazePlane 表；同名的活动副本会以 ID 区分。') }}</p>
        </div>
      </section>
    </div>
  </div>
</template>
