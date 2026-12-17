import { ref } from 'vue'

const done = ref('')
export function useCopy() {
  async function copy(text, tag = 'main') {
    try {
      await navigator.clipboard.writeText(text)
    } catch (e) {
      const ta = document.createElement('textarea')
      ta.value = text
      ta.style.position = 'fixed'
      ta.style.opacity = '0'
      document.body.appendChild(ta)
      ta.select()
      try { document.execCommand('copy') } catch (err) {}
      ta.remove()
    }
    done.value = tag
    setTimeout(() => { if (done.value === tag) done.value = '' }, 1200)
  }
  return { copy, done }
}
