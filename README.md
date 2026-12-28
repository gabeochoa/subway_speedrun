# Subway Speedrun

You are dropped in the New York subway and told which train to catch. Read the signs, get through the crowd, and make it before the doors close.

![Tool-assisted perfect run: off the 6 at one end and up to the street at the other](concept_art/engine_test/trip.webp)

This is early. You can play three stations, 14 St-Union Sq, Times Sq-42 St and Fulton St, laid out from scans of the real ones, with every platform and staircase in its place. Union Sq has the L at the bottom, the N Q R W and the 4 5 6 above it, and the mezzanine on top. Times Sq has the 7 deep down, the 1 2 3 and the N Q R W next to each other, the shuttle, and long halls between them. Fulton St is the hard one, with the A C at the bottom, two J Z levels that do not meet, the 4 5 and 2 3 off separate halves of the mezzanine, and the Fulton Center over it all. Picking it in the menu makes a seed that starts with FULT, so every seed you already have keeps its station and its trip. The trains are modeled on the ones that really stop there. The seed picks the station, which train you step off, or which street you come in from, and where you have to be.

## Play it

On a Mac with Homebrew, using Zig 0.16 or 0.17 and raylib 5.5:

    brew install raylib zig
    git clone --recursive https://github.com/gabeochoa/subway_speedrun
    cd subway_speedrun
    zig build run

Every trip has a seed, up to eight letters and numbers, shown beside the clock. The same seed is the same trip with the same people on any computer, so you can race somebody on it. Press T and type it in, or start with it: `zig build run -- --seed UNIONSQ`. The game opens on a main menu with a new trip, the trip everybody gets today, a seed, your best times and the settings. Today's trip is numbered, with its date: the same station, crowd and trains for everybody, a new one at midnight in New York, one try that counts and practice after it, your days in a row, every old day to play for practice, and U at the end to copy three lines that say how it went without giving the way away. The menu can wear different looks, one file each in `src/menus`, and `--menu NAME` picks one.

Play a seed again and you race your best run on it. Every time you come into another part of the station you see how far ahead or behind you are, and it works whichever way you go.

Behind Play there is a circle for every way to make it harder, and you can light as many of them as you like. Five trips in a row: the seed decides five train trips in its station, so everybody who types it runs the same stops through the same crowds. The next starts a second after you catch your train, missing one means waiting for the next with the clock running, and the card shows the total with a split for every stop. Walking only: shift does nothing, and nobody else in the station hurries either. No signs: every board, plate and clock is blank. Each combination keeps its own best times.

Press G and that run walks it again beside you, as a ghost with your name over it. Nobody in the station can see it, so the crowd is the crowd it always was. The first time on a trip you are alone. Once you have finished it, ghosts can be turned on for it, and the name over yours is your Steam name.

Everybody else can be there too, once you have finished the trip once. A run somebody sent you goes in the friends folder, or dropped on the window, and everyone with a run on the seed walks it at the same time as you, as a faint gray shape with a name over it at the start and whenever it is far ahead. When you are in and some of them are not, O watches the rest of them home. The folder starts empty: everybody in it is somebody real.

| Key | What it does |
|---|---|
| W A S D and mouse, or a controller | Walk and look |
| Shift | Hurry, until you run out of breath |
| Space or click | Tap in at a turnstile, in the last couple of steps before the bar. Going out is free |
| R | Start again, same people in the same places. Hold it, and the trip waits until you let go |
| N | A new trip |
| T | Type a seed |
| / | Type a command, to try things out: `station times-sq` goes there, `route l-brooklyn w-downtown` starts a trip between those two, `go hall` puts you there. `help` lists them all, and Tab finishes a word |
| V | Watch the tool-assisted perfect run |
| B | Watch the best human run on this trip, which is yours until somebody beats it |
| G | Ghosts on or off: your best run walking beside you |
| O | Once you are in, watch the other runs still under way |
| E | A vertical clip of your run, in Movies, with the game, your name and the seed on it |
| H | One giant hall with thousands of people |
| [ and ] | Fewer or more people |
| P | Let it walk by itself |
| C | Camera effects on or off |
| Esc | The main menu. Your trip waits there |

The keys for the actions in the settings can be changed under Controls. The second movement keys, `/`, H, `[`, `]`, P and feedback stay where they are.

`make demo` packs the game for somebody else: a zip with a Mac app, and a zip for Windows, both built on a Mac.

There isn't a loading screen. A trip opens in the car you are riding, or at the top of the stairs if you came in off the street, and the station loads behind the tunnel walls while you look around. When it is ready the real train carries you in and the doors open on the same clock as always, so loading time can never touch a run. `python3 tools/loading_times.py` checks the first picture, the worst loading frame, and that the run handed over is the one the old synchronous path made.

`zig build bench` shows how the frame rate holds up as the crowd grows. `zig build test` checks the crowd, plays whole trips, checks the map, and plays the real game from the scripts in [tests/e2e](tests/e2e). `zig build e2e` does only the scripts. `make` still works and does the same things.

`zig build test-visual` plays the scripts in [tests/visual](tests/visual) and holds every picture against the ones in [tests/baselines](tests/baselines): every kind of room in all three stations, everybody who plays or sells something, all the people, a run from the ride in to the card, and every page of the menu. When one is off, what it looks like now is in tests/screenshots. `zig build update-baselines` keeps them as they are now. [tools/visual_baseline.py](tools/visual_baseline.py) does the same for every place a person can stand, before and after a change.

## Where things are

- [gdd.md](gdd.md): what the game is, and what is still open
- [concept_art](concept_art/README.md): how it should look
- [map/nyc](map/nyc/README.md): the real subway, all 445 stations of it, built from public data. [Here is the picture](map/nyc/map.png)
- [research](research/research.md): real subways, what makes them hard to walk, what to take from [Trackmania](research/trackmania.md), [how competitive walkers walk](research/competitive_walking.md), and [how dailies work](research/dailies.md)
- `src`: the game. `run.h` is one run, `trip.h` is the goal and the clock, `splits.h` is how you are doing against your best run, `perfect.h` is how the computer finds the best run, `persona.h` is who is in the crowd, `crowd.h` is how they move, `player.h` is you, `rooms.h` draws the station, `footage.h` is the camera
- `resources/rooms/union_sq.plan`, `times_sq.plan` and `fulton_st.plan`: where people can walk, written by `tools/union_sq.py`, `tools/times_sq.py` and `tools/fulton_st.py`
- `src/modes.h` is how you play, one small description for each mode in `src/more`, and where each one keeps its records
- `src/loading.h` is the ride in: the plan, crowd, pieces and sounds arriving in the background, in the order you can see them
- `src/menu.h` is the main menu and `src/menus` has one file for each look it can wear
- `src/more`: one file for each idea that the game can do without. `src/more.h` says how they work, and each has a setting with its name, so `--set NAME=0` turns one off
- `tools/things`: one file for each thing that stands or hangs somewhere, built by `tools/things.py`. `resources/things` says where they go in each station
- `tools/build_assets.sh`: rebuilds the art

It runs on [Afterhours](https://github.com/gabeochoa/afterhours). [CREDITS.md](CREDITS.md) lists what other people made.
