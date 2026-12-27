<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  cands: { type: Array, default: () => [] },
  size: { type: [Number, String], default: 28 },
  round: { type: Boolean, default: false },
  bg: { type: String, default: 'transparent' },
  contain: { type: Boolean, default: false },
  imgStyle: { type: Object, default: () => ({}) },
  imgClass: { type: String, default: '' },
  // 传入颜色时用 CSS mask 渲染成单色剪影（适合白色线稿图标）
  tint: { type: String, default: '' }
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
const src = computed(() => (visible.value && !dead.value ? props.cands[i.value] || '' : ''))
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
    <span
      v-if="tint && src"
      class="h-full w-full"
      :style="{
        background: tint,
        maskImage: `url(${src})`, WebkitMaskImage: `url(${src})`,
        maskSize: 'contain', WebkitMaskSize: 'contain',
        maskRepeat: 'no-repeat', WebkitMaskRepeat: 'no-repeat',
        maskPosition: 'center', WebkitMaskPosition: 'center'
      }"
    ></span>
    <img
      v-else-if="src"
      :src="src"
      alt=""
      :style="imgStyle"
      class="h-full w-full"
      :class="[contain ? 'object-contain' : 'object-cover', imgClass]"
      decoding="async"
      referrerpolicy="no-referrer"
      @load="loaded = true"
      @error="onError"
    />
  </span>
</template>
