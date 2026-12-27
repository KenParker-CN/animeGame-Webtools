<script setup>
import { onMounted, onBeforeUnmount } from 'vue'
import { useCopy } from '../../../core/useCopy'
import Icon from '../../../core/components/Icon.vue'

const emit = defineEmits(['close'])
const { copy, done } = useCopy()
const LINK = 'underline decoration-dotted'

function onKey(e) { if (e.key === 'Escape') emit('close') }
onMounted(() => document.addEventListener('keydown', onKey))
onBeforeUnmount(() => document.removeEventListener('keydown', onKey))
</script>

<template>
  <Teleport to="body">
  <div class="fixed inset-0 z-[60] flex items-end justify-center bg-black/45 p-0 sm:items-center sm:p-4"
       @click.self="emit('close')">
    <div class="max-h-[86vh] w-full max-w-[460px] overflow-y-auto rounded-t-[18px] border p-4 sm:rounded-[16px]"
         :style="{ background: 'var(--panel)', borderColor: 'var(--line)' }">
      <div class="mb-2.5 flex items-center gap-2">
        <h3 class="m-0 text-[15px] font-semibold">关于 / 联系方式</h3>
        <button class="ml-auto rounded-md px-2 py-0.5 text-[13px]" :style="{ color: 'var(--dim)' }"
                @click="emit('close')"><Icon name="close" :size="14" class="mx-auto" /></button>
      </div>

      <div class="mb-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        指令集：
        <a :class="LINK" href="https://github.com/Grasscutters/Grasscutter" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }"><b>Grasscutter</b></a>
      </div>

      <div class="flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">QQ 群</span>
        <b class="font-mono" :style="{ color: 'var(--acc)' }">1044187771</b>
        <button class="chip ml-auto !h-6 !px-2" :class="{ on: done === 'about' }"
                @click="copy('1044187771', 'about')">
          {{ done === 'about' ? '已复制' : '复制群号' }}
        </button>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">反馈什么都可以</span>
        <span class="ml-auto" :style="{ color: 'var(--dim)' }">指令报错 / 需求 / 加群</span>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">在线站点</span>
        <a class="ml-auto truncate text-[12px]" :class="LINK"
           href="https://hoyokit.vercel.app/gi" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">hoyokit.vercel.app/gi</a>
      </div>

      <div class="mt-1.5 flex items-center gap-2 rounded-[10px] px-2.5 py-2 text-[12px]" :style="{ background: 'var(--panel2)' }">
        <span :style="{ color: 'var(--dim)' }">本项目仓库</span>
        <a class="ml-auto truncate text-[12px]" :class="LINK"
           href="https://github.com/KenParker-CN/animeGame-Webtools" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">KenParker-CN/animeGame-Webtools</a>
      </div>

      <div class="mt-3 rounded-[10px] px-2.5 py-2 text-[11.5px] leading-relaxed" :style="{ background: 'var(--panel2)', color: 'var(--dim)' }">
        <b :style="{ color: 'var(--txt)' }">数据 / 素材来源</b><br />
        · 游戏数据表：
        <a :class="LINK" href="https://gitlab.com/Dimbreath/AnimeGameData" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Dimbreath · AnimeGameData</a>、
        <a :class="LINK" href="https://nanoka.cc" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">nanoka.cc</a><br />
        · 图标：
        <a :class="LINK" href="https://gi.yatta.moe" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Yatta (gi.yatta.moe)</a>，
        <a :class="LINK" href="https://enka.network" target="_blank" rel="noopener"
           :style="{ color: 'var(--acc2)' }">Enka.Network</a><br />
        · 非官方工具，与原游戏及权利方无关，素材版权归原作者所有
      </div>
    </div>
  </div>
  </Teleport>
</template>
