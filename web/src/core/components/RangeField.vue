<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: [Number, String], default: 1 },
  min: { type: Number, default: 1 },
  max: { type: Number, default: 100 },
  label: { type: String, default: '' },
  suffix: { type: String, default: '' },
  compact: { type: Boolean, default: false }
})
const emit = defineEmits(['update:modelValue'])

const val = computed(() => {
  const n = Number(props.modelValue)
  return Number.isFinite(n) ? Math.min(props.max, Math.max(props.min, n)) : props.min
})
const pct = computed(() => {
  const span = Math.max(1, props.max - props.min)
  return ((val.value - props.min) / span) * 100 + '%'
})
function onInput(e) {
  emit('update:modelValue', Number(e.target.value))
}
</script>

<template>
  <label class="flex min-w-0 items-center gap-2" :class="compact ? 'text-[11px]' : 'text-[12px]'">
    <span v-if="label" class="flex-none whitespace-nowrap" :style="{ color: 'var(--dim)' }">{{ label }}</span>
    <input class="range min-w-0 flex-1" type="range" :min="min" :max="max" :value="val"
           :style="{ '--p': pct }" @input="onInput" />
    <b class="flex-none text-right font-mono" :class="compact ? 'w-[34px]' : 'w-[42px]'"
       :style="{ color: 'var(--acc)' }">{{ val }}{{ suffix }}</b>
  </label>
</template>
