#!/bin/bash
# Rebuilds Fulton St: its plan, its fs_ textures, and its rooms with real light.
#   tools/build_fulton_st.sh [samples]     48 is a good look, 240 is the slow finished light; THREADS sets Blender's threads
# Needs the shared textures and pack_tex that tools/build_assets.sh leaves in output/assets, plus Blender
# 3.3 or newer and python3 with numpy and Pillow, on a Mac (the signs use its fonts). Nothing shared is
# rebuilt here, because the other stations are somebody else's work and this one only owns its fs_ names.
set -euo pipefail
cd "$(dirname "$0")/.."
GAME=$PWD; WORK=$GAME/output/assets; TEX=$WORK/data/tex; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; SPP=${1:-48}; THREADS=${THREADS:-4}; export THREADS
[ -f "$TEX/train.png" ] && [ -x "$WORK/pack_tex" ] || { echo "run tools/build_assets.sh first, for the shared textures and pack_tex"; exit 1; }
mkdir -p "$WORK/fulton_st" resources/{rooms,tex}
"$BLENDER" -b -t "$THREADS" --python tools/fulton_st.py -- "$TEX" "$WORK/fulton_st" 0 | grep plan  # where everything is and what the signs say, first
python3 tools/textures_fulton_st.py "$TEX" "$WORK/fulton_st"
"$BLENDER" -b -t "$THREADS" --python tools/fulton_st.py -- "$TEX" "$WORK/fulton_st" "$SPP"
cp "$WORK"/fulton_st/fs_*.room "$WORK/fulton_st/fulton_st.plan" "$WORK/fulton_st/fulton_st_boards.json" resources/rooms/
pack() { "$WORK/pack_tex" "$TEX/$1.png" "resources/tex/$1.tex" "$2" "$3"; }
for n in fs_ac_wall fs_william_wall fs_lex_wall fs_jz_wall fs_mezz_wall fs_hall_wall fs_william_hall_wall fs_jz_hall_wall fs_lex_hall_wall fs_center_wall fs_dey_wall; do pack $n color 2048; pack ${n}_n normal 1024; done
for n in fs_floor fs_hall_floor fs_granite; do pack $n color 1536; pack ${n}_n normal 768; done
for n in fs_ceiling fs_dark_ceiling fs_ceiling_old fs_ceiling_new fs_center_ceiling; do pack $n color 1024; pack ${n}_n normal 512; done
for n in fs_blue fs_green fs_red fs_cream fs_charcoal; do pack $n color 512; pack ${n}_n normal 512; done
pack fs_tower color 2048; pack fs_far_tower color 1024; pack fs_far_walk color 512; pack fs_far_road color 512; pack fs_haze color 1024; pack fs_shopfront color 1024
pack fs_signs color 2048; pack fs_tablets color 768; pack fs_plates color 256; pack fs_notice color 1024; pack fs_car_sign color 768
for n in fs_signs fs_tablets fs_plates fs_notice fs_car_sign fs_tower fs_shopfront fs_far_tower fs_far_walk fs_far_road fs_haze; do pack ${n}_n normal 64; done
