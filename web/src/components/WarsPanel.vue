<script setup>
import { ref, computed, onMounted } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../composables/useCopy'

const { t } = useI18n()
const { copy, done } = useCopy()

const HIST_KEY = 'lc-wars-hist'

const param = ref('coin')
const n = ref(100)
const hist = ref([])
const scope = ref('permanent')
const stageId = ref('')
const lvl = ref(80)
const lvPreset = ref(80)

const coinCmd = computed(() => `/wars ${param.value} ${n.value}`)
const unlockCmd = computed(() => `/wars unlock advantage ${scope.value}`)
const stageCmd = computed(() => `/wars unlock stage${stageId.value ? ' ' + stageId.value : ''}`)
const levelCmd = computed(() => `/wars level ${lvl.value}`)

function loadHist() {
  try { return JSON.parse(localStorage.getItem(HIST_KEY) || '[]') } catch (e) { return [] }
}
function pushHist(v) {
  let h = loadHist().filter(x => x !== v)
  h.unshift(v)
  h = h.slice(0, 6)
  try { localStorage.setItem(HIST_KEY, JSON.stringify(h)) } catch (e) {}
  hist.value = h
}
function pickHist(v) {
  n.value = v
  pushHist(v)
}
function onStageInput(e) {
  stageId.value = e.target.value.replace(/[^\d]/g, '')
}
function tapCoin() {
  copy(coinCmd.value)
  pushHist(n.value)
}

onMounted(() => { hist.value = loadHist() })
</script>

<template>
  <div class="grid gap-3.5 lg:grid-cols-2">
    <div class="flex flex-col gap-3.5">
      <section class="card">
        <h2 class="card-h">{{ t('1 · 初始金币') }}</h2>
        <div class="mb-2 flex items-center gap-2">
          <b class="text-[14px]">{{ t('下局初始金币') }}</b>
          <span class="rounded-md px-1.5 py-0.5 font-mono text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">/wars</span>
        </div>

        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('参数') }}</div>
        <div class="flex flex-wrap gap-1.5">
          <button class="chip !h-auto !flex-col !items-start !gap-0 !px-2.5 !py-1.5" :class="{ on: param === 'coin' }" @click="param = 'coin'">
            <span>coin</span><small class="text-[10px] opacity-70">{{ t('推荐') }}</small>
          </button>
          <button class="chip !h-auto !flex-col !items-start !gap-0 !px-2.5 !py-1.5" :class="{ on: param === 'gold' }" @click="param = 'gold'">
            <span>gold</span><small class="text-[10px] opacity-70">{{ t('别名') }}</small>
          </button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('金币数量 N') }}</div>
        <div class="flex flex-wrap items-center gap-1.5">
          <button v-for="v in [100, 300, 500, 1000]" :key="v" class="chip" :class="{ on: n === v }" @click="n = v">{{ v }}</button>
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>{{ t('自定义') }}</span>
            <input v-model.number="n" type="number" min="0"
                   class="w-20 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('最近使用') }}</div>
        <div class="flex flex-wrap gap-1.5">
          <button v-for="h in hist" :key="h" class="chip" :class="{ on: n === h }" @click="pickHist(h)">{{ h }}</button>
          <span v-if="!hist.length" class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('还没有复制记录') }}</span>
        </div>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('2 · 优势天赋解锁') }}</h2>
        <div class="mb-2 flex items-center gap-2">
          <b class="text-[14px]">{{ t('图鉴解锁') }}</b>
          <span class="rounded-md px-1.5 py-0.5 font-mono text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">/wars unlock</span>
        </div>
        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('范围') }}</div>
        <div class="flex flex-wrap gap-1.5">
          <button v-for="o in [['permanent','永久'],['season','本赛季'],['all','全部']]" :key="o[0]"
                  class="chip !h-auto !flex-col !items-start !gap-0 !px-2.5 !py-1.5"
                  :class="{ on: scope === o[0] }" @click="scope = o[0]">
            <span>{{ o[0] }}</span><small class="text-[10px] opacity-70">{{ t(o[1]) }}</small>
          </button>
        </div>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('3 · 关卡解锁') }}</h2>
        <div class="mb-2 flex items-center gap-2">
          <b class="text-[14px]">{{ t('段位 / 关卡') }}</b>
          <span class="rounded-md px-1.5 py-0.5 font-mono text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">/wars unlock stage</span>
        </div>
        <div class="mb-2 rounded-[10px] px-3 py-2 text-[12px]" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
          {{ t('默认执行会把段位直接提到') }} <b>20920</b> {{ t('并完成教程，之后重开菜单可任选关卡。') }}
        </div>
        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('指定关卡 ID（可留空）') }}</div>
        <label class="flex items-center gap-2 text-[12px]">
          <span>stage</span>
          <input :value="stageId" type="number" min="1" :placeholder="t('留空=默认')" @input="onStageInput"
                 class="w-24 rounded-md px-1.5 py-1 text-center text-[12px]"
                 :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
        </label>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('4 · 晋升等级') }}</h2>
        <div class="mb-2 flex items-center gap-2">
          <b class="text-[14px]">{{ t('货币战争等级') }}</b>
          <span class="rounded-md px-1.5 py-0.5 font-mono text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">/wars level</span>
        </div>
        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('等级') }}</div>
        <div class="flex flex-wrap items-center gap-1.5">
          <button v-for="v in [10, 20, 40, 60, 80]" :key="v" class="chip" :class="{ on: lvPreset === v && lvl === v }"
                  @click="lvPreset = v; lvl = v">{{ v }}</button>
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>{{ t('自定义') }}</span>
            <input v-model.number="lvl" type="number" min="1" max="80" @input="lvPreset = 0"
                   class="w-16 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
        </div>
        <div class="mt-2 rounded-[10px] px-3 py-2 text-[12px]" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
          {{ t('改完需要') }} <b>{{ t('重新登录') }}</b> {{ t('才会生效。') }}
        </div>
      </section>
    </div>

    <div class="flex flex-col gap-3.5">
      <section class="card">
        <div class="rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
          <div class="break-all font-mono text-[13px]" data-noi18n>{{ coinCmd }}</div>
          <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>{{ t('参数') }} <b>{{ param }}</b></span> · <span>{{ t('初始金币') }} <b>{{ n }}</b></span>
          </div>
          <button class="btn-primary mt-2 w-full" @click="tapCoin">{{ done ? t('已复制') : t('复制金币指令') }}</button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('图鉴解锁指令') }}</div>
        <div class="rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
          <div class="break-all font-mono text-[13px]" data-noi18n>{{ unlockCmd }}</div>
          <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }"><span>{{ t('范围') }} <b>{{ scope }}</b></span></div>
          <button class="btn-primary mt-2 w-full" :style="{ background: 'var(--acc2)' }" @click="copy(unlockCmd)">
            {{ t('复制图鉴指令') }}
          </button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('关卡解锁指令') }}</div>
        <div class="rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
          <div class="break-all font-mono text-[13px]" data-noi18n>{{ stageCmd }}</div>
          <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>{{ t('关卡') }} <b>{{ stageId || t('默认 20920') }}</b></span>
          </div>
          <button class="btn-primary mt-2 w-full" :style="{ background: 'var(--ok)', color: '#03281a' }" @click="copy(stageCmd)">
            {{ t('复制关卡指令') }}
          </button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('晋升等级指令') }}</div>
        <div class="rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
          <div class="break-all font-mono text-[13px]" data-noi18n>{{ levelCmd }}</div>
          <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>{{ t('等级') }} <b>{{ lvl }}</b></span> · <span>{{ t('需重新登录') }}</span>
          </div>
          <button class="btn-primary mt-2 w-full" :style="{ background: 'var(--acc2)' }" @click="copy(levelCmd)">
            {{ t('复制等级指令') }}
          </button>
        </div>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('格式说明') }}</h2>
        <div class="grid gap-1 text-[12px]" :style="{ color: 'var(--dim)' }">
          <div>· <code class="font-mono">/wars coin 500</code> — {{ t('设置下局初始金币，gold 为同义别名') }}</div>
          <div>· <code class="font-mono">/wars unlock stage</code> — {{ t('段位提到 20920 + 完成教程；填了 ID 则追加到末尾') }}</div>
          <div>· <code class="font-mono">/wars level 10</code> — {{ t('设置货币战争晋升等级，需要重新登录生效') }}</div>
          <div>· <code class="font-mono">/wars unlock advantage permanent</code> — {{ t('解锁优势天赋图鉴，参数三选一') }}：permanent / season / all</div>
          <div>· {{ t('执行后退出并重新打开货币战争菜单才会刷新显示') }}</div>
        </div>
      </section>
    </div>
  </div>
</template>
