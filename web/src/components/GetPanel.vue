<script setup>
import { ref, computed, defineAsyncComponent, watch } from 'vue'
import { useI18n } from '../composables/useI18n'
import CharPanel from './CharPanel.vue'
import { pendingItem } from '../composables/useNav'

const ItemPanel = defineAsyncComponent(() => import('./ItemPanel.vue'))
const RelicPanel = defineAsyncComponent(() => import('./RelicPanel.vue'))

const { t } = useI18n()

const SUBS = [
  { id: 'char', zh: '角色' },
  { id: 'item', zh: '物品' },
  { id: 'relic', zh: '遗器' }
]

const sub = ref(localStorage.getItem('lc-get-sub') || 'char')
function pick(id) {
  sub.value = id
  localStorage.setItem('lc-get-sub', id)
}
watch(pendingItem, v => { if (v) pick('item') })

const cur = computed(() => (sub.value === 'item' ? ItemPanel : sub.value === 'relic' ? RelicPanel : CharPanel))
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

  <div class="md:min-h-0 md:flex-1">
    <KeepAlive>
      <component :is="cur" />
    </KeepAlive>
  </div>
  </div>
</template>
