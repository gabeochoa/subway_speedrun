#!/bin/bash
# Rebuilds Fulton St: its plan, its fs_ textures, and its rooms with real light.
#   tools/build_fulton_st.sh [samples]     48 is a good look, 240 is the slow finished light; THREADS sets Blender's threads
# Needs the shared textures and pack_tex that tools/build_assets.sh leaves in output/assets, plus Blender
# 3.3 or newer and python3 with numpy and Pillow, on a Mac (the signs use its fonts). Nothing shared is
# rebuilt here, because the other stations are somebody else's work and this one only owns its fs_ names.
set -euo pipefail  # Blender needs --python-exit-code 1, or a Python exception still exits 0 and stale rooms get copied as success
cd "$(dirname "$0")/.."
GAME=$PWD; WORK=$GAME/output/assets; TEX=$WORK/data/tex; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; SPP=${1:-48}; [ $# -gt 0 ] && shift; THREADS=${THREADS:-4}; export THREADS
for n in bed brushed dark grass housing iron prop_rubber road sidewalk stair steel step_paint tactile tie train tread step_edge; do [ -f "$TEX/$n.png" ] || { echo "missing $TEX/$n.png. The shared textures and pack_tex come from tools/build_assets.sh"; exit 1; }; done
[ -x "$WORK/pack_tex" ] || { echo "missing $WORK/pack_tex, which tools/build_assets.sh builds"; exit 1; }
mkdir -p "$WORK/fulton_st" resources/{rooms,tex}; rm -f "$WORK"/fulton_st/fs_*.room
env -u PYTHONPATH "$BLENDER" -b --python-exit-code 1 -t "$THREADS" --python tools/fulton_st.py -- "$TEX" "$WORK/fulton_st" 0 | grep -E 'plan|Traceback|Error|SystemExit'  # where everything is and what the signs say, first
python3 tools/textures_fulton_st.py "$TEX" "$WORK/fulton_st"
env -u PYTHONPATH "$BLENDER" -b --python-exit-code 1 -t "$THREADS" --python tools/fulton_st.py -- "$TEX" "$WORK/fulton_st" "$SPP" "$@"
cp "$WORK"/fulton_st/fs_*.room "$WORK/fulton_st/fulton_st.plan" "$WORK/fulton_st/fulton_st_boards.json" resources/rooms/
pack() { "$WORK/pack_tex" "$TEX/$1.png" "resources/tex/$1.tex" "$2" "$3"; }
for n in fs_ac_wall fs_william_wall fs_lex_wall fs_jz_wall fs_mezz_wall fs_hall_wall fs_william_hall_wall fs_jz_hall_wall fs_lex_hall_wall fs_center_wall fs_dey_wall fs_william_well_wall fs_underpass_wall fs_mouth_wall fs_jz_track_wall fs_jz_brick_wall fs_jz_passage_wall fs_corbin_wall fs_maiden_wall fs_marble_wall; do pack $n color 2048; pack ${n}_n normal 1024; done
for n in fs_floor fs_hall_floor fs_granite wet_fs_slate fs_william_floor fs_underpass_floor fs_ac_floor fs_mezz_floor fs_soft_jz fs_soft_jz_gray fs_soft_dey fs_checked; do pack $n color 1536; pack ${n}_n normal 768; done
for n in fs_ceiling fs_dark_ceiling fs_ceiling_old fs_ceiling_new fs_center_ceiling fs_william_ceiling fs_concourse_ceiling fs_underpass_ceiling fs_jz_ceiling; do pack $n color 1024; pack ${n}_n normal 512; done
for n in fs_blue fs_green fs_red fs_cream fs_charcoal; do pack $n color 512; pack ${n}_n normal 512; done
pack fs_tower color 2048; pack fs_far_tower color 1024; pack fs_far_walk color 512; pack fs_far_road color 512; pack fs_haze color 1024; pack fs_shopfront color 1024
pack fs_signs color 2048; pack fs_tablets color 768; pack fs_plates color 256; pack fs_notice color 1024; pack fs_car_sign color 768
for n in fs_signs fs_tablets fs_plates fs_notice fs_car_sign fs_tower fs_shopfront fs_far_tower fs_far_walk fs_far_road fs_haze; do pack ${n}_n normal 64; done
pack fs_stair_tile color 2048; pack fs_stair_tile_n normal 1024
pack fs_william_brick color 1024; pack fs_william_brick_n normal 512; pack fs_william_map color 1024; pack fs_william_map_n normal 64
for n in fs_shiny_mirror fs_bronze; do pack $n color 1024; pack ${n}_n normal 512; done
"$WORK/pack_tex" "$TEX/frame_mesh.png" "resources/tex/fs_frame_mesh.tex" alpha 2048; pack frame_mesh_n normal 256; mv resources/tex/frame_mesh_n.tex resources/tex/fs_frame_mesh_n.tex
pack fs_glow_shop color 2048; pack fs_glow_shop_sign color 2048; pack fs_mural color 2048
for n in fs_glow_shop fs_glow_shop_sign fs_mural; do pack ${n}_n normal 64; done
for n in fs_circles fs_totem fs_center_name fs_directory; do pack $n color 1024; pack ${n}_n normal 64; done
pack fs_skylight color 1024; pack fs_skylight_n normal 256
pack fs_downtown_signs color 1024; pack fs_downtown_signs_n normal 64
pack fs_screens color 1024; pack fs_screens_n normal 64
pack fs_shutter color 512; pack fs_shutter_n normal 512
pack fs_ads color 2048; pack fs_ads_n normal 64
pack fs_column_steel color 512; pack fs_column_steel_n normal 64
pack fs_underpass_panel color 1024; pack fs_underpass_panel_n normal 64
pack fs_glow_band color 2048; pack fs_glow_band_n normal 64
pack fs_glow_ads color 1536; pack fs_glow_ads_n normal 64
pack fs_ac_signs color 1024; pack fs_ac_signs_n normal 64
pack fs_ac_panel color 1024; pack fs_ac_panel_n normal 64
pack fs_jz_signs color 1024; pack fs_jz_signs_n normal 64
pack fs_dey_signs color 1024; pack fs_dey_signs_n normal 64
pack fs_plaque color 512; pack fs_plaque_n normal 64
