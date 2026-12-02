#!/bin/sh
# SVG を PNG にして、目で確かめられるようにする。
# 使い方: render_svg.sh <in.svg> <out.png> [幅（既定は viewBox の幅）]
# 使える道具を順に試す: rsvg-convert → resvg → Chrome / Chromium のヘッドレス → macOS の qlmanage
set -e
in=$1
out=$2
[ -f "$in" ] && [ -n "$out" ] || { echo "usage: render_svg.sh <in.svg> <out.png> [width]" >&2; exit 2; }

# 最初の viewBox="0 0 W H"（svg 要素のもの）から幅と高さを読む。marker などの viewBox は使わない
vb=$(grep -o 'viewBox="[^"]*"' "$in" | head -1 | sed 's/viewBox=//; s/"//g; s/,/ /g')
vw=$(echo "$vb" | awk '{print $3}')
vh=$(echo "$vb" | awk '{print $4}')
[ -n "$vw" ] && [ -n "$vh" ] || { vw=1200; vh=900; }
w=${3:-${vw%.*}}
scale=$(awk -v w="$w" -v vw="$vw" 'BEGIN { printf "%g", w / vw }')

if command -v rsvg-convert >/dev/null 2>&1; then
  rsvg-convert -w "$w" "$in" -o "$out"; exit $?
fi
if command -v resvg >/dev/null 2>&1; then
  resvg -w "$w" "$in" "$out"; exit $?
fi
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium" \
         google-chrome google-chrome-stable chromium chromium-browser; do
  if [ -x "$c" ] || command -v "$c" >/dev/null 2>&1; then
    abs="$(cd "$(dirname "$in")" && pwd)/$(basename "$in")"
    outabs="$(cd "$(dirname "$out")" && pwd)/$(basename "$out")"
    rm -f "$outabs"
    # 窓は viewBox の大きさにし、拡大は倍率で行う（窓だけ広げると、図が左上に元の大きさで写る）
    "$c" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor="$scale" \
      --window-size="${vw%.*},${vh%.*}" --screenshot="$outabs" "file://$abs" >/dev/null 2>&1
    [ -f "$outabs" ] && exit 0
  fi
done
if command -v qlmanage >/dev/null 2>&1; then
  tmp=$(mktemp -d)
  qlmanage -t -s "$w" -o "$tmp" "$in" >/dev/null 2>&1
  mv "$tmp/$(basename "$in").png" "$out" && exit 0
fi
echo "SVG を画像にする道具が見つかりません（rsvg-convert、resvg、Chrome のどれかを入れてください）" >&2
exit 1
