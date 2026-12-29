<script setup>
const build = typeof __BUILD__ !== 'undefined' ? __BUILD__ : 'dev'
import { ref, provide, computed, watch, defineAsyncComponent } from 'vue'
import { useTheme } from '../../core/useTheme'
import { SINGLE, OTHER } from '../../core/useBuild'
import GiItemPanel from './components/GiItemPanel.vue'
import GiQuickPanel from './components/GiQuickPanel.vue'
import GiWeaponPanel from './components/GiWeaponPanel.vue'
import GiCharPanel from './components/GiCharPanel.vue'
import GiRelicPanel from './components/GiRelicPanel.vue'
import GiMonsterPanel from './components/GiMonsterPanel.vue'
// 任务库近 4k 条 + 逐段步骤，单独分块，不压首屏
const GiQuestPanel = defineAsyncComponent(() => import('./components/GiQuestPanel.vue'))
import Icon from '../../core/components/Icon.vue'
import SiteFooter from '../../core/components/SiteFooter.vue'
import GiAboutModal from './components/GiAboutModal.vue'
import starrailApp from '../../assets/starrail-app.jpg'

const { dark, toggle } = useTheme()

const TABS = [
  { id: 'char', zh: '角色' },
  { id: 'weapon', zh: '武器' },
  { id: 'relic', zh: '圣遗物' },
  { id: 'item', zh: '物品' },
  { id: 'monster', zh: '怪物' },
  { id: 'quest', zh: '任务' },
  { id: 'quick', zh: '快捷' }
]
const tab = ref(localStorage.getItem('gi-tab') || 'char')
watch(tab, v => localStorage.setItem('gi-tab', v))
const about = ref(false)
const q = ref('')
provide('giSearch', q)

const placeholder = computed(() => TABS.find(t => t.id === tab.value)?.zh || '')
</script>

<template>
  <div class="flex min-h-full flex-col md:h-[100dvh] md:min-h-0 md:overflow-hidden">
    <div class="z-30 shrink-0 border-b backdrop-blur-[14px]"
         :style="{ background: 'var(--header)', borderColor: 'var(--line)' }">
      <header class="mx-auto flex max-w-[1240px] items-center gap-2 px-3 pt-2.5 pb-2 sm:px-5">
        <component :is="SINGLE ? 'h1' : 'a'"
                   :href="SINGLE ? null : '/'"
                   class="m-0 block min-w-0 flex-1 truncate text-[15px] font-semibold tracking-[.5px] no-underline sm:text-[17px]"
                   :style="{ color: 'var(--txt)' }"
                   :title="SINGLE ? null : '返回主页'">
          HoYo <span :style="{ color: 'var(--acc)' }">Kit</span>
        </component>
        <button class="btn-soft inline-flex flex-none items-center gap-1 whitespace-nowrap" title="关于 / 联系方式"
                @click="about = true">
          <Icon name="info" :size="15" />
          <span class="hidden text-[11px] sm:inline">关于</span>
        </button>
        <a v-if="!SINGLE" class="btn-soft inline-flex flex-none items-center gap-1 no-underline" :href="OTHER.hsr"
           title="切换到崩铁版">
          <img :src="starrailApp" alt="崩铁" class="h-[17px] w-[17px] rounded-[5px] object-cover" />
          <span class="hidden text-[11px] sm:inline">崩铁</span>
        </a>
        <button class="btn-soft inline-flex flex-none items-center whitespace-nowrap" :title="dark ? '夜间' : '白夜'" @click="toggle">
          <Icon :name="dark ? 'moon' : 'sun'" :size="15" />
          <span class="ml-1 hidden sm:inline">{{ dark ? '夜间' : '白夜' }}</span>
        </button>
      </header>

      <nav class="mx-auto flex max-w-[1240px] gap-1.5 overflow-x-auto px-3 sm:px-5" style="scrollbar-width:none">
        <button v-for="tb in TABS" :key="tb.id"
                class="flex-none rounded-t-[10px] border border-b-0 px-3.5 py-2 text-[13px] sm:text-[14px]"
                :style="tab === tb.id
                  ? { background: 'var(--panel)', borderColor: 'var(--line)', color: 'var(--acc)', fontWeight: 700 }
                  : { borderColor: 'transparent', color: 'var(--dim)' }"
                @click="tab = tb.id">{{ tb.zh }}</button>
      </nav>
    </div>

    <main class="mx-auto flex w-full max-w-[1240px] min-h-0 flex-1 flex-col gap-2.5 px-3 py-3 sm:px-5">
      <input v-model="q" :placeholder="tab === 'item' ? '搜索物品名 / ID' : tab === 'quick' ? '搜索快捷指令 / 命令' : '搜索' + placeholder + '名 / ID'"
             class="w-full rounded-[12px] border px-3 py-2 text-[13px] outline-none"
             :style="{ borderColor: 'var(--line)', background: 'var(--panel)', color: 'var(--txt)' }" />

      <GiItemPanel v-if="tab === 'item'" class="min-h-0 md:flex-1" />
      <GiQuickPanel v-else-if="tab === 'quick'" class="min-h-0" />
      <GiWeaponPanel v-else-if="tab === 'weapon'" class="min-h-0 md:flex-1" />
      <GiCharPanel v-else-if="tab === 'char'" class="min-h-0 md:flex-1" />
      <GiRelicPanel v-else-if="tab === 'relic'" class="min-h-0 md:flex-1" />
      <GiMonsterPanel v-else-if="tab === 'monster'" class="min-h-0 md:flex-1" />
      <GiQuestPanel v-else-if="tab === 'quest'" class="min-h-0 md:flex-1" />

      <section v-else class="card">
        <h2 class="card-h">{{ placeholder }}</h2>
        <p class="text-[13px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          {{ placeholder }}面板还在接数据，先把物品这条链路跑通。
        </p>
      </section>
    </main>

    <div class="mx-auto w-full max-w-[1240px] shrink-0 px-3 pb-4 sm:px-5"><SiteFooter /></div>
    <GiAboutModal v-if="about" @close="about = false" />
  </div>
</template>
