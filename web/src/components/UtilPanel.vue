<script setup>
import { ref } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../composables/useCopy'

const { t } = useI18n()
const { copy, done } = useCopy()

const QUICK = [
  ['/energy', '充满大招能量'],
  ['/heal', '全体治疗（/h 同义）'],
  ['/refill', '恢复秘技点（/rf 同义）'],
  ['/du reset', '差分宇宙 · 重置进度'],
  ['/du blessall', '差分宇宙 · 全祝福']
]

const wl = ref('6')
const copied = ref('')
function tap(cmd) {
  copy(cmd)
  copied.value = cmd
  setTimeout(() => { if (copied.value === cmd) copied.value = '' }, 1200)
}
</script>

<template>
  <div class="grid gap-3.5 md:grid-cols-2">
    <section class="card self-start">
      <h2 class="card-h">{{ t('1 · 常用指令') }}</h2>
      <div class="mb-2 text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('点一下即复制') }}</div>
      <div class="grid gap-2 sm:grid-cols-2">
        <button v-for="[cmd, desc] in QUICK" :key="cmd"
                class="rounded-[10px] border px-3 py-2 text-left transition"
                :style="copied === cmd
                  ? { borderColor: 'var(--ok)', background: 'var(--sel)' }
                  : { borderColor: 'var(--line)', background: 'var(--panel2)' }"
                @click="tap(cmd)">
          <b class="block text-[13px]">{{ copied === cmd ? t('已复制') : t(desc) }}</b>
          <code class="mt-0.5 block font-mono text-[12px]" :style="{ color: 'var(--acc2)' }">{{ cmd }}</code>
        </button>
      </div>
    </section>

    <section class="card self-start">
      <h2 class="card-h">{{ t('2 · 世界等级') }}</h2>
      <div class="flex flex-wrap items-center gap-2">
        <label class="flex items-center gap-2 text-[13px]">
          <span class="font-mono">/worldlevel</span>
          <select v-model="wl" class="rounded-md px-1.5 py-1 text-[13px]"
                  :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }">
            <option v-for="v in ['0','1','2','3','4','5','6']" :key="v" :value="v">{{ v }}</option>
          </select>
        </label>
        <button class="chip !h-8" :class="{ on: done }" @click="copy('/worldlevel ' + wl)">
          {{ done ? t('已复制') : t('复制') }}
        </button>
      </div>
      <div class="mt-3 grid gap-1 text-[12px]" :style="{ color: 'var(--dim)' }">
        <div>· {{ t('快捷指令：') }}<code class="font-mono">/energy</code> <code class="font-mono">/heal</code>
          <code class="font-mono">/refill</code> <code class="font-mono">/du reset</code> <code class="font-mono">/du blessall</code></div>
        <div>· {{ t('角色属性与组队已移到「角色」页') }}</div>
        <div>· {{ t('具体参数以你服务器 /help 为准') }}</div>
      </div>
    </section>
  </div>
</template>
