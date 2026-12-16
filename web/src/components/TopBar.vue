<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useTheme } from '../composables/useTheme'
import { useCopy } from '../composables/useCopy'

const { t, lang, LANGS, current, setLang } = useI18n()
const { dark, toggle } = useTheme()
const { copy, done } = useCopy()

const props = defineProps({ tab: { type: String, required: true } })
const emit = defineEmits(['update:tab', 'lang'])

const TABS = [
  { id: 'char', zh: '角色' },
  { id: 'item', zh: '物品' },
  { id: 'relic', zh: '遗器' },
  { id: 'util', zh: '功能' },
  { id: 'mon', zh: '怪物' },
  { id: 'war', zh: '货币战争' }
]

const menu = ref(false)
const root = ref(null)
function pick(code) {
  menu.value = false
  if (code === lang.value) return
  setLang(code)
  emit('lang', code)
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
    <header class="flex items-center gap-2.5 px-3 pt-2.5 pb-2 sm:px-4 sm:pt-3 sm:pb-2">
      <div class="flex-none">
        <h1 class="m-0 text-[14px] font-semibold tracking-[.5px] sm:text-[17px]">
          LunarCore <span :style="{ color: 'var(--acc)' }">{{ t('GM 指令生成器') }}</span>
        </h1>
      </div>
      <button class="btn-soft ml-auto hidden items-center gap-1.5 sm:inline-flex"
              :style="done === 'qq' ? { borderColor: 'var(--ok)' } : {}" @click="copy('1044187771', 'qq')">
        <span class="text-[12px]">{{ done === 'qq' ? '✓' : 'Q' }}</span>
        <span class="font-mono font-semibold" :style="{ color: 'var(--acc)' }">1044187771</span>
      </button>
      <div ref="root" class="relative flex-none">
        <button class="btn-soft inline-flex items-center gap-1.5 font-semibold" @click.stop="menu = !menu">
          <span class="text-[12px]">🌐</span><span class="text-[11px] sm:text-[13px]">{{ current.short }}</span>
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
      <button class="btn-soft flex-none" :title="t(dark ? '夜间' : '白夜')" @click="toggle">
        <span class="text-[12px]">{{ dark ? '🌙' : '☀' }}</span>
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
  </div>
</template>
