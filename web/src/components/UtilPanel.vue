<script setup>
import { ref, computed } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../composables/useCopy'
import { tm } from '../composables/useTextMap'
import charsData from '../data/chars.json'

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
  ['rogue', '模拟宇宙'],
  ['tutorial', '教程'],
  ['challenge', '挑战'],
  ['grid', 'grid'],
  ['message', '手机消息'],
  ['path', '主角命途']
]
const unlockSel = ref('all')
const unlockCmd = computed(() => (unlockSel.value ? `/unlockall ${unlockSel.value}` : ''))

/* /build 装备配置：读取 / save / load */
const buildAct = ref('get')
const buildTarget = ref('all')
const buildName = ref('default')
const buildCmd = computed(() => {
  const a = buildAct.value
  const who = buildTarget.value || 'all'
  if (a === 'get') return `/build ${who}`
  const f = (buildName.value || '').trim().replace(/\s+/g, '_') || 'default'
  return `/build ${a} ${f} ${who}`
})

/* /giveall 参数 */
const GIVE = [
  ['all', '全部'],
  ['materials', '材料'],
  ['valuables', '贵重物品'],
  ['basic', '基础物品'],
  ['lightcones', '光锥'],
  ['relics', '遗器'],
  ['avatars', '角色'],
  ['unlocks', '装饰时装'],
  ['food', '食物'],
  ['pets', '宠物'],
  ['pom', '帕姆时装']
]
const giveSel = ref('all')
const giveCmd = computed(() => (giveSel.value ? `/giveall ${giveSel.value}` : ''))

const wl = ref('6')
const plv = ref(70)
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
      <h2 class="card-h">{{ t('2 · 等级设置') }}</h2>
      <div class="flex flex-wrap items-center gap-2">
        <label class="flex items-center gap-2 text-[13px]">
          <span class="font-mono">/worldlevel</span>
          <select v-model="wl" class="rounded-md px-1.5 py-1 text-[13px]"
                  :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }">
            <option v-for="v in ['0','1','2','3','4','5','6']" :key="v" :value="v">{{ v }}</option>
          </select>
        </label>
        <button class="chip !h-8" :class="{ on: done === 'wl' }" @click="copy('/worldlevel ' + wl, 'wl')">
          {{ done === 'wl' ? t('已复制') : t('复制') }}
        </button>
        <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ t('世界等级（均衡等级）0–6') }}</span>
      </div>
      <div class="mt-2 flex flex-wrap items-center gap-2">
        <label class="flex items-center gap-2 text-[13px]">
          <span class="font-mono">/level</span>
          <input v-model.number="plv" type="number" min="1" max="70"
                 class="w-16 rounded-md px-1.5 py-1 text-center text-[13px] font-mono"
                 :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
        </label>
        <button class="chip !h-8" :class="{ on: done === 'lv' }" @click="copy('/level ' + plv, 'lv')">
          {{ done === 'lv' ? t('已复制') : t('复制') }}
        </button>
        <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ t('账号等级（开拓等级）1–70') }}</span>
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
        <button v-for="[id, zh] in UNLOCK" :key="id" class="chip" :class="{ on: unlockSel === id }"
                @click="unlockSel = id">{{ t(zh) }}</button>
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
        <div>· {{ t('一次只带一个参数，想全开就选「全部」') }}</div>
        <div>· {{ t('rogue 覆盖所有模拟宇宙模式，grid 属版本玩法内容') }}</div>
      </div>
    </section>

    <section class="card self-start md:col-span-2">
      <h2 class="card-h">{{ t('4 · 装备配置 /build') }}</h2>
      <div class="flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: buildAct === 'get' }" @click="buildAct = 'get'">{{ t('读取配置') }}</button>
        <button class="chip" :class="{ on: buildAct === 'save' }" @click="buildAct = 'save'">{{ t('保存 save') }}</button>
        <button class="chip" :class="{ on: buildAct === 'load' }" @click="buildAct = 'load'">{{ t('载入 load') }}</button>
      </div>
      <div class="mt-2 flex flex-wrap items-center gap-1.5">
        <label v-if="buildAct !== 'get'" class="flex items-center gap-1 rounded-[10px] border px-2 py-1"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
          <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('配置名') }}</span>
          <input v-model="buildName" class="w-28 border-0 bg-transparent text-[13px] outline-none"
                 :style="{ color: 'var(--txt)' }" placeholder="default" />
        </label>
        <label class="flex items-center gap-1 rounded-[10px] border px-2 py-1"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
          <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('目标') }}</span>
          <select v-model="buildTarget" class="max-w-[190px] border-0 bg-transparent text-[13px] outline-none"
                  :style="{ color: 'var(--txt)' }">
            <option value="all">{{ t('全部角色') }}</option>
            <option v-for="c in charsData.chars" :key="c.id" :value="String(c.id)">
              {{ tm(c.hash, c.name) }} · {{ c.id }}
            </option>
          </select>
        </label>
      </div>
      <div class="mt-2 rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
           :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
        {{ buildCmd }}
      </div>
      <button class="btn-primary mt-2" @click="copy(buildCmd, 'build')">
        {{ done === 'build' ? t('已复制 ✓') : t('复制配置指令') }}
      </button>
      <div class="mt-2 grid gap-1 text-[11.5px] leading-relaxed" :style="{ color: 'var(--dim)' }">
        <div>· {{ t('配置文件在 data/save/build/player/[uid]/<配置名>.json') }}</div>
        <div>· {{ t('save 会把当前账号的装备存到服务器，load 换回来；配置名别用空格') }}</div>
      </div>
    </section>

    <section class="card self-start md:col-span-2">
      <h2 class="card-h">{{ t('5 · 全量发放 /giveall') }}</h2>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="[id, zh] in GIVE" :key="id" class="chip" :class="{ on: giveSel === id }"
                @click="giveSel = id">{{ t(zh) }}</button>
      </div>
      <div class="mt-2 rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
           :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
        {{ giveCmd }}
      </div>
      <button class="btn-primary mt-2" @click="copy(giveCmd, 'give')">
        {{ done === 'give' ? t('已复制 ✓') : t('复制发放指令') }}
      </button>
      <div class="mt-2 grid gap-1 text-[11.5px] leading-relaxed" :style="{ color: 'var(--dim)' }">
        <div>· {{ t('materials 373 种材料各 1 万，valuables 54 种贵重各 1 万') }}</div>
        <div>· {{ t('basic 是 58 种虚拟币/代币，avatars 会一次解锁全部角色') }}</div>
        <div>· {{ t('unlocks 装饰时装发放后需要重新登录才显示') }}</div>
      </div>
    </section>
  </div>
</template>
