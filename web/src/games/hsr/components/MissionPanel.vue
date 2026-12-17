<script setup>
import { ref, computed } from 'vue'
import data from '../data/missions.json'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../composables/useCopy'
import { tm } from '../composables/useTextMap'

const { t } = useI18n()
const { copy, done } = useCopy()

const TYPE_ZH = { Main: '主线', Branch: '支线', Gap: '间隙', Daily: '每日', Companion: '同行' }

const ACTS = [
  { id: 'accept', zh: '接取任务' },
  { id: 'finishmain', zh: '完成整条' },
  { id: 'goto', zh: '传送到任务点' },
  { id: 'remove', zh: '移除任务' }
]

const q = ref('')
const type = ref('')
const act = ref('accept')
const picked = ref(null)
const rightCol = ref(null)

const list = computed(() => {
  const key = q.value.trim().toLowerCase()
  const rows = data.rows.filter(r =>
    (!type.value || r[2] === type.value) &&
    (!key || name(r).toLowerCase().includes(key) || String(r[0]).includes(key))
  )
  return rows.slice(0, 300)
})

function name(r) { return tm(r[1], r[4] || '#' + r[0]) }
function typeName(r) { return TYPE_ZH[r[2]] ? t(TYPE_ZH[r[2]]) : t('其他') }

const cmd = computed(() => (picked.value ? `/mission ${act.value} ${picked.value[0]}` : ''))
const QUICKCMD = ['/mission running', '/mission pass']

function pick(r) {
  picked.value = r
  if (window.innerWidth < 768) rightCol.value && rightCol.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<template>
  <div class="grid gap-3.5 md:h-full md:min-h-0 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <!-- 左：选择 -->
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 选择任务') }}</h2>
      <input v-model="q" class="field" :placeholder="t('搜索任务名 / ID')" />
      <div class="mt-2 flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: type === '' }" @click="type = ''">{{ t('全部') }}</button>
        <button v-for="ty in data.types" :key="ty" class="chip" :class="{ on: type === ty }" @click="type = ty">
          {{ t(TYPE_ZH[ty]) }}
        </button>
      </div>
      <div class="mt-1 text-[11.5px]" :style="{ color: 'var(--dim)' }">
        {{ t('共') }} {{ data.rows.length }} {{ t('条有名字的任务') }}
      </div>

      <div class="mt-2 max-h-[38vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="r in list" :key="r[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked[0] === r[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(r)">
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ name(r) }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              {{ typeName(r) }} · {{ r[0] }}
            </em>
          </span>
        </button>
        <div v-if="!list.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配的任务') }}
        </div>
      </div>
    </section>

    <!-- 右：详情 / 指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 任务信息') }}</h2>
        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('← 先在左侧选一个任务') }}
        </div>
        <template v-else>
          <div class="text-[16px] font-semibold">{{ name(picked) }}</div>
          <div class="mt-2 flex flex-wrap items-center gap-1.5">
            <span class="rounded-full px-2 py-0.5 text-[12px]"
                  :style="{ background: 'var(--sel)', color: 'var(--acc)' }">{{ typeName(picked) }}</span>
            <span class="rounded-full px-2 py-0.5 text-[12px]"
                  :style="{ background: 'var(--badge)', color: 'var(--dim)' }">
              {{ t('章节') }} {{ picked[3] || '—' }}
            </span>
          </div>
          <div class="mt-2 flex items-center gap-1.5 text-[12px]">
            <span :style="{ color: 'var(--dim)' }">{{ t('任务 ID') }}</span>
            <span class="font-mono" :style="{ color: 'var(--acc)' }">{{ picked[0] }}</span>
          </div>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('3 · 生成指令') }}</h2>
        <div class="mb-2 flex flex-wrap gap-1.5">
          <button v-for="a in ACTS" :key="a.id" class="chip" :class="{ on: act === a.id }"
                  @click="act = a.id">{{ t(a.zh) }}</button>
        </div>
        <div class="rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
             :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
          {{ cmd || '—' }}
        </div>
        <button class="btn-primary mt-2" :disabled="!cmd"
                :style="!cmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : {}"
                @click="copy(cmd, 'mission')">
          {{ done === 'mission' ? t('已复制 ✓') : t('复制任务指令') }}
        </button>
        <div class="mt-3 flex flex-wrap gap-1.5">
          <button v-for="c in QUICKCMD" :key="c" class="chip font-mono" @click="copy(c, c)">{{ c }}</button>
        </div>
        <div class="mt-2 text-[11.5px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          · {{ t('finish 走子任务 ID：/mission finish <subID>') }}<br />
          · {{ t('running 查进行中，pass 标记通过（无参数）') }}
        </div>
      </section>
    </div>
  </div>
</template>
