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
  icon: { type: String, default: '' },
  wide: { type: Boolean, default: false }
})

const isChar = computed(() => props.type === 'char')
const gold = computed(() => props.rarity >= 5)

/* 5★ 金 / 4★ 紫，和游戏卡面观感一致 */
const bg = computed(() =>
  gold.value
    ? 'linear-gradient(165deg, #6b4a1c 0%, #a8781f 42%, #d9ac45 100%)'
    : 'linear-gradient(165deg, #33215c 0%, #5b3591 45%, #8f5fd0 100%)'
)
const ring = computed(() => (gold.value ? 'rgba(240,200,120,.55)' : 'rgba(180,140,240,.45)'))
</script>

<template>
  <div
    class="relative flex-none overflow-hidden rounded-[10px]"
    :class="wide ? 'aspect-[4/3] w-full' : 'aspect-[3/4] w-[132px] sm:w-[168px]'"
    :style="{ background: bg, boxShadow: `inset 0 0 0 1px ${ring}` }"
  >
    <!-- 斜向高光 -->
    <div class="pointer-events-none absolute inset-0"
         style="background:linear-gradient(200deg,rgba(255,255,255,.16),transparent 45%)"></div>

    <!-- 立绘 / 图标 -->
    <img v-if="isChar && portrait" :src="portrait" alt=""
         class="absolute inset-0 h-full w-full object-contain object-bottom"
         style="mask-image:linear-gradient(180deg,#000 62%,rgba(0,0,0,.15) 88%,transparent 100%);-webkit-mask-image:linear-gradient(180deg,#000 62%,rgba(0,0,0,.15) 88%,transparent 100%)"
         referrerpolicy="no-referrer" />
    <div v-else-if="icon" class="absolute inset-0 flex items-center justify-center p-[14%] pb-[24%]">
      <img :src="icon" alt="" class="max-h-full max-w-full object-contain" referrerpolicy="no-referrer" />
    </div>

    <!-- 元素 / 命途 角标 -->
    <div v-if="isChar" class="absolute left-1.5 top-1.5 flex flex-col gap-1">
      <img v-if="elemIcon(elem)" :src="elemIcon(elem)" alt="" class="h-[18px] w-[18px] drop-shadow-[0_1px_2px_rgba(0,0,0,.55)]" />
      <i v-if="pathIcon(path)" class="inline-block h-[18px] w-[18px] drop-shadow-[0_1px_2px_rgba(0,0,0,.55)]"
         :style="[maskStyle(pathIcon(path)), { color: '#fff' }]"></i>
    </div>

    <!-- 底部：名字 / 星级 -->
    <div class="absolute inset-x-0 bottom-0"
         style="background:linear-gradient(180deg,transparent,rgba(0,0,0,.22) 40%,rgba(0,0,0,.42))">
      <div class="mx-2 h-px"
           :style="{ background: gold ? 'linear-gradient(90deg,transparent,rgba(255,245,215,.85),transparent)' : 'linear-gradient(90deg,transparent,rgba(235,220,255,.8),transparent)' }"></div>
      <div class="px-1.5 pb-1.5 pt-1 text-center">
        <div class="truncate text-[13px] font-semibold leading-tight text-white"
             style="text-shadow:0 1px 3px rgba(0,0,0,.65)">{{ name }}</div>
        <div class="text-[10px] leading-tight tracking-[.08em]"
             :style="{ color: gold ? '#ffe6a8' : '#e6d4ff', textShadow: '0 1px 2px rgba(0,0,0,.5)' }">
          {{ '★'.repeat(rarity) }}
        </div>
      </div>
    </div>
  </div>
</template>
