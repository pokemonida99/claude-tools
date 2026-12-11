// 疊加層設定：複製成專案的 js/config.js 再改。時間都是秒，位置都是「畫面高（或寬）的幾成」。
window.CFG = {
  title: '陪我去海邊走走',          // 開頭歌名；不放就留 ''
  credit: 'A4不想上班製作',         // 歌名下面的小字；不放就留 ''
  titleY: 0.27, creditY: 0.39,      // 歌名、小字的高度：挑開頭那顆鏡頭裡空的地方（天空、牆面），不要壓到人
  titleOut: [3.35, 3.8],            // 歌名幾秒開始淡、幾秒淡完：要比第一顆鏡頭切走的時間早
  mark: 'A4', markAlpha: 0.3,       // 左上角的小標記；不放就留 ''
  font: 'fonts/lihsianti-proportional.ttf',   // 歌詞與歌名的字型（粒線體）
  lyricY: 0.875, lyricSize: 0.080,  // 歌詞的高度與字的大小（橫式）
  dream: [[38.9, 48.6], [95.1, 114.9]],   // 夢幻特效（柔光點、星芒、粉藍字）的時間窗，通常放副歌；不要就 []
  fadeOut: 1.3,                     // 結尾收黑花幾秒（收在畫面結束的那一刻）
  // 直式版（node export.mjs … --vert 才會用到）
  vert: {
    top: [['Demo', 92, '#FFFFFF'], ['求歌名', 110, 'rgb(240,197,22)']],   // 上方黑底的標題：[文字, 字級, 顏色]…；不放就 []
    topFont: 'fonts/NotoSerifCJKtc-Black.otf',                            // 思源宋體 Black（不要拿細字硬加粗）
    showTitle: false,               // 直式開頭要不要放歌名（使用者定案：不放，只留小字）
  },
};
