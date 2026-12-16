import { ref, computed } from 'vue'
import dict from '../i18n/dict.json'

const KEY = 'lc-ui-lang'
const lang = ref(localStorage.getItem(KEY) || 'CHS')

const LANGS = [
  { code: 'CHS', label: '简体中文', short: '中' },
  { code: 'CHT', label: '繁體中文', short: '繁' },
  { code: 'EN', label: 'English', short: 'EN' }
]

function t(zh) {
  const d = dict[lang.value]
  return (d && d[zh]) || zh
}

function setLang(code) {
  lang.value = LANGS.some(l => l.code === code) ? code : 'CHS'
  localStorage.setItem(KEY, lang.value)
  document.documentElement.lang =
    lang.value === 'CHT' ? 'zh-Hant' : lang.value === 'EN' ? 'en' : 'zh-Hans'
}

setLang(lang.value)

export function useI18n() {
  return {
    lang,
    LANGS,
    t,
    setLang,
    tpl: (zh, ...args) => args.reduce((s, a) => s.replace('%s', a), t(zh)),
    current: computed(() => LANGS.find(l => l.code === lang.value) || LANGS[0])
  }
}
