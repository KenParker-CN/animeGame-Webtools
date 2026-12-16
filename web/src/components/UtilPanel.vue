<script setup>
import { ref, computed } from 'vue'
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

/* /unlockall 参数（顺序与服务器 /help 一致） */
const UNLOCK = [
  ['all', '全部'],
  ['mission', '任务'],
  ['rogue', 'rogue'],
  ['tutorial', '教程'],
  ['challenge', '挑战'],
  ['grid', 'grid'],
  ['message', '手机消息'],
  ['path', '主角命途']
]
const unlock = ref(['mission', 'tutorial', 'path'])
function toggleUnlock(id) {
  if (id === 'all') { unlock.value = unlock.value.includes('all') ? [] : ['all']; return }
  unlock.value = unlock.value.filter(x => x !== 'all')
  unlock.value.includes(id) ? (unlock.value = unlock.value.filter(x => x !== id)) : unlock.value.push(id)
}
const unlockCmd = computed(() => {
  if (!unlock.value.length) return ''
  const order = UNLOCK.map(u => u[0]).filter(k => unlock.value.includes(k))
  return '/unlockall ' + order.join(' ')
})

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

    <section class="card self-start md:col-span-2">
      <h2 class="card-h">{{ t('3 · 一键解锁') }}</h2>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="[id, zh] in UNLOCK" :key="id" class="chip" :class="{ on: unlock.includes(id) }"
                @click="toggleUnlock(id)">{{ t(zh) }}</button>
      </div>
      <div class="mt-2 rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
           :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
        {{ unlockCmd || '—' }}
      </div>
      <button class="btn-primary mt-2" :disabled="!unlockCmd"
              :style="!unlockCmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : {}"
              @click="copy(unlockCmd, 'unlock')">
        {{ done === 'unlock' ? t('已复制 ✓') : t('复制解锁指令') }}
      </button>
      <div class="mt-2 grid gap-1 text-[11.5px] leading-relaxed" :style="{ color: 'var(--dim)' }">
        <div>· {{ t('勾「全部」等于 all，会把下面各项一起放行') }}</div>
        <div>· {{ t('path 解锁主角全部命途，grid / rogue 属版本玩法内容') }}</div>
      </div>
    </section>
  </div>
</template>
