<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { maskStyle } from '../useMask'

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  options: { type: Array, default: () => [] },   // [{ value, label, icon }]
  placeholder: { type: String, default: '—' },
  emptyText: { type: String, default: '没有可选内容' },
  align: { type: String, default: 'left' },
  maxHeight: { type: String, default: '16rem' },
  minHeight: { type: String, default: '1.85rem' },
  wide: { type: Boolean, default: false }   // 浮层按内容撑宽，避免长词条被截断
})
const emit = defineEmits(['update:modelValue', 'change'])

const open = ref(false)
const hover = ref(null)
const root = ref(null)
const btn = ref(null)
const pos = ref({ left: 0, top: 0, bottom: 0, width: 0, up: false })
const wideMax = computed(() => Math.min(340, (typeof window === 'undefined' ? 380 : window.innerWidth) - 16) + 'px')

const current = computed(() => props.options.find(o => same(o.value, props.modelValue)) || null)
const currentLabel = computed(() => (current.value ? current.value.label : props.placeholder))
const currentIcon = computed(() => (current.value ? current.value.icon || '' : ''))

function same(a, b) {
  if (a === b) return true
  if (a === null || a === undefined || b === null || b === undefined) return false
  return String(a) === String(b)
}
const isSame = same

/* 浮层用 fixed + Teleport 挂在 body，避免被右列的 overflow 容器裁掉 */
function place() {
  const r = btn.value ? btn.value.getBoundingClientRect() : null
  if (!r) return
  const H = window.innerHeight
  const room = H - r.bottom
  const up = room < 240 && r.top > room
  pos.value = {
    left: Math.max(8, Math.min(r.left, window.innerWidth - r.width - 8)),
    top: r.bottom + 4,
    bottom: H - r.top + 4,
    width: r.width,
    up
  }
}

async function toggle() {
  if (!open.value) {
    place()
    await nextTick()
  }
  open.value = !open.value
}
function choose(v) {
  emit('update:modelValue', v)
  emit('change', v)
  open.value = false
}

function onDocClick(e) {
  if (!open.value) return
  if (root.value && root.value.contains(e.target)) return
  const drop = document.getElementById(dropId)
  if (drop && drop.contains(e.target)) return
  open.value = false
}
function onKey(e) {
  if (e.key === 'Escape') open.value = false
}
/* 滚动时跟随按钮重新定位，而不是关闭（点击聚焦本身也可能触发一次滚动） */
function onScroll() { if (open.value) place() }

const dropId = 'sb-' + Math.random().toString(36).slice(2, 9)

onMounted(() => {
  document.addEventListener('click', onDocClick, true)
  document.addEventListener('keydown', onKey)
  window.addEventListener('scroll', onScroll, true)
  window.addEventListener('resize', onScroll)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick, true)
  document.removeEventListener('keydown', onKey)
  window.removeEventListener('scroll', onScroll, true)
  window.removeEventListener('resize', onScroll)
})
</script>

<template>
  <div ref="root" class="relative">
    <button ref="btn" type="button"
            class="flex w-full items-center justify-between gap-1.5 rounded-md px-2 py-1 text-left text-[12px] transition-colors"
            :style="{
              background: 'var(--input)',
              color: modelValue === '' || modelValue === null ? 'var(--dim)' : 'var(--fg)',
              border: '1px solid ' + (open ? 'var(--acc)' : 'var(--line)'),
              minHeight: minHeight
            }"
            @click="toggle">
      <i v-if="currentIcon" class="inline-block h-3.5 w-3.5 flex-none"
         :style="[{ color: modelValue === '' || modelValue === null ? 'var(--dim)' : 'var(--fg)' }, maskStyle(currentIcon)]"></i>
      <span class="min-w-0 flex-1 truncate">{{ currentLabel }}</span>
      <svg class="h-3 w-3 flex-none transition-transform" :class="{ 'rotate-180': open }"
           viewBox="0 0 12 12" fill="none" :style="{ color: 'var(--dim)' }">
        <path d="M2.5 4.5L6 8l3.5-3.5" stroke="currentColor" stroke-width="1.4"
              stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </button>

    <Teleport to="body">
      <transition name="sb">
        <div v-if="open" :id="dropId"
             class="fixed z-[100] overflow-y-auto rounded-lg p-1 shadow-xl"
             :style="{
               background: 'var(--panel)',
               border: '1px solid var(--line)',
               maxHeight: maxHeight,
               left: pos.left + 'px',
               width: wide ? 'max-content' : pos.width + 'px',
               minWidth: wide ? pos.width + 'px' : undefined,
               maxWidth: wide ? wideMax : undefined,
               ...(pos.up ? { bottom: pos.bottom + 'px' } : { top: pos.top + 'px' })
             }">
          <button v-for="o in options" :key="String(o.value)"
                  class="flex w-full items-center gap-1.5 rounded-md px-2 py-1.5 text-left text-[12px] transition-colors"
                  :style="{
                    background: isSame(o.value, modelValue) ? 'var(--sel)' : (hover === o.value ? 'var(--panel2)' : 'transparent'),
                    color: isSame(o.value, modelValue) ? 'var(--acc)' : 'var(--txt)'
                  }"
                  @mouseenter="hover = o.value"
                  @mouseleave="hover = null"
                  @click="choose(o.value)">
            <i v-if="o.icon" class="inline-block h-3.5 w-3.5 flex-none"
               :style="[{ color: isSame(o.value, modelValue) ? 'var(--acc)' : 'var(--txt)' }, maskStyle(o.icon)]"></i>
            <span class="min-w-0 flex-1 truncate">{{ o.label }}</span>
            <svg v-if="isSame(o.value, modelValue)" class="h-3 w-3 flex-none" viewBox="0 0 12 12" fill="none">
              <path d="M2.5 6.2l2.4 2.4L9.5 4" stroke="currentColor" stroke-width="1.6"
                    stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
          <div v-if="!options.length" class="px-2 py-2 text-[12px]" :style="{ color: 'var(--dim)' }">
            {{ emptyText }}
          </div>
        </div>
      </transition>
    </Teleport>
  </div>
</template>

<style scoped>
.sb-enter-active,
.sb-leave-active {
  transition: opacity 0.12s ease, transform 0.12s ease;
}
.sb-enter-from,
.sb-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
