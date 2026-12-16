<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  cands: { type: Array, default: () => [] },
  size: { type: [Number, String], default: 28 },
  round: { type: Boolean, default: false },
  bg: { type: String, default: 'var(--badge)' },
  contain: { type: Boolean, default: false },
  imgStyle: { type: Object, default: () => ({}) }
})

const box = ref(null)
const visible = ref(false)
const i = ref(0)
const loaded = ref(false)
const dead = ref(false)
let io = null

/* 自己控制懒加载：原生 loading="lazy" 在滚动容器里会出现不绘制的问题 */
onMounted(() => {
  if (typeof IntersectionObserver === 'undefined') {
    visible.value = true
    return
  }
  io = new IntersectionObserver(
    (entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        visible.value = true
        if (io) io.disconnect()
        io = null
      }
    },
    { rootMargin: '250px 0px' }
  )
  if (box.value) io.observe(box.value)
})

onBeforeUnmount(() => {
  if (io) io.disconnect()
})

watch(
  () => props.cands,
  () => {
    i.value = 0
    loaded.value = false
    dead.value = false
  }
)

const px = computed(() => (typeof props.size === 'number' ? props.size + 'px' : props.size))
const src = computed(() => (visible.value ? props.cands[i.value] || '' : ''))
const noIcon = computed(() => !props.cands.length || dead.value)

function onError() {
  if (i.value < props.cands.length - 1) i.value++
  else dead.value = true
}
</script>

<template>
  <span
    ref="box"
    class="relative flex flex-none items-center justify-center overflow-hidden"
    :class="round ? 'rounded-full' : 'rounded-[7px]'"
    :style="{ width: px, height: px, background: bg }"
  >
    <slot v-if="noIcon"></slot>
    <img
      v-else-if="src"
      :src="src"
      alt=""
      :style="imgStyle"
      class="h-full w-full transition-opacity duration-150"
      :class="[loaded ? 'opacity-100' : 'opacity-0', contain ? 'object-contain' : 'object-cover']"
      decoding="async"
      referrerpolicy="no-referrer"
      @load="loaded = true"
      @error="onError"
    />
  </span>
</template>
