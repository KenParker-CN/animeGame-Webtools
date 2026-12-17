<script setup>
import { ref, computed } from 'vue'
import monster from '../data/monster.json'
import stageData from '../data/stage.json'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'
import { tm } from '../composables/useTextMap'
import { monsterIcons } from '../composables/useIcon'
import GameIcon from '../../../core/components/GameIcon.vue'

const { t } = useI18n()
const { copy, done } = useCopy()

/* ---------- 关卡数据 ---------- */
const STAGE_T_ZH = {
  Mainline: '主线 / 常规', Challenge: '混沌回忆', Cocoon: '凝滞虚影', FarmElement: '历战余响',
  Trial: '试炼', VerseSimulation: '虚境', BoxingClub: '拳赛', TreasureDungeon: '宝箱',
  RogueRelic: '模拟宇宙', RogueChallengeActivity: '模拟宇宙', RogueEndlessActivity: '模拟宇宙',
  PunkLord: '剿灭', FightActivity: '活动战斗', StarFightActivity: '活动战斗',
  Heliobus: '镇伏', LocalLegend: '本地传说', AetherDivide: '以太战线',
  BattleCollege: '战斗教学', ExpeditionBattle: '远征', SummonActivity: '活动',
  FightFest: '活动', TelevisionActivity: '活动', EvolveBuildActivity: '活动',
  GridFightActivity: '活动', ClockParkActivity: '活动', FantasticStory: '活动',
  RealityShowActivity: '活动', FeverTimeActivity: '活动', StrongChallengeActivity: '活动',
  SwordTraining: '活动', FateActivity: '活动', FateRin: '活动', FinalityActivity: '活动',
  ElationActivity: '活动'
}
const SIM_TYPES = ['VerseSimulation', 'RogueRelic', 'RogueChallengeActivity', 'RogueEndlessActivity']
const ACT_TYPES = ['FightFest', 'Heliobus', 'PunkLord', 'TreasureDungeon', 'BoxingClub',
  'LocalLegend', 'ExpeditionBattle', 'FantasticStory', 'StarFightActivity']

const STAGE = []
{
  const hs = stageData.hashes
  for (const seg of stageData.rows.split(';')) {
    if (!seg) continue
    const p = seg.split(',')
    STAGE.push({ id: p[0], h: hs[+p[1]] || '', t: +p[2] || 0, lv: +p[3] || 0 })
  }
}
const STAGE_BY_ID = new Map(STAGE.map(s => [s.id, s]))

function stageName(st) { return st ? tm(st.h, '') : '' }
function stageTypeCN(st) {
  if (!st) return ''
  const n = stageData.types[st.t] || ''
  return STAGE_T_ZH[n] || n
}
function stageLabel(st) { return (stageName(st) || 'Stage ' + st.id) + ' · ' + st.id }

function stageGroup(st) {
  const n = stageData.types[st.t] || ''
  if (n === 'Mainline') return '主线'
  if (n === 'Cocoon') return '凝滞虚影'
  if (n === 'FarmElement') return '历战'
  if (n === 'Challenge') return '混沌'
  if (SIM_TYPES.indexOf(n) >= 0) return '模拟宇宙'
  if (n.indexOf('Activity') >= 0 || ACT_TYPES.indexOf(n) >= 0) return '活动'
  return '其他'
}
const STAGE_GROUPS = ['全部', '主线', '凝滞虚影', '历战', '混沌', '模拟宇宙', '活动', '其他']
const GCOUNT = {}
STAGE.forEach(s => { const g = stageGroup(s); GCOUNT[g] = (GCOUNT[g] || 0) + 1 })

/* ---------- 怪物列表 ---------- */
const TYPENAME = { npc: '场景怪', monster: '战斗怪', prop: '物件' }
const MTPL = new Map(monster.mon.map((r, i) => [String(r[0]), monster.tpl ? monster.tpl[i] : r[0]]))
const mIcons = (id) => monsterIcons(MTPL.get(String(id)), id)
const mq = ref('')
const mtype = ref('全部')

const mrows = computed(() => {
  const key = mq.value.trim().toLowerCase()
  let rows = []
  if (mtype.value !== '战斗怪' && mtype.value !== '物件') rows = rows.concat(monster.npc.map(r => ['npc', r]))
  if (mtype.value !== '场景怪' && mtype.value !== '物件') rows = rows.concat(monster.mon.map(r => ['monster', r]))
  if (mtype.value !== '场景怪' && mtype.value !== '战斗怪') rows = rows.concat(monster.prop.map(r => ['prop', r]))
  if (key) rows = rows.filter(([, r]) => String(r[0]).includes(key) || mname(r).toLowerCase().includes(key))
  rows.sort((a, b) => (a[1][0] - b[1][0]) || a[0].localeCompare(b[0]))
  return rows
})
const mshown = computed(() => mrows.value.slice(0, 400))
const mIdHint = computed(() => {
  const key = mq.value.trim()
  return !mrows.value.length && /^\d{1,12}$/.test(key) ? key : ''
})

function mname(r) { return tm(r[1], r[2]) }

/* ---------- 指令状态 ---------- */
const scene = ref('')
const battle = ref('')
const lv = ref('')
const blv = ref('')
const sameLv = ref(true)
const stageId = ref('')
const stageG = ref('全部')
const hp = ref('')
const x = ref('')
const r = ref('')
const extra = ref('')
const sceneAuto = ref(false)
const heroText = ref('')
const heroType = ref('')
const rightCol = ref(null)

const sceneSt = computed(() => (stageId.value ? STAGE_BY_ID.get(stageId.value) : null))

function toDetail() {
  if (window.innerWidth < 768) rightCol.value && rightCol.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function pickRow(type, row) {
  heroText.value = mname(row) || 'ID ' + row[0]
  heroType.value = TYPENAME[type]
  if (type === 'monster') {
    battle.value = String(row[0])
    autoFillScene()
  } else {
    scene.value = String(row[0])
    sceneAuto.value = false
  }
  toDetail()
}

function autoFillScene() {
  if (!battle.value || scene.value) return
  scene.value = battle.value
  sceneAuto.value = true
}

function onNum(key, v) {
  const clean = String(v).replace(/[^\d]/g, '')
  if (key === 'scene') { scene.value = clean; sceneAuto.value = false }
  if (key === 'battle') { battle.value = clean; autoFillScene() }
  if (key === 'lv') lv.value = clean
  if (key === 'blv') blv.value = clean
  if (key === 'hp') hp.value = clean
  if (key === 'x') x.value = clean
  if (key === 'r') r.value = clean
}

const effBlv = computed(() => (sameLv.value ? lv.value : blv.value))

const cmd = computed(() => {
  if (!scene.value && !battle.value) return ''
  const parts = ['/spawn']
  if (scene.value) {
    parts.push(scene.value)
    if (stageId.value) parts.push('s' + stageId.value)
    if (lv.value) parts.push('lv' + lv.value)
  } else if (stageId.value) {
    parts.push('s' + stageId.value)
  }
  if (battle.value) {
    parts.push(battle.value)
    if (effBlv.value) parts.push('lv' + effBlv.value)
  }
  if (hp.value) parts.push('hp' + hp.value)
  if (x.value) parts.push('x' + x.value)
  if (r.value) parts.push('r' + r.value)
  const ex = extra.value.split(/[/,\s]+/).filter(Boolean)
  if (ex.length) parts.push(ex.join('/'))
  return parts.join(' ')
})

/* ---------- 关卡选择器 ---------- */
const stageQ = ref('')
const dropOpen = ref(false)

function matches(q) {
  const key = (q || '').trim().toLowerCase()
  const g = stageG.value
  const out = []
  for (let i = 0; i < STAGE.length; i++) {
    const s = STAGE[i]
    if (g !== '全部' && stageGroup(s) !== g) continue
    if (!key) { out.push(s); if (out.length >= 40) break; continue }
    const nm = stageName(s)
    if (s.id.startsWith(key) || (nm && nm.toLowerCase().includes(key))) {
      out.push(s)
      if (out.length >= 40) break
    }
  }
  return out
}
const dropRows = computed(() => (dropOpen.value ? matches(stageQ.value) : []))

function setStage(id) {
  stageId.value = id ? String(id) : ''
  const st = stageId.value ? STAGE_BY_ID.get(stageId.value) : null
  stageQ.value = stageId.value ? (st ? stageLabel(st) : stageId.value) : ''
  dropOpen.value = false
}
function onStageInput(e) {
  stageQ.value = e.target.value
  stageId.value = ''
  dropOpen.value = true
}
function onStageKey(e) {
  if (e.key === 'Enter') {
    e.preventDefault()
    const v = stageQ.value.trim()
    if (/^\d{1,9}$/.test(v) && (!matches(v).length || STAGE_BY_ID.has(v))) { setStage(v); return }
    const rows = matches(v)
    if (rows.length) setStage(rows[0].id)
  } else if (e.key === 'Escape') {
    dropOpen.value = false
  } else if (e.key === 'ArrowDown') {
    e.preventDefault()
    const rows = matches(stageQ.value)
    if (rows.length) setStage(rows[0].id)
  }
}

/* ---------- 预设 ---------- */
function clearParams() {
  hp.value = lv.value = blv.value = x.value = r.value = extra.value = ''
  setStage('')
}
</script>

<template>
  <div class="grid gap-3.5 md:h-full md:min-h-0 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 怪物 / 物件') }}</h2>
      <input v-model="mq" class="field" :placeholder="t('搜索名称 / ID（也可直接填 ID）')" />
      <div class="mt-1.5 flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: mtype === '全部' }" @click="mtype = '全部'">{{ t('全部') }}</button>
        <button class="chip" :class="{ on: mtype === '场景怪' }" @click="mtype = '场景怪'">{{ t('场景怪') }} {{ monster.npc.length }}</button>
        <button class="chip" :class="{ on: mtype === '战斗怪' }" @click="mtype = '战斗怪'">{{ t('战斗怪') }} {{ monster.mon.length }}</button>
        <button class="chip" :class="{ on: mtype === '物件' }" @click="mtype = '物件'">{{ t('物件') }} {{ monster.prop.length }}</button>
      </div>

      <div class="mt-2.5 max-h-[34vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="[ty, row] in mshown" :key="ty + row[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="(ty === 'monster' ? battle : scene) === String(row[0])
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pickRow(ty, row)">
          <GameIcon :cands="ty === 'prop' ? [] : mIcons(row[0])" :size="38" bg="transparent">
            <span class="text-[10px] font-medium" :style="{ color: 'var(--dim)' }">{{ t(TYPENAME[ty]).slice(0, 1) }}</span>
          </GameIcon>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ mname(row) || ('ID ' + row[0]) }}</b>
            <em class="block truncate text-[11px] not-italic"
                :style="{ color: ty === 'monster' ? 'var(--acc2)' : 'var(--dim)' }">
              {{ t(TYPENAME[ty]) }} · {{ row[0] }}
            </em>
          </span>
        </button>

        <div v-if="!mrows.length" class="py-5 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配') }}
        </div>
        <button v-if="mIdHint" class="btn-soft mt-1 w-full" @click="scene = mIdHint; sceneAuto = false">
          {{ t('用 ID') }} {{ mIdHint }} {{ t('作场景实体') }}
        </button>
        <div v-if="mrows.length > 400" class="pt-1 text-center text-[12px]" :style="{ color: 'var(--dim)' }">
          {{ t('还有') }} {{ mrows.length - 400 }} {{ t('条，输入关键词缩小范围') }}
        </div>
      </div>
    </section>

    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 主 ID（场景 / 战斗，二选一必填）') }}</h2>

        <div class="mb-2 flex items-center gap-2.5 text-[13px]">
          <template v-if="heroText">
            <GameIcon :cands="mIcons(battle || scene)" :size="54" bg="transparent"></GameIcon>
            <div class="min-w-0">
              <b class="block truncate">{{ heroText }}</b>
              <span class="text-[11px]" :style="{ color: 'var(--acc2)' }">{{ scene || battle }} · {{ t(heroType) }}</span>
            </div>
          </template>
          <span v-else :style="{ color: 'var(--dim)' }">{{ t('← 左边选一个，或直接填 ID') }}</span>
        </div>

        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">
          {{ t('主 ID ①（NpcMonster / Prop 场景实体，或右边 ② 填战斗怪 ID；二选一必填）') }}
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>{{ t('场景') }}</span>
            <input :value="scene" type="number" min="1" :placeholder="t('如 10001')" @input="onNum('scene', $event.target.value)"
                   class="w-28 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
          <span v-if="scene" class="rounded-md px-1.5 py-0.5 text-[10px]"
                :style="sceneAuto
                  ? { background: 'var(--sel)', color: 'var(--acc)' }
                  : { background: 'var(--badge)', color: 'var(--dim)' }">
            {{ sceneAuto ? t('自动 · 复用战斗怪') : t('手动') }}
          </span>
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>lv</span>
            <input :value="lv" type="number" min="1" max="100" :placeholder="t('等级')" @input="onNum('lv', $event.target.value)"
                   class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">
          {{ t('主 ID ② 战斗怪 Monster（① 空着时它就是主 ID；① 有值时它是末尾绑定的战斗模板）') }}
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>{{ t('战斗') }}</span>
            <input :value="battle" type="number" min="1" :placeholder="t('留空则用场景怪自身')" @input="onNum('battle', $event.target.value)"
                   class="w-36 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
          <label class="flex items-center gap-1.5 text-[12px]">
            <input v-model="sameLv" type="checkbox" /> {{ t('等级与场景相同') }}
          </label>
          <label v-if="!sameLv" class="flex items-center gap-1.5 text-[12px]">
            <span>lv</span>
            <input :value="blv" type="number" min="1" max="100" :placeholder="t('战斗等级')" @input="onNum('blv', $event.target.value)"
                   class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
        </div>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('3 · 可选参数（关卡 / 血量 / 数量 / 半径）') }}</h2>

        <div class="mb-1.5 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">
          {{ t('关卡 StageID（可选，拼成 s<StageID>，跟在主 ID 后面）') }}
        </div>
        <div class="mb-2 flex flex-wrap gap-1.5">
          <button v-for="g in STAGE_GROUPS" :key="g" class="chip gap-1" :class="{ on: stageG === g }"
                  @click="stageG = g; dropOpen = true">
            <span>{{ g === '全部' ? t('全部') : t(g) }}</span>
            <span v-if="g !== '全部'" class="text-[10px] opacity-60">{{ GCOUNT[g] || 0 }}</span>
          </button>
        </div>

        <div class="relative">
          <input :value="stageQ" class="field" :placeholder="t('搜关卡名 / StageID，回车确认（只是参数，不影响主 ID）')"
                 @input="onStageInput" @focus="dropOpen = true" @keydown="onStageKey"
                 @blur="setTimeout(() => (dropOpen = false), 160)" />
          <div v-if="dropOpen" class="absolute left-0 right-0 top-[calc(100%+4px)] z-20 max-h-72 overflow-y-auto rounded-[10px] border p-1 shadow-lg"
               :style="{ background: 'var(--panel)', borderColor: 'var(--line)' }">
            <div v-if="!dropRows.length" class="px-2 py-2 text-[12px]" :style="{ color: 'var(--dim)' }">
              {{ t('没找到') }}
            </div>
            <button v-for="s in dropRows" :key="s.id" class="mb-0.5 flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:opacity-80"
                    :style="{ background: 'var(--panel2)' }" @mousedown.prevent="setStage(s.id)">
              <b class="min-w-0 flex-1 truncate text-[12px]">{{ stageName(s) || ('Stage ' + s.id) }}</b>
              <span class="flex-none font-mono text-[11px]" :style="{ color: 'var(--acc2)' }">s{{ s.id }}</span>
              <em class="flex-none text-[10px] not-italic" :style="{ color: 'var(--dim)' }">
                {{ t(stageTypeCN(s)) }}<template v-if="s.lv"> · Lv.{{ s.lv }}</template>
              </em>
            </button>
          </div>
        </div>

        <div v-if="stageId" class="mt-2 flex flex-wrap items-center gap-2 rounded-[10px] px-2.5 py-1.5 text-[12px]"
             :style="{ background: 'var(--panel2)' }">
          <span :style="{ color: 'var(--dim)' }">{{ t('关卡参数') }}</span>
          <b class="font-mono" :style="{ color: 'var(--acc2)' }">s{{ stageId }}</b>
          <span>{{ sceneSt ? (stageName(sceneSt) || '') : t('自定义 ID') }}</span>
          <span v-if="sceneSt && stageTypeCN(sceneSt)" :style="{ color: 'var(--dim)' }">
            {{ t(stageTypeCN(sceneSt)) }}<template v-if="sceneSt.lv"> · Lv.{{ sceneSt.lv }}</template>
          </span>
          <span v-if="!scene && !battle" :style="{ color: '#ff9d7d' }">· {{ t('还要先填主 ID ①/② 才会生成指令') }}</span>
          <button class="ml-auto text-[12px]" :style="{ color: 'var(--dim)' }" :title="t('清除关卡')" @click="setStage('')">✕</button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('其他参数（留空不拼进指令）') }}</div>
        <div class="flex flex-wrap items-center gap-2">
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>hp</span>
            <input :value="hp" type="number" min="0" :placeholder="t('血量(0=锁血)')" @input="onNum('hp', $event.target.value)"
                   class="w-24 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>x</span>
            <input :value="x" type="number" min="1" :placeholder="t('数量')" @input="onNum('x', $event.target.value)"
                   class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
          <label class="flex items-center gap-1.5 text-[12px]">
            <span>r</span>
            <input :value="r" type="number" min="1" :placeholder="t('半径')" @input="onNum('r', $event.target.value)"
                   class="w-14 rounded-md px-1.5 py-1 text-center text-[12px]"
                   :style="{ background: 'var(--input)', color: 'var(--fg)', border: '1px solid var(--line)' }" />
          </label>
        </div>

        <div class="mt-2.5 flex flex-wrap gap-1.5">
          <button class="chip" @click="hp = '0'">{{ t('锁血 hp0') }}</button>
          <button class="chip" @click="lv = '80'">lv80</button>
          <button class="chip" @click="x = '3'">{{ t('x3 群怪') }}</button>
          <button class="chip" @click="clearParams">{{ t('清空参数') }}</button>
        </div>

        <div class="mb-1.5 mt-3 text-[12px] font-medium" :style="{ color: 'var(--dim)' }">{{ t('追加怪物 ID（用 / 或空格分隔，可选）') }}</div>
        <input v-model="extra" class="field" :placeholder="t('如 10002/10003')" />
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('4 · 生成指令') }}</h2>
        <div class="rounded-[10px] p-2.5" :style="{ background: 'var(--panel2)' }">
          <div class="break-all font-mono text-[13px]" data-noi18n>{{ cmd || '—' }}</div>
          <div class="mt-1 flex flex-wrap gap-x-2 text-[11px]" :style="{ color: 'var(--dim)' }">
            <span>{{ t('场景') }} <b>{{ scene || '—' }}</b></span>
            <span>{{ t('战斗') }} <b>{{ battle || t('自身') }}</b></span>
            <span v-if="lv || effBlv">{{ t('等级') }} <b>{{ lv || '-' }}<template v-if="battle && effBlv && effBlv !== lv"> / {{ effBlv }}</template></b></span>
            <span v-if="stageId">{{ t('关卡') }} <b class="font-mono">s{{ stageId }}</b></span>
            <span v-if="x">{{ t('数量') }} <b>{{ x }}</b></span>
          </div>
          <button class="btn-primary mt-2 w-full"
                  :style="!cmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : {}"
                  :disabled="!cmd" @click="copy(cmd)">
            {{ done ? t('已复制') : t('复制 spawn 指令') }}
          </button>
        </div>

        <div class="mt-3 grid gap-1 text-[12px]" :style="{ color: 'var(--dim)' }">
          <div>· {{ t('双 ID 写法：') }}<code class="font-mono">/spawn 10001 lv80 10002 lv80 x3 r10</code></div>
          <div>· {{ t('只填场景：') }}<code class="font-mono">/spawn 10001 lv80 x3</code>（{{ t('用场景怪自己的战斗数据') }}）</div>
          <div>· {{ t('只填战斗：会自动把战斗怪 ID 复用为场景实体 ID，部分怪物可能刷不出来') }}</div>
          <div>· {{ t('关卡是中间参数，前面必须有三选一的主 ID：') }}<code class="font-mono">/spawn 10001 s103201 lv80 10002</code></div>
          <div>· <b>hp0 = {{ t('锁血') }}</b>：{{ t('血量写 0 时怪物会卡在 1% 血量打不死，适合做木桩 / 演示') }}</div>
          <div>· {{ t('并非任意场景 + 战斗组合都合法，配错服务器会报错，先小数量试') }}</div>
        </div>
      </section>
    </div>
  </div>
</template>
