# Credits

**People and their walks:** [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), packed into `resources/people`.

> MIT License. Copyright (c) 2020 Microsoft
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

**The layout of 14 St-Union Sq:** traced from the [station map](https://commons.wikimedia.org/wiki/File:14_St-Union_Square_(NYC_subway_station_map).png) that Sabrina J. Mielke drew in 2024 from 3D scans made with an iPhone, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We turned the drawing into coordinates, worked out the heights, and moved a few things a little so people and trains fit. What comes from it is shared under the same licence: `tools/union_sq_map.py`, `resources/rooms/union_sq.plan`, and the `us_` and `up_` files in `resources/rooms`.

**The layout of Times Sq-42 St:** traced in the same way from [her map of that one](https://commons.wikimedia.org/wiki/File:Times_Square%E2%80%9342nd_Street_(NYC_subway_station_map).png), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The parts nobody has scanned are our best guess from photos. What comes from it is shared under the same licence: `tools/times_sq_map.py`, `resources/rooms/times_sq.plan`, and the `ts_` files in `resources/rooms`.

**The layout of Fulton St:** traced in the same way from [her map of that one](https://commons.wikimedia.org/wiki/File:Fulton_Street_(NYC_subway_station_map).png), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). That one pulls the station apart by level and draws it at an angle, so the levels had to be put back together and the heights worked out from escalator rises and counted steps. What comes from it is shared under the same licence: `tools/fulton_st_map.py`, `resources/rooms/fulton_st.plan`, and the `fs_` files in `resources/rooms`.

**The words on screen:** [Liberation Sans](https://github.com/liberationfonts/liberation-fonts), SIL Open Font License 1.1. The licence is in `resources/fonts`.

**The pigeon:** from Gabe's own Cartographer. It was built procedurally by a Python script for that game, poses and palette together, and is copied here in `tools/models/cartographer`.

**The musicians' instruments:** in `tools/models/musicians`, with what was done to each one in the README there.

- The saxophone and the cowbell are scans from [Smithsonian Open Access](https://3d.si.edu), Smithsonian Institution, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The saxophone was brought up from an alto to a tenor's length and repainted as one worn lacquered horn, with no engraved lettering left in its picture. The cowbell lost its handle and was clamped to a stand.
- The cello is [Cello and Bow](https://opengameart.org/content/cello-and-bow), copyright 2017 eric c buisson, offered there under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) among other licences. We took the CC0 one. It was pulled to a real cello's measurements, varnished by us and strung again.
- The guitar is [Acoustic Guitar](https://www.thingiverse.com/thing:4735301) by FirstTakeJoe, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It was decimated, its parts named, its back pulled out to a dreadnought's depth, and all its colours painted here.
- The amp, the microphone and the harmonica are from Poly by Google, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), found on [Poly Pizza](https://poly.pizza). They were taken down to game size, their pictures resized and scuffed.

**The Boston terrier:** from Gabe's own Cartographer, built procedurally by a Python script for that game and copied here in `tools/models/cartographer`.

**Some surfaces:** concrete, metal and paint photos from [Poly Haven](https://polyhaven.com) (CC0).

**Code:** [Afterhours](https://github.com/gabeochoa/afterhours), [raylib](https://www.raylib.com) (zlib licence). The art tools use [meshoptimizer](https://github.com/zeux/meshoptimizer) (MIT) and [stb](https://github.com/nothings/stb) (public domain).

**Sounds:** the recordings below are all CC0, checked on their own pages. `tools/sounds.py` fetches them from the original urls, re-cuts them, and makes everything else in `resources/sounds` from scratch, except the kirtan, which `tools/things/hare_krishna.py` fetches and cuts.

- The crowd is [large crowd, medium distance, stereo](https://commons.wikimedia.org/wiki/File:360703_eguobyte_large-crowd-medium-distance-stereo.wav) by eguobyte, CC0 1.0.
- The train is [Desiro train departing](https://commons.wikimedia.org/wiki/File:DesiroTrainDeparting.ogg) by Bert76, CC0 1.0.
- The footsteps layer [Footsteps](https://opengameart.org/content/footsteps-0) by GboxMikeFozzy, recorded walking through a subway, with [Fantozzi's footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) by Fantozzi. Both CC0.
- The kirtan is one stretch of [Kirtan Mela - Antwerp - 2013](https://archive.org/details/kirtan-mela-antwerp-2013) by Uddhava das, CC0 1.0.
