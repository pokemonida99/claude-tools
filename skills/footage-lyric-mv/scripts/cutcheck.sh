#!/bin/zsh
# 檢查每個剪接點有沒有混到別的鏡頭：每個接點抽「前一格、接點那一格」兩張並排，全部疊成檢查圖。
# 用法：cutcheck.sh <成片或底片.mp4> [輸出資料夾=work/cuts]     （讀 work/edl.json）
# 看法：每一列左邊應該是上一顆鏡頭的最後一格、右邊是下一顆的第一格；左右如果是同一個畫面，代表接點錯位了一格。
V=$1; O=${2:-work/cuts}; mkdir -p $O; rm -f $O/_c_*.jpg(N) $O/cuts_*.jpg(N)
python3 - "$V" "$O" <<'EOF'
import json, subprocess, sys
V, O = sys.argv[1], sys.argv[2]; E = json.load(open('work/edl.json')); fps = E['fps']
pts = [(round(s['start'] * fps), s['name']) for s in E['shots'][1:]]
for k, (f, name) in enumerate(pts):
    # 兩格：f-1、f。用 select 精準取格（-ss 取格在某些編碼會差一格）
    t0 = max(0, (f - 1) / fps - 1.0)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-ss', f'{t0:.4f}', '-i', V, '-vf',
                    f"select='between(n\\,{round((f - 1) - t0 * fps)}\\,{round(f - t0 * fps)})',scale=480:-2,tile=2x1", '-frames:v', '1', '-q:v', '4', f'{O}/_c_{k:03d}.jpg'], check=True)
    print(f'{k:3d}  {f / fps:8.3f}  → {name}')
EOF
ls $O/_c_*.jpg | awk 'NR%8==1{n++} {print n, $0}' | while read n f; do echo "$f" >> $O/_list_$n.txt; done
for l in $O/_list_*.txt(N); do n=${${l:t:r}#_list_}; fs=($(cat $l)); args=(); for f in $fs; do args+=(-i $f); done
  if (( ${#fs} > 1 )); then ffmpeg -nostdin -y -v error $args -filter_complex "vstack=inputs=${#fs}" -q:v 4 $O/cuts_$(printf %02d $n).jpg; else cp $fs[1] $O/cuts_$(printf %02d $n).jpg; fi; rm $l; done
rm -f $O/_c_*.jpg(N); ls $O/cuts_*.jpg
echo "每張 8 個接點，由上到下的順序就是上面印的編號。"
