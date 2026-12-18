<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useTheme } from '../../../core/useTheme'
import { useCopy } from '../../../core/useCopy'
import { SINGLE, OTHER } from '../../../core/useBuild'
import AboutModal from './AboutModal.vue'
import { TM, TMETA, tmCount, tmProgress, fetchTextMap, clearTextMap, TM_PACKS } from '../composables/useTextMap'

const { t, lang, LANGS, current, setLang } = useI18n()
const { dark, toggle } = useTheme()
const { copy, done } = useCopy()

const props = defineProps({ tab: { type: String, required: true } })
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
const tmMenu = ref(false)
const root = ref(null)
const tmRoot = ref(null)

const hasTM = computed(() => tmCount.value > 0)
const busy = computed(() => tmProgress.value.busy)
const pct = computed(() => {
  const p = tmProgress.value
  if (!p.busy || !p.total) return 0
  return Math.min(100, Math.round((p.got / p.total) * 100))
})
const tmLabel = computed(() => {
  if (busy.value) return pct.value + '%'
  if (hasTM.value) return langShort(TMETA.value.lang)
  return 'TextMap'
})

function langShort(code) { return code === 'CHT' ? '繁' : code === 'EN' ? 'EN' : '中' }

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

function startFetch() {
  tmMenu.value = false
  fetchTextMap(lang.value)
}

function useBuiltin() {
  tmMenu.value = false
  clearTextMap()
}

function onDoc(e) {
  if (menu.value && root.value && !root.value.contains(e.target)) menu.value = false
  if (tmMenu.value && tmRoot.value && !tmRoot.value.contains(e.target)) tmMenu.value = false
}
onMounted(() => document.addEventListener('click', onDoc))
onBeforeUnmount(() => document.removeEventListener('click', onDoc))
</script>

<template>
  <div class="sticky top-0 z-30 border-b backdrop-blur-[14px]"
       :style="{ background: 'var(--header)', borderColor: 'var(--line)' }">
    <header class="flex items-center gap-2 px-3 pt-2.5 pb-2 sm:gap-2.5 sm:px-4 sm:pt-3 sm:pb-2">
      <div class="min-w-0 flex-1">
        <h1 class="m-0 truncate text-[14px] font-semibold tracking-[.5px] sm:text-[17px]">
          LunarCore <span :style="{ color: 'var(--acc)' }">{{ t('GM 指令生成器') }}</span>
        </h1>
      </div>

      <button class="btn-soft inline-flex flex-none items-center gap-1.5" @click="about = true">
        <span class="text-[12px]">ⓘ</span>
        <span class="hidden text-[12px] sm:inline">{{ t('关于') }}</span>
      </button>

      <button class="btn-soft ml-auto hidden flex-none items-center gap-1.5 sm:inline-flex"
              :style="done === 'qq' ? { borderColor: 'var(--ok)' } : {}" @click="copy('1044187771', 'qq')">
        <span class="text-[12px]">{{ done === 'qq' ? '✓' : 'Q' }}</span>
        <span class="font-mono font-semibold" :style="{ color: 'var(--acc)' }">1044187771</span>
      </button>

      <!-- TextMap -->
      <div ref="tmRoot" class="relative flex-none">
        <button class="btn-soft inline-flex items-center gap-1"
                :style="hasTM ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                :title="hasTM ? `${t('名称来自')} ${TMETA.file || 'TextMap'} · ${tmCount} ${t('条')}` : t('从 Dimbreath 拉取 TextMap 名称表')"
                @click.stop="busy ? null : (tmMenu = !tmMenu)">
          <span class="text-[12px]">📥</span>
          <span class="hidden text-[11px] sm:inline">{{ tmLabel }}</span>
          <span v-if="busy" class="h-3 w-3 animate-spin rounded-full border-2 border-current border-t-transparent"></span>
        </button>
        <div v-if="tmMenu"
             class="absolute right-0 top-[calc(100%+8px)] z-50 flex w-[220px] flex-col gap-1 rounded-[14px] border p-2 shadow-xl"
             :style="{ background: 'var(--panel)', borderColor: 'var(--line)' }">
          <div class="px-1 text-[11px]" :style="{ color: 'var(--dim)' }">
            {{ t('名称来源') }}：
            <b :style="{ color: hasTM ? 'var(--ok)' : 'var(--dim)' }">
              {{ hasTM ? `${TMETA.file || 'TextMap'} · ${tmCount} ${t('条')}` : t('内置简体中文') }}
            </b>
          </div>
          <button class="btn-soft mt-1 w-full" @click="startFetch">
            {{ t('拉取') }} {{ LANGS.find(l => l.code === lang)?.label }}{{ t('名称表') }}
          </button>
          <div class="px-1 text-[10px]" :style="{ color: 'var(--dim)' }">
            {{ t('约') }} {{ Math.round((TM_PACKS[lang]?.size || 0) / 1048576) }} MB · {{ t('只缓存用到的名称') }}
          </div>
          <button v-if="hasTM" class="btn-soft w-full" @click="useBuiltin">{{ t('用内置中文名') }}</button>
        </div>
      </div>

      <!-- 语言 -->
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

      <a v-if="!SINGLE" class="btn-soft inline-flex flex-none items-center gap-1 no-underline"
         :href="OTHER.gi" :title="t('切换到原神版')">
        <span class="text-[12px]">🌏</span>
        <span class="hidden text-[11px] sm:inline">{{ t('原神') }}</span>
      </a>

      <button class="btn-soft flex-none" :title="t(dark ? '夜间' : '白夜')" @click="toggle">
        <span class="text-[12px]">{{ dark ? '🌙' : '☀' }}</span>
        <span class="ml-1 hidden sm:inline">{{ t(dark ? '夜间' : '白夜') }}</span>
      </button>
    </header>

    <!-- 拉取进度条 -->
    <div v-if="busy" class="h-0.5 w-full" :style="{ background: 'var(--badge)' }">
      <div class="h-full transition-all" :style="{ width: pct + '%', background: 'var(--ok)' }"></div>
    </div>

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
