<script setup>
import { ref, defineAsyncComponent } from 'vue'
import TopBar from './components/TopBar.vue'
import CharPanel from './components/CharPanel.vue'
import { useI18n } from './composables/useI18n'

// 面板按需加载：数据（物品 4k 条 / 怪物 3k 条 / 关卡 3w 条）跟着各自的包走，不压首屏
const ItemPanel = defineAsyncComponent(() => import('./components/ItemPanel.vue'))
const RelicPanel = defineAsyncComponent(() => import('./components/RelicPanel.vue'))
const UtilPanel = defineAsyncComponent(() => import('./components/UtilPanel.vue'))
const MonsterPanel = defineAsyncComponent(() => import('./components/MonsterPanel.vue'))
const WarsPanel = defineAsyncComponent(() => import('./components/WarsPanel.vue'))

const { t } = useI18n()
const tab = ref('char')
</script>

<template>
  <TopBar :tab="tab" @update:tab="v => (tab = v)" />

  <main class="mx-auto max-w-[1180px] px-3 pt-3 pb-10 sm:px-4 sm:pt-3.5">
    <CharPanel v-if="tab === 'char'" />
    <ItemPanel v-else-if="tab === 'item'" />
    <RelicPanel v-else-if="tab === 'relic'" />
    <UtilPanel v-else-if="tab === 'util'" />
    <MonsterPanel v-else-if="tab === 'mon'" />
    <WarsPanel v-else-if="tab === 'war'" />

    <footer class="mt-6 flex flex-wrap items-center justify-center gap-2 text-[12px]"
            :style="{ color: 'var(--dim)' }">
      <span>© 2026 LunarCore GM {{ t('指令生成器') }}</span>
      <span>·</span>
      <span>Made by 豆包 × Ken</span>
    </footer>
  </main>
</template>
