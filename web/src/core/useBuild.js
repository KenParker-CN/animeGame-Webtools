/* 构建模式：SINGLE=1 时产出单文件（豆包 app 用），此时不显示跨游戏跳转 */
export const SINGLE = __SINGLE__

/* 站内跨游戏链接：多文件构建下两个入口同目录 */
export const OTHER = {
  hsr: './index.html',
  gi: './gi.html'
}
