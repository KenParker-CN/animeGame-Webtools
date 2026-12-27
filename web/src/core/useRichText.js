/* 游戏内富文本 → HTML：
   #1[i] + %   → 参数×100 取整（0.18 → 18%）
   #1[f1]/[f2] + % → ×100 后保留 1 / 2 位小数
   #1[i] 不带 %  → 原值取整（10 → 10）
   <unbreak> 只影响排版，直接去掉
   <color=#xxxxxx> 数值染色，统一转成强调色 .num */
export function renderParamText(text, params) {
  let s = String(text == null ? '' : text)
  const P = Array.isArray(params) ? params : []

  s = s.replace(/#(\d+)\[([a-z0-9%]*)\](%?)/gi, (m, n, fmt, pct) => {
    const v = Number(P[Number(n) - 1])
    if (!Number.isFinite(v)) return m
    const f = String(fmt || 'i').toLowerCase()
    const isPct = pct === '%' || f === '%'
    if (isPct) {
      const x = v * 100
      if (f === 'f2') return x.toFixed(2) + '%'
      if (f === 'f1') return x.toFixed(1) + '%'
      return String(Math.round(x)) + '%'
    }
    if (f === 'f1' || f === 'f2') return Number.isInteger(v) ? String(v) : v.toFixed(f === 'f2' ? 2 : 1)
    return String(Number.isInteger(v) ? v : Math.round(v))
  })

  s = s.replace(/<\/?unbreak>/g, '')
  s = s.replace(/<color=#[0-9a-fA-F]{6,8}>/g, '<b class="num">').replace(/<\/color>/g, '</b>')
  s = s.replace(/<icon [^>]*>/g, '')
  s = s.replace(/\\n/g, '\n')
  s = s.replace(/\r/g, '')
  s = s.replace(/\n/g, '<br>')
  return s
}
