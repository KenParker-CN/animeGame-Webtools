import { ref } from 'vue'

/* 跨面板跳转：设置要看的物品 ID，获取页切到「物品」并自动选中 */
export const pendingItem = ref(0)

export function gotoItem(id) {
  pendingItem.value = id
}
