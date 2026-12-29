<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useTheme } from '../../../core/useTheme'
import { SINGLE, OTHER } from '../../../core/useBuild'
import AboutModal from './AboutModal.vue'
import Icon from '../../../core/components/Icon.vue'
import genshinApp from '../../../assets/genshin-app.jpg'
import { tmCount, fetchTextMap } from '../composables/useTextMap'

const { t, lang, LANGS, current, setLang } = useI18n()
const { dark, toggle } = useTheme()

defineProps({ tab: { type: String, required: true } })
const emit = defineEmits(['update:tab', 'lang'])

const TABS = [
  { id: 'get', zh: '获取' },
  { id: 'util', zh: '功能' },
  { id: 'mon', zh: '生成' },
  { id: 'mission', zh: '任务' },
  { id: 'war', zh: '货币战争' },
  { id: 'tp', zh: '传送' }
]

const menu = ref(false)
const about = ref(false)
const root = ref(null)

const hasTM = computed(() => tmCount.value > 0)

function pick(code) {
  menu.value = false
  const switching = code !== lang.value
  if (switching) {
    setLang(code)
    emit('lang', code)
    // 用户已经在用 TextMap 时，换语言顺带把名称也换成该语言
    if (hasTM.value) fetchTextMap(code)
  }
}

function onDoc(e) {
  if (menu.value && root.value && !root.value.contains(e.target)) menu.value = false
}
onMounted(() => document.addEventListener('click', onDoc))
onBeforeUnmount(() => document.removeEventListener('click', onDoc))
</script>

<template>
  <div class="sticky top-0 z-30 border-b backdrop-blur-[14px]"
       :style="{ background: 'var(--header)', borderColor: 'var(--line)' }">
    <header class="flex items-center gap-2 px-3 pt-2.5 pb-2 sm:gap-2.5 sm:px-4 sm:pt-3 sm:pb-2">
      <div class="min-w-0 flex-1">
        <component :is="SINGLE ? 'h1' : 'a'"
                   :href="SINGLE ? null : '/'"
                   class="m-0 block truncate text-[14px] font-semibold tracking-[.5px] no-underline sm:text-[17px]"
                   :style="{ color: 'var(--txt)' }"
                   :title="SINGLE ? null : t('返回主页')">
          HoYo <span :style="{ color: 'var(--acc)' }">Kit</span>
        </component>
      </div>

      <button class="btn-soft inline-flex flex-none items-center gap-1.5" @click="about = true">
        <Icon name="info" :size="15" />
        <span class="hidden text-[12px] sm:inline">{{ t('关于') }}</span>
      </button>

      <!-- 语言 -->
      <div ref="root" class="relative flex-none">
        <button class="btn-soft inline-flex items-center gap-1.5 font-semibold" @click.stop="menu = !menu">
          <Icon name="globe" :size="15" /><span class="text-[11px] sm:text-[13px]">{{ current.short }}</span>
        </button>
        <div v-if="menu"
             class="absolute right-0 top-[calc(100%+8px)] z-50 flex min-w-[150px] flex-col gap-0.5 rounded-[14px] border p-1.5 shadow-xl"
             :style="{ background: 'var(--panel)', borderColor: 'var(--line)' }">
          <button v-for="l in LANGS" :key="l.code"
                  class="rounded-[10px] px-3 py-[9px] text-left text-[14px] font-semibold"
                  :style="l.code === lang
                    ? { background: 'var(--sel)', color: 'var(--acc)' }
                    : { color: 'var(--txt)' }"
                  @click="pick(l.code)">{{ l.label }}</button>
        </div>
      </div>

      <a v-if="!SINGLE" class="btn-soft inline-flex flex-none items-center gap-1 no-underline"
         :href="OTHER.gi" :title="t('切换到原神版')">
        <img :src="genshinApp" alt="原神" class="h-[17px] w-[17px] rounded-[5px] object-cover" />
        <span class="hidden text-[11px] sm:inline">{{ t('原神') }}</span>
      </a>

      <button class="btn-soft inline-flex flex-none items-center whitespace-nowrap" :title="t(dark ? '夜间' : '白夜')" @click="toggle">
        <Icon :name="dark ? 'moon' : 'sun'" :size="15" />
        <span class="ml-1 hidden sm:inline">{{ t(dark ? '夜间' : '白夜') }}</span>
      </button>
    </header>

    <nav class="flex gap-1.5 overflow-x-auto px-3 sm:px-4" style="scrollbar-width:none">
      <button v-for="tb in TABS" :key="tb.id"
              class="flex-none rounded-t-[10px] border border-b-0 px-3.5 py-2 text-[13px] sm:text-[14px]"
              :style="tab === tb.id
                ? { background: 'var(--panel)', borderColor: 'var(--line)', color: 'var(--acc)', fontWeight: 700 }
                : { borderColor: 'transparent', color: 'var(--dim)' }"
              @click="emit('update:tab', tb.id)">{{ t(tb.zh) }}</button>
    </nav>

    <AboutModal v-if="about" @close="about = false" />
  </div>
</template>
