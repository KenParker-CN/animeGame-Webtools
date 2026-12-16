<script setup>
import { ref } from 'vue'
import TopBar from './components/TopBar.vue'
import CharPanel from './components/CharPanel.vue'
import { useI18n } from './composables/useI18n'

const { t } = useI18n()
const tab = ref('char')

const PENDING = {
  item: '物品',
  relic: '遗器',
  util: '功能',
  mon: '怪物',
  war: '货币战争'
}
</script>

<template>
  <TopBar :tab="tab" @update:tab="v => (tab = v)" />

  <main class="mx-auto max-w-[1180px] px-3 pt-3 pb-16 sm:px-4 sm:pt-3.5">
    <CharPanel v-if="tab === 'char'" />

    <section v-else class="card">
      <h2 class="card-h">{{ t(PENDING[tab]) }}</h2>
      <div class="py-10 text-center">
        <div class="text-[15px] font-semibold">{{ t('正在迁移中') }}</div>
        <div class="mt-1.5 text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('这个面板还在用旧版页面，迁移完会切过来') }}
        </div>
        <a class="btn-soft mt-4 inline-block" href="https://github.com/KenParker-CN/sr-LC-webtools" target="_blank" rel="noopener">
          {{ t('查看旧版') }}
        </a>
      </div>
    </section>

    <footer class="mt-6 flex flex-wrap items-center justify-center gap-2.5 text-[12px]"
            :style="{ color: 'var(--dim)' }">
      <span>© 2026 LunarCore GM {{ t('指令生成器') }}</span>
      <span>·</span>
      <span>Made by 豆包 × Ken</span>
    </footer>
  </main>
</template>
