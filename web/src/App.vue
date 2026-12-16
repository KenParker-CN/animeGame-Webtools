<script setup>
import { ref } from 'vue'
import TopBar from './components/TopBar.vue'
import CharPanel from './components/CharPanel.vue'
import RelicPanel from './components/RelicPanel.vue'
import LegacyPane from './components/LegacyPane.vue'
import { useI18n } from './composables/useI18n'

const { t } = useI18n()
const tab = ref('char')

const LEGACY = {
  item: { label: '物品', key: 'item' },
  util: { label: '功能', key: 'util' },
  mon: { label: '怪物', key: 'monster' },
  war: { label: '货币战争', key: 'wars' }
}
</script>

<template>
  <TopBar :tab="tab" @update:tab="v => (tab = v)" />

  <main class="mx-auto max-w-[1180px] px-3 pt-3 pb-10 sm:px-4 sm:pt-3.5">
    <CharPanel v-if="tab === 'char'" />
    <RelicPanel v-else-if="tab === 'relic'" />
    <LegacyPane v-else-if="LEGACY[tab]" :tab-key="LEGACY[tab].key" />

    <footer class="mt-6 flex flex-wrap items-center justify-center gap-2 text-[12px]"
            :style="{ color: 'var(--dim)' }">
      <span>© 2026 LunarCore GM {{ t('指令生成器') }}</span>
      <span>·</span>
      <span>Made by 豆包 × Ken</span>
    </footer>
  </main>
</template>
