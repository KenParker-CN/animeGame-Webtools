<template>
  <div ref="root" class="relative">
    <button type="button"
            class="flex w-full items-center justify-between gap-1.5 rounded-md px-2 py-1 text-left text-[12px] transition-colors"
            :style="{
              background: 'var(--input)',
              color: modelValue === '' || modelValue === null ? 'var(--dim)' : 'var(--fg)',
              border: '1px solid ' + (open ? 'var(--acc)' : 'var(--line)'),
              minHeight: minHeight
            }"
            @click="toggle">
      <span class="min-w-0 flex-1 truncate">{{ currentLabel }}</span>
      <svg class="h-3 w-3 flex-none transition-transform" :class="{ 'rotate-180': open }"
           viewBox="0 0 12 12" fill="none" :style="{ color: 'var(--dim)' }">
        <path d="M2.5 4.5L6 8l3.5-3.5" stroke="currentColor" stroke-width="1.4"
              stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </button>

    <transition name="sb">
      <div v-if="open"
           class="absolute z-50 mt-1 w-full overflow-y-auto rounded-lg p-1 shadow-xl"
           :style="{
             background: 'var(--panel)',
             border: '1px solid var(--line)',
             maxHeight: maxHeight,
             [align === 'right' ? 'right' : 'left']: 0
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
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  options: { type: Array, default: () => [] },   // [{ value, label }]
  placeholder: { type: String, default: '—' },
  emptyText: { type: String, default: '没有可选内容' },
  align: { type: String, default: 'left' },
  maxHeight: { type: String, default: '16rem' },
  minHeight: { type: String, default: '1.85rem' }
})
const emit = defineEmits(['update:modelValue', 'change'])

const open = ref(false)
const hover = ref(null)
const root = ref(null)

const currentLabel = computed(() => {
  const hit = props.options.find(o => same(o.value, props.modelValue))
  return hit ? hit.label : props.placeholder
})

function same(a, b) {
  if (a === b) return true
  if (a === null || a === undefined || b === null || b === undefined) return false
  return String(a) === String(b)
}
const isSame = same

function toggle() { open.value = !open.value }
function choose(v) {
  emit('update:modelValue', v)
  emit('change', v)
  open.value = false
}

function onDocClick(e) {
  if (root.value && !root.value.contains(e.target)) open.value = false
}
function onKey(e) {
  if (e.key === 'Escape') open.value = false
}

onMounted(() => {
  document.addEventListener('click', onDocClick, true)
  document.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick, true)
  document.removeEventListener('keydown', onKey)
})
</script>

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
