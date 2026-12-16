<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from '../composables/useI18n'

const props = defineProps({ tabKey: { type: String, required: true } })
const { t } = useI18n()
const frame = ref(null)
const failed = ref(false)

// 旧版单页面在 iframe 里接管这些还没迁移的面板；
// 同源时顺手把它的顶栏和 tab 藏掉，只留内容区。
function onload() {
  const el = frame.value
  if (!el) return
  const doc = el.contentDocument
  if (!doc || !doc.querySelector('.pane')) { failed.value = true; return }
  if (!doc.getElementById('__embed')) {
    const st = doc.createElement('style')
    st.id = '__embed'
    st.textContent = 'header,.tabs{display:none!important} main{padding-top:0!important}'
    doc.head.appendChild(st)
  }
  const btn = doc.querySelector(`.tab[data-tab="${props.tabKey}"]`)
  if (btn && !btn.classList.contains('on')) btn.click()
}

onMounted(() => {
  if (!window.fetch) failed.value = true
})
</script>

<template>
  <div>
    <div v-if="failed" class="card p-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
      {{ t('这个面板还在旧版页面里，完整功能请用旧版链接打开') }}
    </div>
    <iframe v-show="!failed" ref="frame" :src="'legacy.html#' + tabKey" class="w-full rounded-[14px] border-0"
            :style="{ height: 'calc(100vh - 132px)', background: 'var(--bg)' }"
            @load="onload"></iframe>
  </div>
</template>
