/* 构建模式：SINGLE=1 时产出单文件（豆包 app 用），此时不显示跨游戏跳转 */
export const SINGLE = __SINGLE__

/* 站内跨游戏链接：主站入口 + 两个二级页（Vercel cleanUrls 下 /sr、/gi 直达） */
export const OTHER = {
  hsr: '/sr',
  gi: '/gi',
  home: '/'
}
