<script setup>
import { ref, computed, inject, onMounted, watch } from 'vue'
import data from '../data/items.json'
import itemdesc from '../data/itemdesc.json'
import { aliasHit, aliasShort, aliasText } from '../composables/useAlias'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'
import { tm } from '../composables/useTextMap'
import { itemIcons } from '../composables/useIcon'
import { renderParamText } from '../../../core/useRichText'
import { pendingItem } from '../composables/useNav'
import ItemCard from './ItemCard.vue'
import GameIcon from '../../../core/components/GameIcon.vue'
import Stars from './Stars.vue'

const { t } = useI18n()
const { copy, done } = useCopy()

const LC = 0 // data.itypes[0] === 光锥

const q = inject('getSearch') // 搜索框在 GetPanel 里统一渲染
const type = ref('全部')
const rarity = ref(0)
const item = ref(null)
const rightCol = ref(null)
const qty = ref(1)
const lv = ref(80)
const r = ref(1)
/* 光锥技能：按需加载，选中光锥时按叠影档位渲染 */
const lcEffects = ref({})
onMounted(async () => {
  if (LC !== 0) return
  try { lcEffects.value = (await import('../data/lightcone_effects.json')).default } catch (e) { lcEffects.value = {} }
})
const lcEff = computed(() => (item.value && item.value[2] === 0 ? lcEffects.value[String(item.value[0])] : null))
const lcEffHtml = computed(() => {
  const e = lcEff.value
  if (!e) return ''
  const n = String(Math.min(5, Math.max(1, Number(r.value) || 1)))
  return renderParamText(e.d, (e.p && (e.p[n] || e.p['1'])) || [])
})

const counts = computed(() => {
  const c = {}
  data.items.forEach(it => { c[it[2]] = (c[it[2]] || 0) + 1 })
  return c
})

const typeChips = computed(() =>
  ['全部'].concat(data.itypes.filter((_, i) => counts.value[i]))
)

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  const out = data.items.filter(it =>
    (type.value === '全部' || data.itypes[it[2]] === type.value) &&
    (rarity.value === 0 || it[3] === rarity.value) &&
    (!key || tm(it[4], it[1]).toLowerCase().includes(key) || it[1].toLowerCase().includes(key) || String(it[0]).includes(key) || (it[2] === 0 && aliasHit('lc', it[0], key)))
  )
  out.sort((a, b) => a[0] - b[0])
  return out
})
const shown = computed(() => rows.value.slice(0, 300))

const idHint = computed(() => {
  const key = q.value.trim()
  return !rows.value.length && /^\d{1,6}$/.test(key) ? key : ''
})

const isLC = computed(() => item.value && item.value[2] === LC)

function pick(it) {
  item.value = it
  if (window.innerWidth < 768) rightCol.value && rightCol.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function useId() {
  const id = parseInt(idHint.value, 10)
  item.value = [id, '自定义物品 ' + id, 5, 3]
}

/* 从角色页「相关物品」跳过来时自动选中 */
function applyPending() {
  const id = pendingItem.value
  if (!id) return
  const row = data.items.find(x => x[0] === id)
  if (row) pick(row)
  pendingItem.value = 0
}
onMounted(applyPending)
watch(pendingItem, applyPending)

const cmd = computed(() => {
  if (!item.value) return ''
  let c = `/give ${item.value[0]} x${qty.value}`
  if (isLC.value) c += ` lv${lv.value} r${r.value}`
  return c
})
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0">
    <!-- 筛选器：星级 / 分类 各占一行 -->
    <div class="flex shrink-0 flex-col gap-1 md:gap-1.5 [&_button.chip]:!h-6 [&_button.chip]:!px-2 [&_button.chip]:!text-[11px]">
      <div class="flex flex-wrap gap-1.5">
        <button v-for="v in [0, 5, 4, 3, 2, 1]" :key="v" class="chip" :class="{ on: rarity === v }" @click="rarity = v">
          {{ v ? v + '★' : t('全部') }}
        </button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="c in typeChips" :key="c" class="chip" :class="{ on: type === c }" @click="type = c">
          {{ c === '全部' ? t('全部') : t(c) }}
        </button>
      </div>
    </div>

    <div class="grid gap-3.5 md:min-h-0 md:flex-1 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 选择物品') }}</h2>
      <div class="mt-2.5 max-h-[38vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <div v-if="rows.length > 300" class="pb-1.5 text-[12px]" :style="{ color: 'var(--dim)' }">
          {{ t('共') }} {{ rows.length }} {{ t('条，仅显示前 300 条 · 用搜索或筛选缩小范围') }}
        </div>
        <button v-for="it in shown" :key="it[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="item && item[0] === it[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(it)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="itemIcons(it[0], it[2])" :size="30">
              <span class="text-[11px] font-medium" :style="{ color: 'var(--dim)' }">{{ t(data.itypes[it[2]]).slice(0, 1) }}</span>
            </GameIcon>
            <Stars :n="it[3]" :size="8" :gap="0.5" class="mt-0.5" />
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ tm(it[4], it[1]) }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              {{ t(data.itypes[it[2]]) }}
            </em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ it[0] }}</span>
        </button>

        <div v-if="!rows.length" class="py-5 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配的物品') }}
        </div>
        <button v-if="idHint" class="btn-soft mt-1 w-full" @click="useId">
          {{ t('直接使用 ID') }} {{ idHint }}
        </button>
      </div>
    </section>

    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 数量与指令') }}</h2>

        <div v-if="!item" class="py-2 text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('← 先在左侧选一件物品') }}
        </div>

        <template v-else>
          <div class="flex items-start gap-3">
            <ItemCard :type="isLC ? 'lightcone' : 'item'" :name="tm(item[4], item[1])" :rarity="item[3]"
                      :icon="itemIcons(item[0], item[2])[0]"></ItemCard>
            <div class="flex min-w-0 flex-1 flex-col">
              <div class="flex flex-wrap items-center gap-2 text-[12px]">
                <span class="rounded-md px-1.5 py-0.5 text-[11px]" :style="{ background: 'var(--badge)', color: 'var(--dim)' }">{{ t(data.itypes[item[2]]) }}</span>
                <span :style="{ color: 'var(--dim)' }">ID</span>
                <span class="font-mono" :style="{ color: 'var(--acc)' }">{{ item[0] }}</span>
              </div>
              <div v-if="isLC && aliasText('lc', item[0])" class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
                {{ t('又名') }}：<span :title="aliasText('lc', item[0])">{{ aliasShort('lc', item[0]) }}</span>
              </div>

              <div v-if="lcEff && lcEffHtml" class="mt-2.5 rounded-[10px] px-2.5 py-2 text-[12px]"
                   :style="{ background: 'var(--panel2)' }">
                <div class="mb-1 flex items-center gap-2">
                  <b :style="{ color: 'var(--acc2)' }">{{ lcEff.n }}</b>
                  <span class="ml-auto text-[10px]" :style="{ color: 'var(--dim)' }">
                    {{ t('叠影') }} r{{ Math.min(5, Math.max(1, Number(r) || 1)) }}
                  </span>
                </div>
                <div class="effect-text" :style="{ color: 'var(--txt)' }" v-html="lcEffHtml"></div>
              </div>

              <div v-if="itemdesc[String(item[0])]" class="mt-2.5 rounded-[10px] px-2.5 py-2 text-[12px] leading-relaxed"
                   :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
                {{ itemdesc[String(item[0])] }}
              </div>

              <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('数量') }}</div>
              <div class="flex flex-wrap items-center gap-1.5">
                <button v-for="v in [1, 5, 10, 50]" :key="v" class="chip" :class="{ on: qty === v }" @click="qty = v">
                  ×{{ v }}
                </button>
                <label class="flex items-center gap-1.5 text-[12px]">
                  <span>{{ t('自定义') }}</span>
                  <input v-model.number="qty" type="number" min="1"
                         class="w-16 rounded-md px-1.5 py-1 text-center text-[12px]"
                         :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
                </label>
              </div>

              <template v-if="isLC">
                <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('光锥等级 / 叠影') }}</div>
                <div class="flex flex-wrap items-center gap-2">
                  <label class="flex items-center gap-1.5 text-[12px]">
                    <span>lv</span>
                    <input v-model.number="lv" type="number" min="1" max="80"
                           class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                           :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
                  </label>
                  <label class="flex items-center gap-1.5 text-[12px]">
                    <span>r</span>
                    <input v-model.number="r" type="number" min="1" max="5"
                           class="w-12 rounded-md px-1.5 py-1 text-center text-[12px]"
                           :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
                  </label>
                </div>
              </template>
            </div>
          </div>

          <div class="mt-3 rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
            <div class="break-all font-mono text-[13px]" data-noi18n>{{ cmd || '—' }}</div>
            <div class="mt-1 text-[11px]" :style="{ color: 'var(--dim)' }">
              <span>{{ t('类型') }} <b>{{ t(data.itypes[item[2]]) }}</b></span>
              <span class="ml-2">· {{ t('数量') }} <b>×{{ qty }}</b></span>
            </div>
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
          <div>· <code class="font-mono">/give 235 x1</code> — {{ t('物品ID + x数量，数量可写 x100') }}</div>
          <div>· {{ t('光锥可追加 lv80 r5（等级 / 叠影），如') }} <code class="font-mono">/give 23000 x1 lv80 r5</code></div>
          <div>· {{ t('一次一条指令，换物品重新复制即可') }}</div>
        </div>
      </section>
    </div>
    </div>
  </div>
</template>
