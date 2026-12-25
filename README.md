# Subway Speedrun

You are dropped in a giant underground and told which train to catch. Read the signs, get through the crowd, and make it before the doors close.

![A walk down a New York platform](concept_art/engine_test/walk.webp)

This is early. You can walk around two test places with a real crowd in them. There is no goal, no clock and no trains to catch yet.

## Play it

On a Mac with Homebrew:

    brew install raylib
    git clone --recursive https://github.com/gabeochoa/subway_speedrun
    cd subway_speedrun
    make run

| Key | What it does |
|---|---|
| W A S D and mouse, or a controller | Walk and look |
| Shift | Hurry |
| R | Start again, same people in the same places |
| 1, 2 | Big hall, New York platform |
| [ and ] | Fewer or more people |
| P | Let it walk by itself |
| C | Camera effects on or off |
| Esc | Quit |

`make bench` shows how the frame rate holds up as the crowd grows. `make test` checks the crowd and the map.

## Where things are

- [gdd.md](gdd.md): what the game is, and what is still open
- [concept_art](concept_art/README.md): how it should look
- [map](map/map.png): the first draft of the underground
- [research](research/research.md): real subways, what makes them hard to walk, what to take from [Trackmania](research/trackmania.md), and [how competitive walkers walk](research/competitive_walking.md)
- `src`: the game. `crowd.h` is how people move, `crowd_view.h` draws them, `rooms.h` draws the station, `footage.h` is the camera
- `tools/build_assets.sh`: rebuilds the art

It runs on [Afterhours](https://github.com/gabeochoa/afterhours). [CREDITS.md](CREDITS.md) lists what other people made.
