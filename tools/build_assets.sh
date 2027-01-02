#!/bin/bash
# Rebuilds the people, Union Sq, trains, hall, props and loose things, about fifteen minutes.
# You only need this to change the art. It does not rebuild Times Sq (tools/build_times_sq.sh),
# the shared sounds (tools/sounds.py and tools/menu_sounds.py), the child and police adjustments,
# the dark border picture, shaders, fonts or either map.
# Needs Blender 3.3 or newer, python3 with numpy and Pillow, ffmpeg, git, curl and Xcode's
# clang++, on a Mac (the signs use its fonts). A fresh run downloads people and build tools.
set -euo pipefail
cd "$(dirname "$0")/.."
GAME=$PWD; WORK=$GAME/output/assets; TEX=$WORK/data/tex; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
CXX="xcrun --sdk macosx clang++ -O2"
mkdir -p "$WORK/data/people" "$TEX" resources/{people,rooms,tex}

missing=""
[ "$(uname)" = Darwin ] || missing="$missing a-Mac"
[ -x "$BLENDER" ] || missing="$missing Blender"
for tool in python3 ffmpeg git curl xcrun; do command -v "$tool" >/dev/null || missing="$missing $tool"; done
python3 -c 'import numpy, PIL' 2>/dev/null || missing="$missing numpy-or-Pillow"
[ -f vendor/afterhours/vendor/stb/stb_image.h ] || missing="$missing the-Afterhours-submodule"
for font in "/System/Library/Fonts/HelveticaNeue.ttc" "/System/Library/Fonts/Supplemental/Arial Bold.ttf" "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"; do
  [ -f "$font" ] || missing="$missing $font"
done
if [ -n "$missing" ]; then echo "This rebuild still needs:$missing" >&2; exit 1; fi

if [ ! -d "$WORK/meshoptimizer" ]; then rm -rf "$WORK/meshoptimizer.part"; git clone -q --depth 1 https://github.com/zeux/meshoptimizer "$WORK/meshoptimizer.part"; mv "$WORK/meshoptimizer.part" "$WORK/meshoptimizer"; fi
if [ ! -f "$WORK/stb_dxt.h" ]; then curl -sL --fail -o "$WORK/stb_dxt.h.part" https://raw.githubusercontent.com/nothings/stb/master/stb_dxt.h; mv "$WORK/stb_dxt.h.part" "$WORK/stb_dxt.h"; fi
INC="-std=c++23 -I$WORK -I$WORK/meshoptimizer/src -Ivendor/afterhours/vendor/stb"
$CXX $INC tools/pack_people.cpp "$WORK"/meshoptimizer/src/*.cpp -o "$WORK/pack_people"
$CXX $INC tools/pack_tex.cpp -o "$WORK/pack_tex"

cd "$WORK"
python3 "$GAME/tools/get_people.py"
"$BLENDER" -b --python-exit-code 1 --python "$GAME/tools/people.py" -- $(cat dl/people.txt) | grep PEOPLE
"$BLENDER" -b --python-exit-code 1 --python "$GAME/tools/people_sitting.py" -- $(cat dl/people.txt) | grep SITTING
for f in data/people/*.bin; do n=$(basename "$f" .bin); ./pack_people "$f" "dl/av/$n" "$GAME/resources/people" "data/sitting/$n.sit"; done
python3 "$GAME/tools/people_clothes.py" dl/av "$GAME/resources/people" $(cat dl/people.txt)
"$BLENDER" -b --python-exit-code 1 --python "$GAME/tools/people_playing.py" -- "$GAME/resources/people" $(cat dl/people.txt) | grep PLAYING
python3 "$GAME/tools/textures_platform.py"
python3 "$GAME/tools/textures_train.py" "$TEX"
python3 "$GAME/tools/textures_hall.py" "$TEX"
python3 "$GAME/tools/textures_props.py" "$TEX"
cp "$TEX/hall_column.png" "$TEX/enamel.png"; cp "$TEX/hall_column_n.png" "$TEX/enamel_n.png"; cp "$TEX/plain.png" "$TEX/band.png"
cd "$GAME"
"$BLENDER" -b --python-exit-code 1 --python tools/union_sq.py -- "$TEX" "$WORK/union_sq" 0 | grep plan  # where everything is and what the signs say, first
python3 tools/textures_union_sq.py "$TEX" "$WORK/union_sq"
"$BLENDER" -b --python-exit-code 1 --python tools/union_sq.py -- "$TEX" "$WORK/union_sq" 260 | grep wrote
cp "$WORK"/union_sq/us_*.room "$WORK"/union_sq/up_*.room "$WORK/union_sq/union_sq.plan" resources/rooms/
"$BLENDER" -b --python-exit-code 1 --python tools/train.py -- "$TEX" resources/rooms 300 | grep wrote
"$BLENDER" -b --python-exit-code 1 --python tools/hall.py -- "$TEX" resources/rooms 300 | grep wrote
"$BLENDER" -b --python-exit-code 1 --python tools/props.py -- resources/rooms | grep triangles
"$BLENDER" -b --python-exit-code 1 --python tools/carried.py -- resources/rooms | grep triangles
BLENDER="$BLENDER" python3 tools/things.py

pack() { "$WORK/pack_tex" "$TEX/$1.png" "resources/tex/$1.tex" "$2" "$3"; }
for n in wall_l wall_bway wall_lex wall_plain wall_mezz wall_red wall_old floor_tile floor_lex floor_bway floor_mezz street_front car_ads; do pack $n color 2048; done
for n in wall_plain_n wall_lex_n wall_old_n floor_tile_n; do pack $n normal 1024; done; for n in car_steel_n car_steel_r68_n car_wall_n ceiling_n; do pack $n normal 512; done
for n in car_steel car_steel_r68 car_wall car_white car_floor car_ceiling car_seat car_bench ceiling_us ceiling_flat ceiling_mezz floor_edge sidewalk lawn entrance gate map; do pack $n color 1024; done
pack sign_board color 4096; for n in car_sign tablets front_r160 front_r68 front_r142; do pack $n color 768; done; pack plates color 256; pack gap color 512; pack step_paint color 512
for n in ochre tan grass navy slate cream iron tie red_steel car_door car_roof car_dark rivets; do pack $n color 512; done; pack rivets_n normal 512; pack speckle color 1024; pack speckle_n normal 512; pack girder color 1536; pack girder_n normal 1024; pack road color 512; pack gate_screen color 384; for n in loop headlight taillight spring sky; do pack $n color 64; done
for n in tactile bed bed_bway notice; do pack $n color 1024; done; pack tactile_n normal 1024
for n in frame_wide frame_end; do pack $n alpha 1024; done; for n in frame_door frame_disc; do pack $n alpha 512; done  # window frames and the round sticker, with holes
for n in hall_floor hall_wall hall_ceiling; do pack $n color 2048; pack ${n}_n normal 1024; done
for n in green steel dark stair wood strip enamel; do pack $n color 1024; pack ${n}_n normal 512; done
for n in poster_0 poster_1 poster_2 band brushed signs; do pack $n color 1024; done
pack ads color 2048; pack police color 1024; pack info_totem color 1024; pack stand_clear color 256; pack stand_clear_left color 256; pack tablet14 color 256; pack old_exit color 512; pack taxi color 256; pack lintel color 512; pack pier_face color 1024
pack steel_turnstile color 512; pack esc_steel color 1024; pack esc_step color 512; pack prop_rubber color 256
for n in prop_paint prop_metal plywood newsstand; do pack $n color 1024; done
for n in prop_glow prop_bags booth_glass; do pack $n color 512; done; pack rat color 256
pack prop_screens color 1024; pack prop_hardware color 1024; pack prop_art color 512; pack bench_wood color 512; pack cloth color 512; pack carried color 512; pack phone color 256
