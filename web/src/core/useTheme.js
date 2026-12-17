import { ref } from 'vue'

const dark = ref(localStorage.getItem('lc-theme') === 'dark')
function apply() {
  document.documentElement.classList.toggle('dark', dark.value)
  document.body.classList.toggle('dark', dark.value)
}
function toggle() {
  dark.value = !dark.value
  localStorage.setItem('lc-theme', dark.value ? 'dark' : 'light')
  apply()
}
apply()
export function useTheme() {
  return { dark, toggle }
}
