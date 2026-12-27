<script setup>
import { ref, defineAsyncComponent } from 'vue'
import TopBar from './components/TopBar.vue'
import GetPanel from './components/GetPanel.vue'
import SiteFooter from '../../core/components/SiteFooter.vue'
import { useI18n } from './composables/useI18n'

// 面板按需加载：数据（物品 4k 条 / 怪物 3k 条 / 关卡 3w 条）跟着各自的包走，不压首屏
const UtilPanel = defineAsyncComponent(() => import('./components/UtilPanel.vue'))
const MonsterPanel = defineAsyncComponent(() => import('./components/MonsterPanel.vue'))
const MissionPanel = defineAsyncComponent(() => import('./components/MissionPanel.vue'))
const WarsPanel = defineAsyncComponent(() => import('./components/WarsPanel.vue'))
const TeleportPanel = defineAsyncComponent(() => import('./components/TeleportPanel.vue'))

const { t } = useI18n()
const tab = ref('get')
</script>

<template>
  <div class="md:flex md:h-[100dvh] md:flex-col">
  <TopBar :tab="tab" @update:tab="v => (tab = v)" />

  <main class="mx-auto flex w-full max-w-[1180px] flex-1 min-h-0 flex-col px-3 pt-3 pb-4 sm:px-4 sm:pt-3.5">
    <div class="min-h-0 flex-1 md:overflow-y-auto md:pr-0.5">
      <GetPanel v-if="tab === 'get'" />
      <UtilPanel v-else-if="tab === 'util'" />
      <MonsterPanel v-else-if="tab === 'mon'" />
      <MissionPanel v-else-if="tab === 'mission'" />
      <WarsPanel v-else-if="tab === 'war'" />
      <TeleportPanel v-else-if="tab === 'tp'" />
    </div>

    <SiteFooter />
  </main>
  </div>
</template>
