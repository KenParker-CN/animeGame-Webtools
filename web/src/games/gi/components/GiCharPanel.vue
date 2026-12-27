<script setup>
import { ref, nextTick, computed, inject } from 'vue'
import data from '../data/avatars.json'
import RangeField from '../../../core/components/RangeField.vue'
import GameIcon from '../../../core/components/GameIcon.vue'
import { avatarIcon, elemIcon, regionIcon, weaponTypeIcon } from '../composables/useGiIcon'
import { useCopy } from '../../../core/useCopy'
import weapons from '../data/weapons.json'
import signature from '../data/signature.json'

const { copy, done } = useCopy()

const rightCol = ref(null)
/* 手机单列：选完实体把视线带到右侧详情（与崩铁侧一致） */
function scrollToDetail() {
  if (window.innerWidth >= 768) return
  nextTick(() => requestAnimationFrame(() => {
    const el = rightCol.value
    if (!el) return
    const target = el.getBoundingClientRect().top + window.scrollY - 120
    if (target <= 8) return
    window.scrollTo({ top: target, behavior: 'smooth' })
    // 详情内容撑开后布局会变，稍后再校正一次
    setTimeout(() => {
      if (Math.abs(window.scrollY - target) > 60) window.scrollTo({ top: target })
    }, 420)
  }))
}

const q = inject('giSearch', null) || ref('')
const elem = ref('全部')
const wtype = ref('全部')
const rarity = ref(0)
const picked = ref(null)
const lv = ref(90)
const cons = ref(6)
const talent = ref(10)
const fet = ref(10)

const rows = computed(() => {
  const key = q.value.trim().toLowerCase()
  return data.rows.filter(c =>
    (elem.value === '全部' || c[3] === elem.value) &&
    (wtype.value === '全部' || c[4] === wtype.value) &&
    (rarity.value === 0 || c[2] === rarity.value) &&
    (!key || c[1].toLowerCase().includes(key) || String(c[0]).includes(key))
  )
})

/* “多”是旅行者双子的混合元素，不作为筛选项 */
const elems = computed(() => data.elements.filter(e => e !== '多'))

const lvNum = computed(() => Math.min(90, Math.max(1, parseInt(lv.value, 10) || 90)))
const cNum = computed(() => Math.min(6, Math.max(0, parseInt(cons.value, 10) || 0)))
const tNum = computed(() => Math.min(15, Math.max(0, parseInt(talent.value, 10) || 0)))
const fNum = computed(() => Math.min(10, Math.max(0, parseInt(fet.value, 10) || 0)))
const cmd = computed(() => picked.value ? `/give ${picked.value[0]} lv${lvNum.value} c${cNum.value}` : '')
const mode = ref('give')

/* 专武映射（游戏数据里没有这个字段，靠 signature.json 维护） */
const sigWeapon = computed(() => {
  if (!picked.value) return null
  const wid = signature[String(picked.value[0])]
  if (!wid) return null
  return (weapons.rows || weapons).find(r => r[0] === wid) || null
})
const cur = computed(() => (mode.value === 'avatar' ? extra.value : cmd.value))
const extra = computed(() => picked.value
  ? `/avatar ${picked.value[0]} lv${lvNum.value} c${cNum.value} t${tNum.value} f${fNum.value}`
  : '')
// sp 只能单独发送，和一键拉满的参数混在一起会失效
const spCmd = computed(() => (picked.value ? `/avatar ${picked.value[0]} sp` : ''))

function pick(c) {
  picked.value = c
  scrollToDetail()
}

const ELEM_COLOR = {
  火: '#ef7938', 水: '#3aa5e8', 风: '#5ad2b0', 雷: '#b08ee6',
  草: '#8bc34a', 冰: '#7fd3ee', 岩: '#e0a13c', 多: '#8a8f99'
}
function elemColor(e) { return ELEM_COLOR[e] || '#8a8f99' }
const STAR_COLOR = { 5: '#e0a13c', 4: '#a876d8', 3: '#5a90d0', 2: '#57a877', 1: '#8a8f99' }
function starColor(n) { return STAR_COLOR[n] || STAR_COLOR[1] }
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0 md:flex-row">
    <!-- 左：筛选 + 列表 -->
    <section class="card flex flex-col gap-2 md:min-h-0 md:w-[420px] md:flex-none">
      <h2 class="card-h">1 · 选择角色</h2>

      <div class="flex flex-wrap gap-1.5">
        <button class="chip !flex-none whitespace-nowrap" :class="{ on: elem === '全部' }" @click="elem = '全部'">全部元素</button>
        <button v-for="e in elems" :key="e"
                class="chip !flex-none !px-1.5 items-center whitespace-nowrap" :class="{ on: elem === e }"
                :style="elem === e ? { borderColor: elemColor(e) } : {}"
                :title="e" @click="elem = e">
          <GameIcon v-if="elemIcon(e).length" :cands="elemIcon(e)" :size="18" :tint="'#fff'" :bg="elemColor(e)" round />
          <span v-else class="text-[11px]">{{ e }}</span>
        </button>
      </div>

      <div class="flex flex-wrap gap-1.5">
        <button class="chip !flex-none whitespace-nowrap" :class="{ on: wtype === '全部' }" @click="wtype = '全部'">全部武器</button>
        <button v-for="t in data.types" :key="t" class="chip !flex-none !px-1.5 items-center whitespace-nowrap" :class="{ on: wtype === t }"
                :title="t" @click="wtype = t">
          <GameIcon v-if="weaponTypeIcon(t).length" :cands="weaponTypeIcon(t)" :size="20"
                    :contain="t !== '特殊'" :round="t !== '特殊'"
                    :bg="t === '特殊' ? 'transparent' : 'rgba(70,76,98,.9)'"
                    :imgStyle="{ transform: t === '特殊' ? 'none' : 'scale(.8)' }" />
          <span v-else>{{ t }}</span>
        </button>
      </div>

      <div class="flex gap-1.5">
        <button class="chip" :class="{ on: rarity === 0 }" @click="rarity = 0">全部星级</button>
        <button v-for="r in [5, 4]" :key="r" class="chip" :class="{ on: rarity === r }"
                @click="rarity = r">{{ r }}★</button>
      </div>

      <div class="text-[11px]" :style="{ color: 'var(--dim)' }">
        共 {{ data.rows.length }} 名，筛出 {{ rows.length }} 名
      </div>

      <div class="mt-1 max-h-[38vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="c in rows" :key="c[0]"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked[0] === c[0]
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(c)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="avatarIcon(c[5])" :size="34" round>
              <span class="text-[11px]" :style="{ color: 'var(--dim)' }">{{ c[1].slice(0, 1) }}</span>
            </GameIcon>
            <span class="text-[9px] leading-none" :style="{ color: starColor(c[2]) }">
              {{ '★'.repeat(Math.max(1, Math.min(5, c[2]))) }}
            </span>
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ c[1] }}</b>
            <!-- 元素 / 武器 / 地区 三列固定宽度，逐行对齐 -->
            <em class="flex items-center gap-2 truncate text-[11px] not-italic" :style="{ color: 'var(--dim)' }">
              <span class="inline-flex w-[18px] flex-none items-center justify-center">
                <GameIcon v-if="elemIcon(c[3]).length" :cands="elemIcon(c[3])" :size="15"
                          :tint="'#fff'" :bg="elemColor(c[3])" round />
                <span v-else class="text-[9px]" :style="{ color: elemColor(c[3]) }">{{ c[3] || '—' }}</span>
              </span>
              <span class="inline-flex w-[18px] flex-none items-center justify-center" :title="c[4] || '无武器类型'">
                <GameIcon v-if="weaponTypeIcon(c[4]).length" :cands="weaponTypeIcon(c[4])" :size="17"
                          :contain="c[4] !== '特殊'" :round="c[4] !== '特殊'"
                          :bg="c[4] === '特殊' ? 'transparent' : 'rgba(72,79,104,.92)'"
                          :imgStyle="{ transform: c[4] === '特殊' ? 'none' : 'scale(.9)' }" />
                <span v-else class="text-[9px]" :style="{ color: 'var(--dim)' }">{{ c[4] || '—' }}</span>
              </span>
              <span class="inline-flex w-[18px] flex-none items-center justify-center">
                <GameIcon v-if="c[6]" :cands="regionIcon(c[6])" :size="16" round
                          bg="rgba(58,63,85,.92)" imgClass="!object-contain" />
              </span>
            </em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ c[0] }}</span>
        </button>
        <div v-if="!rows.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          没有匹配的角色
        </div>
      </div>
    </section>

    <!-- 右：等级命座与指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:flex-1 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">2 · 等级命座与指令</h2>

        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          ← 先在左侧选一名角色
        </div>

        <template v-else>
          <div class="flex gap-3">
            <!-- 左列：角色 / 头像 -->
            <div class="flex w-[92px] flex-none flex-col items-center gap-1 rounded-[14px] px-2 py-1.5"
                 :style="{ background: 'var(--panel2)' }">
              <span class="text-[10px]" :style="{ color: 'var(--dim)' }">角色</span>
              <GameIcon :cands="avatarIcon(picked[5])" :size="64" round>
                <span class="text-[16px]" :style="{ color: 'var(--dim)' }">{{ picked[1].slice(0, 1) }}</span>
              </GameIcon>
              <span class="text-[9px] leading-none" :style="{ color: starColor(picked[2]) }">
                {{ '★'.repeat(Math.max(1, Math.min(5, picked[2]))) }}
              </span>
            </div>

            <!-- 右列：名字 / ID / 四项数值 -->
            <div class="flex min-w-0 flex-1 flex-col justify-between gap-1.5">
              <div class="flex flex-wrap items-center gap-x-2 gap-y-1">
                <b class="text-[15px]">{{ picked[1] }}</b>
                <span class="inline-flex items-center gap-1 text-[11px]" :style="{ color: 'var(--dim)' }">
                  <GameIcon v-if="elemIcon(picked[3]).length" :cands="elemIcon(picked[3])" :size="14"
                            :tint="'#fff'" :bg="elemColor(picked[3])" round />
                  <span v-else class="text-[10px]" :style="{ color: elemColor(picked[3]) }">{{ picked[3] || '—' }}</span>
                  {{ picked[4] }}
                  <GameIcon v-if="picked[6]" :cands="regionIcon(picked[6])" :size="16" round
                            bg="rgba(58,63,85,.92)" imgClass="!object-contain" />
                </span>
              </div>

              <div class="text-[12px]">
                <span :style="{ color: 'var(--dim)' }">ID</span>
                <span class="ml-1.5 font-mono" :style="{ color: 'var(--acc)' }">{{ picked[0] }}</span>
              </div>

              <div class="flex flex-wrap items-center gap-x-2 gap-y-1 text-[10px]" :style="{ color: 'var(--dim)' }">
                <RangeField v-model="lv" :min="1" :max="90" label="等级 lv" compact class="w-full" />
                <label class="inline-flex items-center gap-0.5">命座 c
                  <input v-model="cons" inputmode="numeric" class="w-[30px] rounded-[8px] border px-1 py-0.5 text-center font-mono text-[11px] outline-none"
                         :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
                </label>
                <label class="inline-flex items-center gap-0.5">天赋 t
                  <input v-model="talent" inputmode="numeric" class="w-[30px] rounded-[8px] border px-1 py-0.5 text-center font-mono text-[11px] outline-none"
                         :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
                </label>
                <label class="inline-flex items-center gap-0.5">好感 f
                  <input v-model="fet" inputmode="numeric" class="w-[30px] rounded-[8px] border px-1 py-0.5 text-center font-mono text-[11px] outline-none"
                         :style="{ borderColor: 'var(--line)', background: 'var(--input)', color: 'var(--txt)' }" />
                </label>
              </div>
            </div>
          </div>

          <!-- 指令：/give 与 /avatar 二选一，单框显示 -->
          <div class="mt-3 flex items-center gap-2">
            <button class="chip !text-[11px]" :class="{ on: mode === 'give' }" @click="mode = 'give'">/give 发角色</button>
            <button class="chip !text-[11px]" :class="{ on: mode === 'avatar' }" @click="mode = 'avatar'">/avatar 一键拉满</button>
          </div>

          <div class="mt-2 rounded-[10px] border px-3 py-2 font-mono text-[13px] break-all"
               :style="{ borderColor: 'var(--line)', background: 'var(--input)' }">{{ cur }}</div>

          <button class="btn-soft mt-2 w-full" :style="done === 'gi' ? { borderColor: 'var(--ok)', color: 'var(--ok)' } : {}"
                  @click="copy(cur, 'gi')">
            {{ done === 'gi' ? '已复制 ✓' : '复制指令' }}
          </button>

          <div v-if="mode === 'avatar'" class="mt-2 flex items-center gap-2 rounded-[10px] border px-2.5 py-1.5"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
            <span class="flex-none text-[11px]" :style="{ color: 'var(--dim)' }">特殊天赋</span>
            <span class="min-w-0 flex-1 truncate font-mono text-[11px]" :style="{ color: 'var(--acc)' }">{{ spCmd }}</span>
            <button class="btn-soft flex-none !px-2 !py-0.5 text-[11px]" @click="copy(spCmd, 'gi2')">
              {{ done === 'gi2' ? '✓' : '复制' }}
            </button>
          </div>

          <div v-if="sigWeapon" class="mt-2 flex items-center gap-2 rounded-[10px] border px-2.5 py-1.5"
               :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
            <span class="flex-none text-[11px]" :style="{ color: 'var(--dim)' }">专武</span>
            <b class="text-[12px]">{{ sigWeapon[1] }}</b>
            <span class="min-w-0 flex-1 truncate font-mono text-[11px]" :style="{ color: 'var(--acc)' }">/give {{ sigWeapon[0] }} lv90 r5</span>
            <button class="btn-soft flex-none !px-2 !py-0.5 text-[11px]" @click="copy(`/give ${sigWeapon[0]} lv90 r5`, 'gi3')">
              {{ done === 'gi3' ? '✓' : '复制' }}
            </button>
          </div>

          <div class="mt-1.5 text-[11px]" :style="{ color: 'var(--dim)' }">
            {{ mode === 'give'
              ? '/give 给角色或发一个新角色，只带等级与命座。'
              : '/avatar 只对已拥有的角色生效，一次拉满等级/命座/技能/好感；sp（特殊天赋）只能单独发送，先发上面的指令再发这条。' }}
          </div>
        </template>
      </section>

    </div>
  </div>
</template>
