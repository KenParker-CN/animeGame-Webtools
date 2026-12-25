<script setup>
// 统一的内联 SVG 图标：stroke 走 currentColor，尺寸跟随字号/传入 size
defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 14 }
})
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor"
       stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"
       aria-hidden="true" class="flex-none">
    <template v-if="name === 'info'">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11.2v5.6" />
      <circle cx="12" cy="7.7" r="0.95" fill="currentColor" stroke="none" />
    </template>

    <template v-else-if="name === 'globe'">
      <circle cx="12" cy="12" r="9" />
      <path d="M3 12h18" />
      <path d="M12 3c2.6 2.4 4 5.6 4 9s-1.4 6.6-4 9c-2.6-2.4-4-5.6-4-9s1.4-6.6 4-9z" />
    </template>

    <template v-else-if="name === 'sun'">
      <circle cx="12" cy="12" r="4.1" />
      <path d="M12 2.6v2.1M12 19.3v2.1M2.6 12h2.1M19.3 12h2.1" />
      <path d="M5.3 5.3l1.5 1.5M17.2 17.2l1.5 1.5M18.7 5.3l-1.5 1.5M6.8 17.2l-1.5 1.5" />
    </template>

    <template v-else-if="name === 'moon'">
      <path d="M20.2 14.6A8.6 8.6 0 0 1 9.4 3.8a8.6 8.6 0 1 0 10.8 10.8z" />
    </template>

    <template v-else-if="name === 'download'">
      <path d="M12 4.2v9.4" />
      <path d="m8.3 10.2 3.7 3.7 3.7-3.7" />
      <path d="M4.8 18.6h14.4" />
    </template>

    <template v-else-if="name === 'check'">
      <path d="m4.6 12.6 4.6 4.6L19.4 7" />
    </template>

    <template v-else-if="name === 'copy'">
      <rect x="9" y="9" width="10.5" height="10.5" rx="2.4" />
      <path d="M15 6.4A2.4 2.4 0 0 0 12.6 4H6.9A2.4 2.4 0 0 0 4.5 6.4v5.7A2.4 2.4 0 0 0 6.9 14.5" />
    </template>

    <template v-else-if="name === 'close'">
      <path d="m6.2 6.2 11.6 11.6M17.8 6.2 6.2 17.8" />
    </template>

    <template v-else-if="name === 'swap'">
      <path d="M3.8 8.4h13.4" /><path d="m14 5 3.4 3.4L14 11.8" />
      <path d="M20.2 15.6H6.8" /><path d="M10 12.2 6.6 15.6 10 19" />
    </template>
  </svg>
</template>
