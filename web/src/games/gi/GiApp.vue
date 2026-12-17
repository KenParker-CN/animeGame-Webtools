<script setup>
import { ref } from 'vue'
import { useTheme } from '../../core/useTheme'
import { OTHER } from '../../core/useBuild'

const { dark, toggle } = useTheme()
const tab = ref('soon')
</script>

<template>
  <div class="min-h-screen" :style="{ background: 'var(--bg)', color: 'var(--txt)' }">
    <header class="sticky top-0 z-30 border-b backdrop-blur-[14px]"
            :style="{ background: 'var(--header)', borderColor: 'var(--line)' }">
      <div class="mx-auto flex max-w-[1080px] items-center gap-2 px-3 py-2.5 sm:px-5">
        <h1 class="min-w-0 flex-1 truncate text-[15px] font-semibold tracking-[.5px] sm:text-[17px]">
          Grasscutter <span :style="{ color: 'var(--acc)' }">GM 指令生成器</span>
        </h1>
        <button class="btn-soft flex-none" :title="dark ? '夜间' : '白夜'" @click="toggle">
          <span class="text-[12px]">{{ dark ? '🌙' : '☀' }}</span>
        </button>
        <a class="btn-soft flex-none no-underline" :href="OTHER.hsr">
          <span class="text-[12px]">🚄</span>
          <span class="ml-1 hidden text-[12px] sm:inline">崩铁版</span>
        </a>
      </div>
    </header>

    <main class="mx-auto flex max-w-[1080px] flex-col gap-3 px-3 py-4 sm:px-5">
      <section class="card">
        <h2 class="card-h">原神 · 建设中</h2>
        <p class="text-[13px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          这一侧用的是 Grasscutter 的指令体系（<code>/give @id x9999 lv90 r35</code> 这一套），
          和崩铁版不共用面板逻辑，只共用主题、图标与交互组件。
        </p>
        <p class="mt-2 text-[13px] leading-relaxed" :style="{ color: 'var(--dim)' }">
          目前等你确认指令语法与数据源，接入后这里的结构会和崩铁版对齐：左侧选实体，右侧出指令。
        </p>
      </section>

      <section class="card">
        <h2 class="card-h">规划中的面板</h2>
        <div class="flex flex-wrap gap-1.5">
          <span class="chip" v-for="x in ['角色', '武器', '圣遗物', '物品 / 材料', '怪物 / 掉落', '任务', '成就', '世界等级']" :key="x">{{ x }}</span>
        </div>
      </section>
    </main>

    <footer class="mx-auto max-w-[1080px] px-3 pb-6 text-[11px] sm:px-5" :style="{ color: 'var(--dim)' }">
      指令集 Grasscutter · 非官方工具，与原游戏权利方无关
    </footer>
  </div>
</template>
