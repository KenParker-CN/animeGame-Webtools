<script setup>
import { computed } from 'vue'
import { maskStyle, pathIcon, elemIcon } from '../composables/useIcon'

const props = defineProps({
  type: { type: String, default: 'char' }, // char | lightcone | item
  name: { type: String, default: '' },
  rarity: { type: Number, default: 5 },
  elem: { type: String, default: '' },
  path: { type: String, default: '' },
  portrait: { type: String, default: '' },
  icon: { type: String, default: '' }
})

const isChar = computed(() => props.type === 'char')

/* 稀有度配色，取自游戏卡面主色 */
const PALETTE = {
  5: { solid: '#e3c073', edge: 'rgba(246,222,164,.9)', glow: 'rgba(255,214,130,.28)',
       bg: 'linear-gradient(170deg,#4b3110 0%,#8a6118 38%,#c49a3a 100%)', star: '#ffdf9e' },
  4: { solid: '#b58ae0', edge: 'rgba(214,186,255,.85)', glow: 'rgba(180,140,255,.24)',
       bg: 'linear-gradient(170deg,#2b1b4d 0%,#4a2c7c 40%,#7d51c4 100%)', star: '#e2cdff' },
  3: { solid: '#63a9dd', edge: 'rgba(160,208,245,.85)', glow: 'rgba(120,180,240,.24)',
       bg: 'linear-gradient(170deg,#12293f 0%,#22506f 42%,#3d7ba6 100%)', star: '#cfe6ff' },
  2: { solid: '#61b985', edge: 'rgba(150,220,180,.8)', glow: 'rgba(110,200,150,.2)',
       bg: 'linear-gradient(170deg,#122c22 0%,#215541 42%,#3d8365 100%)', star: '#cdf0dd' },
  1: { solid: '#8d97a3', edge: 'rgba(190,200,210,.7)', glow: 'rgba(150,160,175,.18)',
       bg: 'linear-gradient(170deg,#22262b 0%,#3b4249 45%,#5b646d 100%)', star: '#dfe4ea' }
}
const tone = computed(() => PALETTE[props.rarity] || PALETTE[3])
const bg = computed(() => tone.value.bg)
</script>

<template>
  <div
    class="relative flex-none overflow-hidden rounded-[8px]"
    :class="isChar ? 'aspect-[3/4] w-[136px] sm:w-[172px]' : 'aspect-[3/4] w-[136px] sm:w-[168px]'"
    :style="{
      background: isChar ? '#1b1526' : bg,
      boxShadow: `0 6px 18px -8px rgba(0,0,0,.5), inset 0 0 0 1.5px ${tone.edge}`
    }"
  >
    <!-- 角色：立绘铺满整卡 -->
    <template v-if="isChar">
      <img v-if="portrait" :src="portrait" alt=""
           class="absolute inset-0 h-full w-full object-cover object-top"
           style="transform:scale(1.32);transform-origin:top center"
           referrerpolicy="no-referrer" />
      <!-- 顶部压暗，保证角标可读 -->
      <div class="pointer-events-none absolute inset-x-0 top-0 h-[20%]"
           style="background:linear-gradient(180deg,rgba(0,0,0,.42),transparent)"></div>
      <!-- 底部渐隐 -->
      <div class="pointer-events-none absolute inset-x-0 bottom-0 h-[40%]"
           style="background:linear-gradient(180deg,transparent,rgba(12,8,20,.62) 42%,rgba(12,8,20,.92))"></div>
    </template>

    <!-- 光锥 / 物品：居中卡面 -->
    <div v-else class="absolute inset-0 flex items-center justify-center p-[10%] pb-[26%]">
      <img v-if="icon" :src="icon" alt="" class="max-h-full max-w-full object-contain"
           style="filter:drop-shadow(0 6px 10px rgba(0,0,0,.35))" referrerpolicy="no-referrer" />
    </div>

    <!-- 元素 / 命途 角标 -->
    <div v-if="isChar" class="absolute left-1.5 top-1.5 flex flex-col gap-1"
         style="filter:drop-shadow(0 0 1.5px rgba(255,255,255,.55)) drop-shadow(0 1px 2px rgba(0,0,0,.6))">
      <img v-if="elemIcon(elem)" :src="elemIcon(elem)" alt="" class="h-[20px] w-[20px]" />
      <i v-if="pathIcon(path)" class="inline-block h-[20px] w-[20px]"
         :style="[maskStyle(pathIcon(path)), { color: '#fff' }]"></i>
    </div>

    <!-- 底部信息 -->
    <div class="absolute inset-x-0 bottom-0">
      <div class="px-1.5 pb-1 text-center">
        <div class="truncate text-[15px] font-semibold leading-snug text-white"
             style="text-shadow:0 1px 4px rgba(0,0,0,.8)">{{ name }}</div>
        <div class="text-[10px] leading-tight tracking-[.12em]"
             :style="{ color: tone.star, textShadow: '0 1px 3px rgba(0,0,0,.7)' }">
          {{ '★'.repeat(rarity) }}
        </div>
      </div>
      <!-- 卡底实心色条 -->
      <div class="h-[5px]" :style="{ background: tone.solid, boxShadow: `0 0 10px ${tone.glow}` }"></div>
    </div>
  </div>
</template>
