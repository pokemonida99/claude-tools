# footage-lyric-mv

現成影片素材＋一首歌 → 歌詞 MV 的 Claude Code skill。流程與注意事項看 `SKILL.md`，實例看 `references/example-haibian.md`。

## 腳本（都在專案資料夾裡執行）

| 檔案 | 用途 |
|---|---|
| `scripts/py <腳本> …` | 用有 librosa／PIL 的 python 跑（下面標 ★ 的都用它） |
| `scripts/topaz_up.sh <原檔夾> <輸出夾>` | 本機 Topaz 逐支放大到 1080p |
| `scripts/shots.sh <素材夾> [門檻]` | 偵測切點（`work/shots/cuts.json`）＋一秒一格總覽圖 |
| `scripts/near.sh <影片> <秒> [每秒格數] [格數]` | 看某個時間點附近的連續畫面 |
| `scripts/song_prep.sh <歌> [人聲] [伴奏]` | 整理音檔、Demucs、whisper、結構分析 |
| `scripts/structure.py` ★ | 人聲段落、速度、音量、重拍進場與全停 |
| `scripts/align.py` ★ | 歌詞逐字時間初稿（whisper 對 `lyrics.txt`） |
| `scripts/spec.py <起> <迄> <圖> [每列秒] [時間檔]` ★ | 人聲頻譜圖＋起音＋字時間，對拍用 |
| `scripts/timing.py` ★ | 初稿＋`song/fix.json` → 定稿、`js/data.js`、抽格時間 |
| `scripts/base.py [--dry]` | 照 `edl.py` 接出底片；檢查跨切點、超長、重複使用 |
| `scripts/base_v.py` | 直式底片（黑底、放大 150% 裁 1080×910） |
| `scripts/glyphs.py [字型]` ★ | 檢查字型缺字 |
| `scripts/cutcheck.sh <影片>` | 每個接點前後各一格的檢查圖 |
| `scripts/send.sh <成片> [MB]` | 720p 傳送版 |
| `scripts/cover_enh.sh <截圖…>` | GPT 把截圖弄清晰＋並排比對圖 |
| `scripts/glyph_sheet.py <歌名> [輸出]` ★ | 字形表（給 GPT 畫標題字時防錯字） |
| `scripts/title_cut.py <綠底圖> <輸出> [框…]` ★ | 手寫標題字去背 |

## 範本（複製到專案再改）

`templates/edl.example.py`（剪接表）、`lyrics.example.txt`、`fix.example.json`、`config.example.js`（疊字設定）、`mv.html`＋`mv.js`（疊加層）、`export.mjs`（出片）、`gen_titles.sh`（標題字提示詞）、`cover_layout.py`（封面排版）。

## 驗證紀錄

2026-12-11 用《陪我去海邊走走》長版的資料重跑：

- `timing.py` 的輸出與原專案定稿逐字相同；`base.py --dry` 的剪接表與原專案相同；疊字抽格與定案成片同一格逐像素比對一致。
- 用三顆鏡頭的小剪接表實際跑過：底片、直式底片、橫直兩版出片、接點檢查圖、傳送版。
- `song_prep.sh` 不給分軌跑過一次（Demucs＋whisper＋結構分析，約 6 分鐘）；`topaz_up.sh` 用 2 秒短片跑過；`shots.sh` 跑過 10 支素材（漏了 2 個柔和的切點，所以流程要求對著總覽圖核對）。
- 封面：`title_cut.py` 的去背結果、`cover_layout.py` 的成品都與原專案的檔案相同；`cover_enh.sh` 只測了比對圖那一半，沒有重新叫 GPT 生圖；`gen_titles.sh` 是原專案的提示詞改成可換歌名，改完沒有重跑。
- 沒有用另一首歌、另一批素材從頭到尾跑過一遍。
