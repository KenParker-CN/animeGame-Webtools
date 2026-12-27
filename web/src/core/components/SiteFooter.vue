<script setup>
import TechStack from './TechStack.vue'

const build = typeof __BUILD__ !== 'undefined' ? __BUILD__ : 'dev'
</script>

<template>
  <footer class="mt-4 flex shrink-0 flex-col items-start gap-2 text-left text-[11.5px] leading-relaxed"
          :style="{ color: 'var(--dim)' }">
    <TechStack />
    <div>
      © 2026 <b :style="{ color: 'var(--txt)' }">HoYo Kit</b> · Made by
      <b :style="{ color: 'var(--txt)' }">豆包</b> × <b :style="{ color: 'var(--txt)' }">Ken</b> ·
      <span :style="{ color: 'var(--acc2)' }">build {{ build }}</span>
    </div>
  </footer>
</template>
