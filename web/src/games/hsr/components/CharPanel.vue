<script setup>
import { ref, computed, inject } from 'vue'
import data from '../data/chars.json'
import { useI18n } from '../composables/useI18n'
import { useCopy } from '../../../core/useCopy'
import { tm } from '../composables/useTextMap'
import charrx from '../data/charrx.json'
import { gotoItem } from '../composables/useNav'
import { aliasHit, aliasShort, aliasText } from '../composables/useAlias'
import { charIcons, charPortraits, elemIcon, pathIcon, maskStyle } from '../composables/useIcon'
import Stars from './Stars.vue'
import RangeField from '../../../core/components/RangeField.vue'
import ItemCard from './ItemCard.vue'
import GameIcon from '../../../core/components/GameIcon.vue'

const { t } = useI18n()
const { copy, done } = useCopy()

const ELEM_COLOR = {
  物理: '#b9bcc7', 火: '#ff6b4a', 冰: '#6fd0f0', 雷: '#b06bff',
  风: '#38d39f', 量子: '#6b7bff', 虚数: '#ffd84a'
}

const q = inject('getSearch') // 搜索框在 GetPanel 里统一渲染
const sort = ref('id')
const rarity = ref(0)
const elem = ref('')
const path = ref('')
const relItems = computed(() => {
  const r = picked.value && charrx[String(picked.value.id)]
  if (!r) return []
  const out = []
  if (r.r) out.push([r.r, '星魂'])
  if (r.x) out.push([r.x, '奇缘星魂'])
  return out
})

const picked = ref(null)
const rightCol = ref(null)
const team = ref([])

const attrs = ref({ lv: 80, p: 6, e: 6, s: 10 })

const list = computed(() => {
  const key = q.value.trim().toLowerCase()
  let rows = data.chars.filter(c =>
    (rarity.value === 0 || c.rarity === rarity.value) &&
    (!elem.value || data.elems[c.elem] === elem.value) &&
    (!path.value || data.paths[c.path] === path.value) &&
    (!key || cName(c).toLowerCase().includes(key) || c.name.toLowerCase().includes(key) || String(c.id).includes(key) || aliasHit('char', c.id, key))
  )
  if (sort.value === 'rarity') rows = [...rows].sort((a, b) => b.rarity - a.rarity || a.id - b.id)
  else if (sort.value === 'new') rows = [...rows].sort((a, b) => b.id - a.id)
  else rows = [...rows].sort((a, b) => a.id - b.id)
  return rows.slice(0, 300)
})

const avatarCmd = computed(() => {
  if (!picked.value) return ''
  const a = attrs.value
  return `/avatar ${picked.value.id} lv${a.lv} p${a.p} e${a.e} s${a.s}`
})
const lineupCmd = computed(() =>
  team.value.length ? `/lineup ${team.value.map(c => c.id).join(' ')}` : ''
)

function pick(c) {
  picked.value = c
  // 手机单列时，选完直接把视线带到右侧详情
  if (window.innerWidth < 768) rightCol.value && rightCol.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function addTeam() {
  const c = picked.value
  if (!c || team.value.length >= 4 || team.value.some(x => x.id === c.id)) return
  team.value.push(c)
}
function preset(kind) {
  if (kind === 'max') attrs.value = { lv: 80, p: 6, e: 6, s: 10 }
  else if (kind === 'e0') attrs.value = { lv: 80, p: 0, e: 0, s: 10 }
  else attrs.value = { lv: 1, p: 0, e: 0, s: 1 }
}
function cName(c) { return tm(c.hash, c.name) }
function elName(c) { return t(data.elems[c.elem]) }
function pathName(c) { return t(data.paths[c.path]) }
</script>

<template>
  <div class="flex flex-col gap-2.5 md:h-full md:min-h-0">
    <!-- 筛选器：星级 / 属性 / 命途 各占一行 -->
    <div class="flex shrink-0 flex-col gap-1 md:gap-1.5 [&_button.chip]:!h-6 [&_button.chip]:!px-2 [&_button.chip]:!text-[11px]">
      <div class="flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: rarity === 0 }" @click="rarity = 0">{{ t('全部') }}</button>
        <button v-for="r in [5, 4]" :key="r" class="chip" :class="{ on: rarity === r }" @click="rarity = r">
          {{ r }}★
        </button>
      </div>
      <div class="flex flex-wrap gap-1">
        <button class="chip" :class="{ on: elem === '' }" @click="elem = ''">{{ t('全部') }}</button>
        <button v-for="e in data.elems" :key="e" class="chip !px-1.5" :class="{ on: elem === e }"
                :title="t(e)" @click="elem = e">
          <img :src="elemIcon(e)" alt="" class="h-4 w-4" />
        </button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: path === '' }" @click="path = ''">{{ t('全部') }}</button>
        <button v-for="p in data.paths" :key="p" class="chip !gap-1" :class="{ on: path === p }" @click="path = p">
          <i class="inline-block h-3.5 w-3.5 flex-none"
             :style="[maskStyle(pathIcon(p)), { color: path === p ? 'var(--acc)' : 'var(--txt)' }]"></i>
          {{ t(p) }}
        </button>
      </div>
    </div>

    <div class="grid gap-3.5 md:min-h-0 md:flex-1 md:grid-cols-[300px_1fr] xl:grid-cols-[340px_1fr]">
    <!-- 左：选择 -->
    <section class="card flex flex-col md:min-h-0">
      <h2 class="card-h">{{ t('1 · 选择角色') }}</h2>
      <div class="mb-2 flex flex-wrap gap-1.5">
        <button class="chip" :class="{ on: sort === 'id' }" @click="sort = 'id'">{{ t('按ID') }}</button>
        <button class="chip" :class="{ on: sort === 'rarity' }" @click="sort = 'rarity'">{{ t('按星级') }}</button>
        <button class="chip" :class="{ on: sort === 'new' }" @click="sort = 'new'">{{ t('按最新') }}</button>
      </div>
      <div class="mt-2.5 max-h-[38vh] overflow-y-auto pr-0.5 md:min-h-0 md:max-h-none md:flex-1">
        <button v-for="c in list" :key="c.id"
                class="mb-1.5 flex w-full items-center gap-2 rounded-[10px] border px-2.5 py-2 text-left"
                :style="picked && picked.id === c.id
                  ? { borderColor: 'var(--acc)', background: 'var(--sel)' }
                  : { borderColor: 'transparent', background: 'var(--panel2)' }"
                @click="pick(c)">
          <span class="flex w-11 flex-none flex-col items-center gap-0.5">
            <GameIcon :cands="charIcons(c.id)" round :size="30">
              <span class="text-[11px] font-medium" :style="{ color: 'var(--dim)' }">
                {{ t(data.elems[c.elem]).slice(0, 1) }}
              </span>
            </GameIcon>
            <Stars :n="c.rarity" :size="8" :gap="0.5" class="mt-0.5" />
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-[13px] font-medium">{{ cName(c) }}</b>
            <em class="flex items-center gap-1 text-[11px] not-italic" :style="{ color: 'var(--dim)' }" :title="pathName(c)">
              <img v-if="elemIcon(data.elems[c.elem])" :src="elemIcon(data.elems[c.elem])" alt="" class="h-3 w-3 flex-none" />
              <i class="inline-block h-3 w-3 flex-none" :style="[maskStyle(pathIcon(data.paths[c.path])), { color: 'var(--dim)' }]"></i>
            </em>
          </span>
          <span class="flex-none text-[11px]" :style="{ color: 'var(--acc2)' }">{{ c.id }}</span>
        </button>
        <div v-if="!list.length" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('没有匹配的角色') }}
        </div>
      </div>
    </section>

    <!-- 右：属性 / 组队 / 指令 -->
    <div ref="rightCol" class="flex scroll-mt-[120px] flex-col gap-3.5 md:min-h-0 md:overflow-y-auto md:pr-0.5">
      <section class="card">
        <h2 class="card-h">{{ t('2 · 角色属性') }}</h2>
        <div v-if="!picked" class="py-6 text-center text-[13px]" :style="{ color: 'var(--dim)' }">
          {{ t('← 先在左侧选一个角色') }}
        </div>
        <template v-else>
          <div class="flex items-start gap-3">
            <ItemCard type="char" :name="cName(picked)" :rarity="picked.rarity"
                      :elem="data.elems[picked.elem]" :path="data.paths[picked.path]"
                      :portraits="charPortraits(picked.id)"></ItemCard>
            <div class="flex min-w-0 flex-1 flex-col">
            <div class="flex items-center gap-1.5 text-[12px]">
              <span :style="{ color: 'var(--dim)' }">ID</span>
              <span class="font-mono" :style="{ color: 'var(--acc)' }">{{ picked.id }}</span>
            </div>
            <div v-if="aliasText('char', picked.id)" class="mt-1 text-[11px] leading-relaxed" :style="{ color: 'var(--dim)' }">
              {{ t('又名') }}：<span :title="aliasText('char', picked.id)">{{ aliasShort('char', picked.id) }}</span>
            </div>

            <div v-if="relItems.length" class="mt-2 flex flex-wrap items-center gap-1.5">
              <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('相关物品') }}</span>
              <button v-for="ri in relItems" :key="ri[0]" class="chip !h-6 !px-2 text-[11px]"
                      :title="t('点击在物品页查看')" @click="gotoItem(ri[0])">
                {{ t(ri[1]) }}
                <span class="ml-1 font-mono" :style="{ color: 'var(--acc)' }">{{ ri[0] }}</span>
              </button>
            </div>

          <div class="mt-2.5 text-[12px]" :style="{ color: 'var(--dim)' }">{{ t('数值') }}</div>
          <div class="mt-1.5">
            <RangeField v-model="attrs.lv" :min="1" :max="80" label="lv" />
          </div>
          <div class="mt-1.5 flex flex-wrap items-center gap-1.5">
            <label v-for="f in [['p','进阶','进阶（突破）等阶'],['e','星魂','星魂数量'],['s','天赋','天赋等级']]" :key="f[0]"
                   class="flex min-w-0 flex-1 flex-col items-center gap-0.5 rounded-[10px] border px-1 py-1"
                   :title="t(f[2])"
                   :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
              <span class="whitespace-nowrap text-[10px] leading-none" :style="{ color: 'var(--dim)' }">{{ f[1] }}</span>
              <input v-model.number="attrs[f[0]]" type="number" min="0"
                     class="w-full max-w-[56px] border-0 bg-transparent text-center font-mono text-[13px] outline-none"
                     :style="{ color: 'var(--txt)' }" />
            </label>
          </div>
          <div class="mt-2 flex flex-wrap gap-1.5">
            <button class="chip" @click="preset('max')">{{ t('满级满星魂') }}</button>
            <button class="chip" @click="preset('e0')">{{ t('80 级 0 星魂') }}</button>
            <button class="chip" @click="preset('min')">{{ t('1 级初始') }}</button>
          </div>
            </div>
          </div>
        </template>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('4 · 生成指令') }}</h2>
        <div class="rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
             :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
          {{ avatarCmd || '—' }}
        </div>
        <button class="btn-primary mt-2" :disabled="!avatarCmd"
                :style="!avatarCmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : {}"
                @click="copy(avatarCmd, 'avatar')">
          {{ done === 'avatar' ? t('已复制 ✓') : t('复制属性指令') }}
        </button>
      </section>

      <section class="card">
        <h2 class="card-h">{{ t('3 · 组队') }}</h2>
        <div class="flex flex-wrap items-center gap-1.5">
          <button class="chip" @click="addTeam">{{ t('+ 加入队伍') }}</button>
          <button class="chip" @click="team = []">{{ t('清空队伍') }}</button>
          <span class="text-[12px]" :style="{ color: 'var(--dim)' }">{{ team.length }} / 4</span>
        </div>
        <div class="mt-2 flex min-h-[52px] flex-wrap items-center gap-1.5 rounded-[10px] border p-2"
             :style="{ borderColor: 'var(--line)', background: 'var(--panel2)' }">
          <button v-for="(c, i) in team" :key="c.id"
                  class="flex items-center gap-1 rounded-full border py-0.5 pl-0.5 pr-2 text-[12px]"
                  :style="{ borderColor: 'var(--line)', color: 'var(--txt)' }"
                  @click="team.splice(i, 1)">
            <GameIcon :cands="charIcons(c.id)" round :size="20"></GameIcon>
            {{ cName(c) }} ×
          </button>
          <span v-if="!team.length" class="text-[13px]" :style="{ color: 'var(--dim)' }">—</span>
        </div>
        <div class="mt-2 rounded-[10px] border px-3 py-2.5 font-mono text-[13px] break-all"
             :style="{ background: 'var(--cmd-bg)', borderColor: 'var(--line)', color: 'var(--cmd-txt)' }">
          {{ lineupCmd || '—' }}
        </div>
        <button class="btn-primary mt-2" :disabled="!lineupCmd"
                :style="!lineupCmd ? { background: 'var(--badge)', color: 'var(--dim)', cursor: 'not-allowed' } : { background: 'var(--acc2)', color: '#fff' }"
                @click="copy(lineupCmd, 'lineup')">
          {{ done === 'lineup' ? t('已复制 ✓') : t('复制组队指令') }}
        </button>
      </section>
    </div>
    </div>
  </div>
</template>
