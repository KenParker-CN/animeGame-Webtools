<script setup>
import { computed, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'
import Icon from '../../../core/components/Icon.vue'
import { TMETA, tmCount, tmProgress, fetchTextMap, clearTextMap, TM_PACKS } from '../composables/useTextMap'

const emit = defineEmits(['close'])
const { t, lang, LANGS } = useI18n()
const { copy, done } = useCopy()

const hasTM = computed(() => tmCount.value > 0)
const busy = computed(() => tmProgress.value.busy)
const pct = computed(() => {
  const p = tmProgress.value
  if (!p.busy || !p.total) return 0
  return Math.min(100, Math.round((p.got / p.total) * 100))
})
const curLang = computed(() => LANGS.find(l => l.code === lang.value)?.label || lang.value)
const packMB = computed(() => Math.round((TM_PACKS[lang.value]?.size || 0) / 1048576))

function startFetch() {
  if (busy.value) return
  fetchTextMap(lang.value)
}

function onKey(e) { if (e.key === 'Escape') emit('close') }
onMounted(() => document.addEventListener('keydown', onKey))
onBeforeUnmount(() => document.removeEventListener('keydown', onKey))
const LINK = 'underline decoration-dotted'
</script>

<template>
  <Teleport to="body">
  <div class="fixed inset-0 z-[60] flex items-end justify-center bg-black/45 p-0 sm:items-center sm:p-4"
       @click.self="emit('close')">
    <div class="max-h-[86vh] w-full max-w-[460px] overflow-y-auto rounded-t-[18px] border p-4 sm:rounded-[16px]"
         :style="{ background: 'var(--panel)', borderColor: 'var(--line)' }">
      <div class="mb-2.5 flex items-center gap-2">
        <h3 class="m-0 text-[15px] font-semibold">{{ t('关于 / 联系方式') }}</h3>
        <button class="ml-auto rounded-md px-2 py-0.5 text-[13px]" :style="{ color: 'var(--dim)' }"
                @click="emit('close')"><Icon name="close" :size="14" class="mx-auto" /></button>
      </div>

      <div class="mb-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        {{ t('指令集') }}：
        <a :class="LINK" href="https://github.com/Melledy/LunarCore" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }"><b>LunarCore</b></a>
        · <b>Yuuki</b>
      </div>

      <div class="flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">QQ {{ t('群') }}</span>
        <b class="font-mono" :style="{ color: 'var(--acc)' }">1044187771</b>
        <button class="chip ml-auto !h-6 !px-2" :class="{ on: done === 'about' }"
                @click="copy('1044187771', 'about')">
          {{ done === 'about' ? t('已复制') : t('复制群号') }}
        </button>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">{{ t('反馈什么都可以') }}</span>
        <span class="ml-auto" :style="{ color: 'var(--dim)' }">{{ t('指令报错 / 需求 / 加群') }}</span>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">{{ t('在线站点') }}</span>
        <a class="ml-auto truncate text-[12px]" :class="LINK"
           href="https://hoyokit.vercel.app" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">hoyokit.vercel.app</a>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">{{ t('本项目仓库') }}</span>
        <a class="ml-auto truncate text-[12px]" :class="LINK"
           href="https://github.com/KenParker-CN/animeGame-Webtools" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">KenParker-CN/animeGame-Webtools</a>
      </div>

      <div class="mt-1.5 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <div class="flex items-center gap-2">
          <span :style="{ color: 'var(--dim)' }">{{ t('名称映射（TextMap）') }}</span>
          <span class="ml-auto truncate text-[11px]"
                :style="{ color: hasTM ? 'var(--ok)' : 'var(--dim)' }">
            {{ hasTM ? `${TMETA.file || 'TextMap'} · ${tmCount} ${t('条')}` : t('未导入（用内置中文名）') }}
          </span>
        </div>

        <div class="mt-1.5 flex items-center gap-1.5">
          <button class="btn-soft inline-flex flex-none items-center gap-1 whitespace-nowrap !h-6 !px-2 text-[11px]"
                  :style="busy ? { opacity: .7 } : {}" @click="startFetch">
            <Icon name="download" :size="13" />
            <span>{{ busy ? pct + '%' : `${t('拉取')}${curLang}${t('名称表')}` }}</span>
          </button>
          <button v-if="hasTM" class="chip !h-6 !px-2" @click="clearTextMap">{{ t('用内置中文名') }}</button>
          <span class="ml-auto whitespace-nowrap text-[10px]" :style="{ color: 'var(--dim)' }">
            {{ t('约') }} {{ packMB }} MB · {{ t('只缓存用到的名称') }}
          </span>
        </div>

        <div v-if="busy" class="mt-1.5 h-0.5 w-full overflow-hidden rounded-full" :style="{ background: 'var(--badge)' }">
          <div class="h-full transition-all" :style="{ width: pct + '%', background: 'var(--ok)' }"></div>
        </div>
      </div>

      <div class="mt-3 rounded-[10px] px-2.5 py-2 text-[11.5px] leading-relaxed" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
        <b :style="{ color: 'var(--txt)' }">{{ t('数据 / 素材来源') }}</b><br />
        · {{ t('游戏数据表、TextMap') }}：
        <a :class="LINK" href="https://gitlab.com/Dimbreath/turnbasedgamedata" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Dimbreath · turnbasedgamedata</a>、
        <a :class="LINK" href="https://github.com/Mar-7th/StarRailRes" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Mar-7th · StarRailRes</a><br />
        · {{ t('角色 / 道具 / 遗器图标') }}：
        <a :class="LINK" href="https://sr.yatta.moe" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Yatta (sr.yatta.moe)</a>，
        <a :class="LINK" href="https://www.gacha.gg" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">gacha.gg</a><br />
        · {{ t('非官方工具，与原游戏及权利方无关，素材版权归原作者所有') }}
      </div>

      <p class="mt-3 text-center text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
        © 2026 <b>HoYo Kit</b><br />
        Made by <b>豆包</b> × <b>Ken</b>
      </p>
    </div>
  </div>
  </Teleport>
</template>
