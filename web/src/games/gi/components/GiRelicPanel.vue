<script setup>
import { ref, computed, inject, watch } from 'vue'
import data from '../data/relics.json'
import GameIcon from '../../../core/components/GameIcon.vue'
import SelectBox from '../../../core/components/SelectBox.vue'
import { relicIcon } from '../composables/useGiIcon'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const q = inject('giSearch', null) || ref('')
const star = ref(0)
const picked = ref(null)
const part = ref('生之花')
const mainProp = ref(null)
const lv = ref(20)
const sub = ref([{ id: '', rolls: 1 }, { id: '', rolls: 1 }, { id: '', rolls: 1 }, { id: '', rolls: 1 }])

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(r =>
    (star.value === 0 || r[2] === star.value) &&
    (!key || r[1].toLowerCase().includes(key) || String(r[0]).includes(key))
  )
})

const stars = computed(() => [...new Set(data.rows.map(r => r[2]))].sort((a, b) => b - a))

/* 每个位置后面跟 5 个部位的单件 id：花/羽/沙/杯/冠 */
const partIndex = computed(() => Math.max(0, data.parts.indexOf(part.value)))
const props = computed(() => data.mainProps[part.value] || [])
const artId = computed(() => (picked.value ? picked.value[6 + partIndex.value] : 0))

const lvNum = computed(() => Math.min(20, Math.max(0, parseInt(lv.value, 10) || 0)))
/* 副词条：5 星档位可选，同一词条不重复 */
const subOptions = computed(() => data.subProps.map(([id, label]) => ({ value: String(id), label })))
function slotOptions(i) {
  const used = sub.value.filter((v, j) => j !== i && v.id).map(v => v.id)
  return subOptions.value.filter(o => !used.includes(o.value))
}
function resetSub() {
  sub.value = [{ id: '', rolls: 1 }, { id: '', rolls: 1 }, { id: '', rolls: 1 }, { id: '', rolls: 1 }]
}
const subTotal = computed(() => sub.value.filter(v => v.id).reduce((n, v) => n + (parseInt(v.rolls, 10) || 1), 0))

const cmd = computed(() => {
  if (!picked.value) return ''
  const bits = [`/give art ${artId.value} lv${lvNum.value}`]
  if (mainProp.value) bits.push(mainProp.value[0])
  for (const v of sub.value) {
    if (!v.id) continue
    const n = Math.min(6, Math.max(1, parseInt(v.rolls, 10) || 1))
    bits.push(n > 1 ? `${v.id},${n}` : v.id)
  }
  return bits.join(' ')
})

function pick(r) {
  picked.value = r
}

watch([props, part], () => {
  mainProp.value = props.value[0] || null
  resetSub()
}, { immediate: true })

watch(picked, resetSub)
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0 md:flex-row">
    <!-- 左：套装列表 -->
    <section class="card flex flex-col gap-2 md:min-h-0 md:w-[420px] md:flex-none">
      <h2 class="card-h">1 · 选择套装</h2>

      <div class="flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: star === 0 }" @click="star = 0">全部星级</button>
        <button v-for="s in stars" :key="s" class="chip" :class="{ on: star === s }" @click="star = s">{{ s }}★</button>
      </div>

      <div class="text-[11px]" :style="{ color: 'var(--dim)' }">共 {{ data.rows.length }} 套，筛出 {{ rows.length }} 套</div>

      <div class="-mr-1 flex min-h-0 flex-1 flex-col gap-1.5 overflow-y-auto pr-1">
        <button v-for="r in rows" :key="r[0]"
                class="flex items-center gap-2.5 rounded-[12px] border px-2 py-1.5 text-left"
                :style="picked && picked[0] === r[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'var(--line)', background: 'var(--panel2)' }"
                @click="pick(r)">
          <GameIcon :cands="relicIcon(r[3])" :size="34" round>
            <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ r[1].slice(0, 1) }}</span>
          </GameIcon>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ r[1] }}</b>
            <em class="block truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              <span :style="{ color: star >= 5 ? '#e0a13c' : '#a876d8' }">{{ '★'.repeat(r[2]) }}</span>
              · {{ r[0] }}
            </em>
          </span>
        </button>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的套装
        </div>
      </div>
    </section>

    <!-- 右：部位 + 主词条 + 指令 -->
    <div class="flex flex-col gap-3.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 部位、主词条与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一个套装
        </div>

        <template v-else>
          <div class="flex items-center gap-2.5">
            <GameIcon :cands="relicIcon(picked[3])" :size="44" round>
              <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ picked[1].slice(0, 1) }}</span>
            </GameIcon>
            <div class="min-w-0">
              <b class="block text-[14px]">{{ picked[1] }}</b>
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">
                <span :style="{ color: picked[2] >= 5 ? '#e0a13c' : '#a876d8' }">{{ '★'.repeat(picked[2]) }}</span>
                · ID {{ picked[0] }}
              </span>
            </div>
          </div>

          <div class="mt-3 text-[11px]" :style="{ color: 'var(--dim)' }">部位</div>
          <div class="mt-1 flex flex-wrap gap-1.5">
            <button v-for="p in data.parts" :key="p" class="chip" :class="{ on: part === p }" @click="part = p">{{ p }}</button>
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
            <span class="text-[11px]">0–20</span>
            <span class="ml-1 font-mono text-[11px]" :style="{ color: 'var(--acc2)' }">单件 {{ artId }}</span>
          </div>

          <div class="mt-3 flex items-center justify-between text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>副词条（最多 4 条，共 {{ subTotal }} 段，5★+20 一般 8–9 段）</span>
            <button class="chip !py-0.5 !text-[11px]" @click="resetSub">清空</button>
          </div>
          <div class="mt-1 flex flex-col gap-1.5">
            <div v-for="(v, i) in sub" :key="i" class="flex items-center gap-1.5">
              <SelectBox v-model="v.id" :options="slotOptions(i)" :placeholder="'副词条 ' + (i + 1)"
                         class="min-w-0 flex-1" :min-height="'1.7rem'" wide />
              <input v-model="v.rolls" inputmode="numeric" title="强化段数"
                     class="w-[38px] flex-none rounded-[8px] border px-1 py-1 text-center font-mono text-[11px] outline-none"
                     :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
            </div>
          </div>

          <div class="mt-3 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cmd }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cmd, 'gi')">
            {{ done === 'gi' ? '已复制 ✓' : '复制指令' }}
          </button>

          <div class="mt-3 space-y-1 text-[11.5px] leading-relaxed">
            <p v-if="picked[4]" class="whitespace-pre-line"><span :style="{ color: 'var(--acc)' }">2 件套 </span>{{ picked[4] }}</p>
            <p v-if="picked[5]" class="whitespace-pre-line"><span :style="{ color: 'var(--acc)' }">4 件套 </span>{{ picked[5] }}</p>
          </div>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">格式说明</h2>
        <div class="space-y-1.5 font-mono text-[12px]" :style="{ color: 'var(--dim)' }">
          <p>/give art &lt;单件ID&gt; lv20 &lt;主词条ID&gt; — 指定部位与主词条</p>
          <p>/give art &lt;单件ID&gt; lv20 14001 501201 501061 — 追加副词条 ID</p>
          <p>同一个副词条想多强化一次，可写成 501201,2（逗号后是段数）</p>
          <p>不写主词条 ID 时服务端随机；不带 lv 时默认 0 级。</p>
          <p class="font-sans">单件 ID 已按套装 × 部位取最高星级；4★ 上限 16 级、5★ 上限 20 级。</p>
        </div>
      </section>
    </div>
  </div>
</template>
