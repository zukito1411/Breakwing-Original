#!/usr/bin/env bash
# Export the checked-in BreakwingG+ master at each target device density.
# Requires ImageMagick 7. Run with bash scripts/build-launcher-icons.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
icon=public/pwa-512x512.png
[[ "$(magick identify -format '%wx%h' "$icon")" == 512x512 ]]
export_png() {
  magick "$icon" -resize "$1" -strip "PNG24:$2"
}
export_png 192 public/pwa-192x192.png
export_png 180 public/apple-touch-icon.png
# Keep the wing tips inside the PWA maskable icon's 80% safe circle.
matte='#01014E'
magick "$icon" -resize 368x368 -gravity center -background "$matte" -extent 512x512 \
  -strip PNG24:public/pwa-maskable-512x512.png
for spec in mdpi:48 hdpi:72 xhdpi:96 xxhdpi:144 xxxhdpi:192; do
  dir="android/app/src/main/res/mipmap-${spec%:*}"
  side=${spec#*:}
  frame=$((side * 9 / 4))
  # Fit the wide crest inside the 66dp safe circle on the 108dp adaptive layer.
  art=$((side * 59 / 48))
  export_png "$side" "$dir/ic_launcher.png"
  magick "$icon" -resize 452x452 -gravity center -background "$matte" -extent 512x512 \
    \( +clone -fill black -colorize 100 -fill white -draw 'circle 255.5,255.5 255.5,0' \) \
    -alpha off -compose CopyOpacity -composite -resize "$side" -strip "PNG32:$dir/ic_launcher_round.png"
  magick "$icon" -resize "$art" -gravity center -background none -extent "${frame}x${frame}" \
    -strip "PNG32:$dir/ic_launcher_foreground.png"
done
