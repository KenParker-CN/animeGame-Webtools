<script setup>
import { ref, computed, provide, defineAsyncComponent, watch } from 'vue'
import { useI18n } from '../composables/useI18n'
import CharPanel from './CharPanel.vue'
import { pendingItem } from '../composables/useNav'

const ItemPanel = defineAsyncComponent(() => import('./ItemPanel.vue'))
const RelicPanel = defineAsyncComponent(() => import('./RelicPanel.vue'))

const { t } = useI18n()

const SUBS = [
  { id: 'char', zh: '角色' },
  { id: 'item', zh: '物品' },
  { id: 'lc', zh: '光锥' },
  { id: 'relic', zh: '遗器' }
]

const sub = ref(localStorage.getItem('lc-get-sub') || 'char')

/* 全宽搜索框排在二级 tab 之下，三个子面板共用同一个查询词 */
const q = ref('')
provide('getSearch', q)
const PLACEHOLDER = {
  char: '搜索角色名 / ID',
  item: '搜索物品名 / ID',
  lc: '搜索光锥名 / ID',
  relic: '搜索遗器名 / 套装名 / ID'
}
const ph = computed(() => PLACEHOLDER[sub.value] || PLACEHOLDER.char)
function pick(id) {
  if (sub.value !== id) q.value = ''
  sub.value = id
  localStorage.setItem('lc-get-sub', id)
}
/* 光锥 id 落在 2 万段，从角色页跳过来时直接进光锥页 */
function goto(id) {
  pick(id >= 20000 && id < 24000 ? 'lc' : 'item')
}
watch(pendingItem, v => { if (v) goto(v) })

const cur = computed(() => (sub.value === 'item' || sub.value === 'lc' ? ItemPanel : sub.value === 'relic' ? RelicPanel : CharPanel))
const curProps = computed(() => (sub.value === 'item' || sub.value === 'lc' ? { mode: sub.value } : {}))
</script>

<template>
  <div class="md:flex md:h-full md:min-h-0 md:flex-col">
  <div class="mb-2.5 flex shrink-0 gap-1.5">
    <button v-for="s in SUBS" :key="s.id"
            class="rounded-full border px-3 py-1 text-[12.5px] transition-colors"
            :style="sub === s.id
              ? { background: 'var(--sel)', borderColor: 'var(--acc)', color: 'var(--acc)', fontWeight: 600 }
              : { background: 'transparent', borderColor: 'var(--line)', color: 'var(--dim)' }"
            @click="pick(s.id)">{{ t(s.zh) }}</button>
  </div>
  <input v-model="q" class="field mb-2.5 shrink-0" :placeholder="t(ph)" />

  <div class="md:min-h-0 md:flex-1">
    <KeepAlive>
      <component :is="cur" :key="sub" v-bind="curProps" />
    </KeepAlive>
  </div>
  </div>
</template>
