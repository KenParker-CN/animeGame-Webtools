<script setup>
import { computed } from 'vue'
import { starIcon } from '../composables/useIcon'

/* 游戏内星芒贴图（单颗）拼出 n 星，避免整条贴图缩放后发虚 */
const props = defineProps({
  n: { type: Number, default: 0 },
  size: { type: Number, default: 7 },
  gap: { type: Number, default: 1 }
})
const count = computed(() => Math.max(0, Math.min(5, Math.round(Number(props.n) || 0))))
const src = starIcon(1)
</script>

<template>
  <span class="inline-flex items-center" :style="{ gap: gap + 'px' }">
    <img v-for="i in count" :key="i" :src="src" alt=""
         :style="{ width: size + 'px', height: size + 'px' }" />
  </span>
</template>
