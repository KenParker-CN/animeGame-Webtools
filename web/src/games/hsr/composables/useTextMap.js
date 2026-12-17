import { ref, shallowRef, computed } from 'vue'

const MAP_KEY = 'lc-textmap'
const META_KEY = 'lc-textmap-meta'

export const TM = shallowRef({})
export const TMETA = ref({})

try { TM.value = JSON.parse(localStorage.getItem(MAP_KEY) || '{}') || {} } catch (e) { TM.value = {} }
try { TMETA.value = JSON.parse(localStorage.getItem(META_KEY) || '{}') || {} } catch (e) { TMETA.value = {} }

export const TM_PACKS = {
  CHS: { file: 'TextMapCHS.json', size: 54499453 },
  CHT: { file: 'TextMapCHT.json', size: 54688762 },
  EN: { file: 'TextMapEN.json', size: 61480598 }
}

export const tmProgress = ref({ got: 0, total: 0, busy: false, err: '' })

/** 游戏富文本标签（<unbreak>987</unbreak>、<color=…>、\n 等）统一剥掉 */
const CLEAN = new Map()
export function stripTags(s) {
  if (!s || s.indexOf('<') < 0) return s
  let v = CLEAN.get(s)
  if (v == null) {
    if (CLEAN.size > 8000) CLEAN.clear()
    v = s.replace(/<[^>]*>/g, '')
    CLEAN.set(s, v)
  }
  return v
}

/** 名称统一入口：TextMap 命中优先，回退内置中文 */
export function tm(hash, zh) {
  if (!hash) return stripTags(zh || '')
  return stripTags(TM.value[String(hash)] || zh || '')
}

export const tmCount = computed(() => Object.keys(TM.value).length)

/** 本工具用到的全部 hash，拉取时只留这些（数据按需加载，避免首屏拖大） */
async function neededHashes() {
  const [chars, items, relics, monster, stage, missions] = await Promise.all([
    import('../data/chars.json'),
    import('../data/items.json'),
    import('../data/relics.json'),
    import('../data/monster.json'),
    import('../data/stage.json'),
    import('../data/missions.json')
  ])
  const set = new Set()
  chars.default.chars.forEach(c => c.hash && set.add(String(c.hash)))
  items.default.items.forEach(it => it[4] && set.add(String(it[4])))
  relics.default.relics.forEach(r => { if (r[8]) set.add(String(r[8])); if (r[9]) set.add(String(r[9])) })
  ;['npc', 'mon', 'prop'].forEach(k => monster.default[k].forEach(r => r[1] && set.add(String(r[1]))))
  stage.default.hashes.forEach(h => set.add(String(h)))
  missions.default.rows.forEach(r => r[1] && set.add(String(r[1])))
  return Array.from(set)
}

function tmUrl(lang) {
  const f = (TM_PACKS[lang] || TM_PACKS.CHS).file
  return 'https://gitlab.com/api/v4/projects/Dimbreath%2Fturnbasedgamedata/repository/files/TextMap%2F' +
    f + '/raw?ref=main'
}

const WORKER = `
self.onmessage = async function (ev) {
  var url = ev.data.url, need = new Set(ev.data.need);
  var RE = /"(\\d{3,25})"\\s*:\\s*"((?:[^"\\\\]|\\\\.)*)"/g;
  try {
    var res = await fetch(url, { cache: "force-cache" });
    if (!res.ok) { self.postMessage({ type: "err", msg: "HTTP " + res.status }); return; }
    var total = +(res.headers.get("content-length") || 0) || ev.data.size || 0;
    var reader = res.body.getReader(), dec = new TextDecoder("utf-8");
    var got = 0, carry = "", out = {}, hit = 0, last = 0, m;
    for (;;) {
      var r = await reader.read();
      if (r.done) break;
      got += r.value.length;
      var text = carry + dec.decode(r.value, { stream: true });
      if (text.length > 800) { carry = text.slice(-800); text = text.slice(0, -800); }
      else { carry = text; text = ""; }
      if (text) {
        RE.lastIndex = 0;
        while ((m = RE.exec(text))) {
          var k = m[1];
          if (need.has(k) && !(k in out)) {
            try { out[k] = JSON.parse('"' + m[2] + '"'); } catch (e) { out[k] = m[2]; }
            hit++;
          }
        }
      }
      if (got - last > 1048576) { last = got; self.postMessage({ type: "progress", got: got, total: total }); }
    }
    self.postMessage({ type: "done", map: out, hit: hit, got: got, total: total });
  } catch (err) {
    self.postMessage({ type: "err", msg: String((err && err.message) || err) });
  }
};
`

let worker = null

export async function fetchTextMap(lang) {
  const code = TM_PACKS[lang] ? lang : 'CHS'
  const pack = TM_PACKS[code]
  cancelFetch()
  tmProgress.value = { got: 0, total: pack.size, busy: true, err: '' }

  const need = await neededHashes()
  if (!tmProgress.value.busy) return

  const url = URL.createObjectURL(new Blob([WORKER], { type: 'text/javascript' }))
  const w = new Worker(url)
  worker = w
  w.onmessage = e => {
    const d = e.data
    if (d.type === 'progress') {
      tmProgress.value = { ...tmProgress.value, got: d.got, total: d.total || pack.size }
      return
    }
    if (d.type === 'err') {
      finish()
      tmProgress.value = { got: 0, total: pack.size, busy: false, err: d.msg }
      return
    }
    TM.value = d.map
    TMETA.value = { file: pack.file + ' · Dimbreath', lang: code, at: Date.now() }
    try {
      localStorage.setItem(MAP_KEY, JSON.stringify(d.map))
      localStorage.setItem(META_KEY, JSON.stringify(TMETA.value))
    } catch (err) {}
    finish()
    tmProgress.value = { got: d.got || pack.size, total: d.total || pack.size, busy: false, err: '' }
  }
  w.onerror = () => {
    finish()
    tmProgress.value = { got: 0, total: pack.size, busy: false, err: 'worker' }
  }
  w.postMessage({ url: tmUrl(code), need, size: pack.size })

  function finish() {
    try { w.terminate() } catch (e) {}
    try { URL.revokeObjectURL(url) } catch (e) {}
    if (worker === w) worker = null
  }
}

export function cancelFetch() {
  if (worker) {
    try { worker.terminate() } catch (e) {}
    worker = null
  }
  if (tmProgress.value.busy) tmProgress.value = { ...tmProgress.value, busy: false }
}

export function clearTextMap() {
  cancelFetch()
  TM.value = {}
  TMETA.value = {}
  try {
    localStorage.removeItem(MAP_KEY)
    localStorage.removeItem(META_KEY)
  } catch (e) {}
  tmProgress.value = { got: 0, total: 0, busy: false, err: '' }
}
