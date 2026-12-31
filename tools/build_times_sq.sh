#!/bin/bash
# Rebuilds Times Sq-42 St: its plan, its ts_ textures, and its rooms with real light.
#   tools/build_times_sq.sh [samples]     48 is a good look, 240 is the slow finished light; THREADS sets Blender's threads
# Needs the shared textures and pack_tex that tools/build_assets.sh leaves in output/assets, plus Blender
# 3.3 or newer and python3 with numpy and Pillow, on a Mac (the signs use its fonts).
set -euo pipefail
cd "$(dirname "$0")/.."
GAME=$PWD; WORK=$GAME/output/assets; TEX=$WORK/data/tex; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; SPP=${1:-48}; THREADS=${THREADS:-4}; export THREADS
[ -f "$TEX/train.png" ] && [ -x "$WORK/pack_tex" ] || { echo "run tools/build_assets.sh first, for the shared textures and pack_tex"; exit 1; }
mkdir -p "$WORK/times_sq" resources/{rooms,tex}
"$BLENDER" -b -t "$THREADS" --python-exit-code 1 --python tools/times_sq.py -- "$TEX" "$WORK/times_sq" 0 | grep plan  # where everything is and what the signs say, first
python3 tools/textures_times_sq.py "$TEX" "$WORK/times_sq"
"$BLENDER" -b -t "$THREADS" --python-exit-code 1 --python tools/times_sq.py -- "$TEX" "$WORK/times_sq" "$SPP"
cp "$WORK"/times_sq/ts_*.room "$WORK/times_sq/times_sq.plan" "$WORK/times_sq/times_sq_boards.json" resources/rooms/
pack() { "$WORK/pack_tex" "$TEX/$1.png" "resources/tex/$1.tex" "$2" "$3"; }
for n in ts_irt_wall ts_bmt_wall ts_seven_wall ts_shuttle_wall ts_hall_wall ts_passage_wall ts_main_wall ts_new_wall ts_entry_wall ts_bway_hall ts_41_wall ts_irt_hall ts_pa_wall ts_bryant_wall ts_plain_wall ts_bmt_40_wall ts_irt_40_wall; do pack $n color 2048; pack ${n}_n normal 1024; done
for n in ts_floor ts_hall_floor ts_passage_floor ts_shuttle_floor ts_lower_floor ts_42_floor ts_bway_floor ts_40_floor; do pack $n color 1536; pack ${n}_n normal 768; done
for n in ts_ceiling ts_dark_ceiling ts_shuttle_ceiling ts_ceiling_old ts_ceiling_new ts_40_ceiling ts_shutter; do pack $n color 1024; pack ${n}_n normal 512; done
for n in ts_green ts_blue ts_gray ts_cream ts_white ts_slate ts_step ts_charcoal ts_rivets_cream ts_rivets_green ts_rivets_blue ts_rivets_dark ts_block; do pack $n color 512; pack ${n}_n normal 512; done
pack ts_mural color 3072; pack ts_42_mosaic_east color 3072; pack ts_42_mosaic_ne color 3072; pack ts_42_mosaic_north color 3072; pack ts_glass color 1024; pack ts_mosaic color 1536; pack ts_poem color 1024
pack ts_tower color 2048; pack ts_far_tower color 1024; pack ts_far_walk color 512; pack ts_far_road color 512; pack ts_far_plaza color 512; pack ts_haze color 1024; pack ts_screen color 2048; pack ts_shopfront color 1024; pack ts_plaza color 1024; pack ts_plaza_n normal 512
pack ts_shop color 2048; pack ts_shop_sign color 2048; pack ts_mosaics color 2048
pack ts_signs color 2048; pack ts_sign_faces color 4096; pack ts_tablets color 768; pack ts_plates color 256; pack ts_notice color 1024; pack ts_car_sign color 768
for n in ts_mural ts_42_mosaic_east ts_42_mosaic_ne ts_42_mosaic_north ts_glass ts_mosaic ts_poem ts_signs ts_sign_faces ts_tablets ts_plates ts_notice ts_car_sign ts_shop ts_shop_sign ts_mosaics ts_tower ts_screen ts_shopfront ts_far_tower ts_far_walk ts_far_road ts_far_plaza ts_haze; do pack ${n}_n normal 64; done
