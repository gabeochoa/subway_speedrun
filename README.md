# Subway Speedrun

You are dropped in a giant underground and told which train to catch. Read the signs, get through the crowd, and make it before the doors close.

![Off the train at Park Slope and into the crowd](concept_art/engine_test/trip.webp)

This is early. You can play the first trips: two New York stations, Flatiron and Park Slope, with a tunnel between them. Get off one train, find the other, and get a ticket with your time on it.

## Play it

On a Mac with Homebrew:

    brew install raylib
    git clone --recursive https://github.com/gabeochoa/subway_speedrun
    cd subway_speedrun
    make run

| Key | What it does |
|---|---|
| W A S D and mouse, or a controller | Walk and look |
| Shift | Hurry, until you run out of breath |
| Space or click | Tap through a ticket gate, in the last couple of steps before the bar |
| R | Start again, same people in the same places |
| N | A new trip |
| H | One giant hall with thousands of people |
| [ and ] | Fewer or more people |
| P | Let it walk by itself |
| C | Camera effects on or off |
| Esc | Quit |

`make bench` shows how the frame rate holds up as the crowd grows. `make test` checks the crowd, plays whole trips, and checks the map.

## Where things are

- [gdd.md](gdd.md): what the game is, and what is still open
- [concept_art](concept_art/README.md): how it should look
- [map](map/map.png): the first draft of the underground
- [research](research/research.md): real subways, what makes them hard to walk, what to take from [Trackmania](research/trackmania.md), and [how competitive walkers walk](research/competitive_walking.md)
- `src`: the game. `run.h` is one run, `trip.h` is the goal and the clock, `crowd.h` is how people move, `player.h` is you, `rooms.h` draws the station, `footage.h` is the camera
- `resources/rooms/new_york.plan`: where people can walk, written by `tools/new_york.py`
- `tools/build_assets.sh`: rebuilds the art

It runs on [Afterhours](https://github.com/gabeochoa/afterhours). [CREDITS.md](CREDITS.md) lists what other people made.
