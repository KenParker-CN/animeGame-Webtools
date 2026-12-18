<script setup>
import { ref, defineAsyncComponent } from 'vue'
import TopBar from './components/TopBar.vue'
import GetPanel from './components/GetPanel.vue'
import { useI18n } from './composables/useI18n'
import { useCopy } from '../../core/useCopy'

// 面板按需加载：数据（物品 4k 条 / 怪物 3k 条 / 关卡 3w 条）跟着各自的包走，不压首屏
const UtilPanel = defineAsyncComponent(() => import('./components/UtilPanel.vue'))
const MonsterPanel = defineAsyncComponent(() => import('./components/MonsterPanel.vue'))
const MissionPanel = defineAsyncComponent(() => import('./components/MissionPanel.vue'))
const WarsPanel = defineAsyncComponent(() => import('./components/WarsPanel.vue'))
const TeleportPanel = defineAsyncComponent(() => import('./components/TeleportPanel.vue'))

const { t } = useI18n()
const { copy, done } = useCopy()
function copyQq(tag) { copy('1044187771', tag) }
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

    <footer class="mt-3 flex shrink-0 flex-col items-center gap-1.5 text-center text-[11.5px] leading-relaxed"
            :style="{ color: 'var(--dim)' }">
      <div class="flex flex-wrap items-center justify-center gap-1.5">
        <span>{{ t('使用反馈 / 问题交流：QQ 群') }}</span>
        <b class="font-mono" :style="{ color: 'var(--acc)' }">1044187771</b>
        <button class="rounded-md px-1.5 py-0.5" :style="{ background: 'var(--badge)' }" @click="copyQq('foot')">
          {{ done === 'foot' ? t('已复制') : t('复制群号') }}
        </button>
      </div>
      <div>© 2026 <b>LunarCore GM {{ t('指令生成器') }}</b> · Made by <b>豆包</b> × <b>Ken</b></div>
      <div class="max-w-[620px]">
        {{ t('指令集') }} <b>LunarCore</b> · <b>Yuuki</b> ·
        {{ t('数据') }} <b>Dimbreath</b> / <b>StarRailRes</b> ·
        {{ t('图标') }} <b>Yatta</b> / <b>gacha.gg</b> ·
        {{ t('非官方工具，与原游戏权利方无关') }}
      </div>
    </footer>
  </main>
  </div>
</template>
