#!/bin/bash
# Rebuilds everything in resources/ from scratch, about fifteen minutes. You only need this to change the art.
# Needs Blender 3.3 or newer and python3 with numpy and Pillow, on a Mac (the signs use its fonts).
set -euo pipefail
cd "$(dirname "$0")/.."
GAME=$PWD; WORK=$GAME/output/assets; TEX=$WORK/data/tex; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
CXX="xcrun --sdk macosx clang++ -O2"
mkdir -p "$WORK/data/people" "$TEX" resources/{people,rooms,tex}

[ -d "$WORK/meshoptimizer" ] || git clone -q --depth 1 https://github.com/zeux/meshoptimizer "$WORK/meshoptimizer"
[ -f "$WORK/stb_dxt.h" ] || curl -sL -o "$WORK/stb_dxt.h" https://raw.githubusercontent.com/nothings/stb/master/stb_dxt.h
INC="-std=c++23 -I$WORK -I$WORK/meshoptimizer/src -Ivendor/afterhours/vendor/stb"
$CXX $INC tools/pack_people.cpp "$WORK"/meshoptimizer/src/*.cpp -o "$WORK/pack_people"
$CXX $INC tools/pack_tex.cpp -o "$WORK/pack_tex"

cd "$WORK"
python3 "$GAME/tools/get_people.py"
"$BLENDER" -b --python "$GAME/tools/people.py" -- $(cat dl/people.txt) | grep PEOPLE
for f in data/people/*.bin; do ./pack_people "$f" "dl/av/$(basename "$f" .bin)" "$GAME/resources/people"; done
python3 "$GAME/tools/textures_platform.py"
python3 "$GAME/tools/textures_new_york.py" "$TEX"
python3 "$GAME/tools/textures_train.py" "$TEX"
python3 "$GAME/tools/textures_hall.py" "$TEX"
cp "$TEX/hall_column.png" "$TEX/enamel.png"; cp "$TEX/hall_column_n.png" "$TEX/enamel_n.png"; cp "$TEX/plain.png" "$TEX/band.png"
cd "$GAME"
"$BLENDER" -b --python tools/new_york.py -- "$TEX" resources/rooms 200 | grep wrote
"$BLENDER" -b --python tools/train.py -- "$TEX" resources/rooms 200 | grep wrote
"$BLENDER" -b --python tools/hall.py -- "$TEX" resources/rooms 300 | grep wrote

pack() { "$WORK/pack_tex" "$TEX/$1.png" "resources/tex/$1.tex" "$2" "$3"; }
for n in wall_flatiron wall_slope wall_tile wall_old sign_new_york car_sign car_ads; do pack $n color 2048; done
for n in wall_band_n wall_tile_n car_steel_n; do pack $n normal 1024; done; pack car_wall_n normal 512
for n in car_steel car_wall car_floor car_seat car_ceiling names map; do pack $n color 1024; done
for n in car_door car_roof car_dark; do pack $n color 512; done; for n in go night; do pack $n color 128; done
for n in floor hall_floor hall_wall hall_ceiling; do pack $n color 2048; pack ${n}_n normal 1024; done
for n in green ceiling beam pipe steel dark stair wood strip enamel; do pack $n color 1024; pack ${n}_n normal 512; done
for n in poster_0 poster_1 poster_2 band brushed signs; do pack $n color 1024; done
pack ads color 2048
