<script setup>
import { ref, computed, inject } from 'vue'
import RAW from '../data/quick.json'
import { useCopy } from '../../../core/useCopy'

const { copy, done } = useCopy()

const q = inject('giSearch', null) || ref('')
const groups = ref(JSON.parse(JSON.stringify(RAW)))

/* 指令里的 {0} {1} {2} 由卡片内输入框替换 */
function rendered(it) {
  if (!it.v) return it.c
  return it.c.replace(/\{(\d)\}/g, (m, n) => (it.v[n] ?? ''))
}

const view = computed(() => {
  const key = (q.value || '').trim().toLowerCase()
  return groups.value
    .map(g => ({
      g: g.g,
      items: g.items.filter(it => !key || it.t.toLowerCase().includes(key) || rendered(it).toLowerCase().includes(key))
    }))
    .filter(g => g.items.length)
})

const total = computed(() => groups.value.reduce((n, g) => n + g.items.length, 0))
const hit = computed(() => view.value.reduce((n, g) => n + g.items.length, 0))
</script>

<template>
  <div class="flex flex-col gap-2.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-1">
    <div class="text-[11px]" :style="{ color: 'var(--dim)' }">
      共 {{ total }} 条快捷指令，筛选出 {{ hit }} 条 · 点卡片右上角复制，带输入框的可以先改参数
    </div>

    <section v-for="grp in view" :key="grp.g" class="card">
      <h2 class="card-h">{{ grp.g }}</h2>
      <div class="grid gap-2 sm:grid-cols-2">
        <div v-for="it in grp.items" :key="it.t"
             class="min-w-0 overflow-hidden rounded-[10px] border p-2.5"
             :style="{
               borderColor: it.d ? 'rgba(226,88,90,.65)' : 'var(--line)',
               background: 'var(--panel2)'
             }">
          <div class="flex items-start gap-2">
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-1.5 text-[13px] font-semibold">
                <span v-if="it.d" class="flex-none text-[10px]" :style="{ color: '#e2585a' }">危险</span>
                <span class="min-w-0 truncate">{{ it.t }}</span>
              </div>
              <div v-if="it.n" class="mt-0.5 text-[11px] leading-snug" :style="{ color: 'var(--dim)' }">{{ it.n }}</div>
            </div>
            <button class="btn-soft flex-none !px-2 !py-1 text-[11px]"
                    :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                    @click="copy(rendered(it), 'gi')">{{ done === 'gi' ? '✓ 已复制' : '复制' }}</button>
          </div>

          <div v-if="it.v" class="mt-1.5 flex gap-1">
            <input v-for="(vv, vi) in it.v" :key="vi" v-model="it.v[vi]"
                   :placeholder="(it.vt && it.vt[vi]) || ''"
                   class="min-w-0 flex-1 rounded-[8px] border px-2 py-1 font-mono text-[11px] outline-none"
                   :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
          </div>

          <pre class="mt-1.5 max-h-[104px] overflow-auto rounded-[8px] border px-2 py-1.5 font-mono text-[11.5px] leading-relaxed"
               :style="{ borderColor: 'var(--line)', background: 'var(--cmd-bg)', color: 'var(--cmd-txt)' }">{{ rendered(it) }}</pre>
        </div>
      </div>
    </section>

    <div v-if="!view.length" class="card text-[13px]" :style="{ color: 'var(--dim)' }">没有匹配的快捷指令</div>
  </div>
</template>
