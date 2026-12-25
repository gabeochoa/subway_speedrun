# Subway Speedrun

A first-person game about getting through a busy subway station in time to catch your next train.

"Decided" is what Gabe has said so far. Anything marked proposed or open can still change.

## The idea

Your train pulls in and you are told one thing: make it to the 7:05pm Asakusa Line, red ring, letter A. The doors open and you have until that train leaves.

You read signs to find the way, and you walk through a crowd of people who are all going somewhere else. It borrows its attitude from commuter POV videos, where ordinary walking gets called like a sport: split the gap, draft behind the fast suitcase, know the map better than everyone else.

It all happens in one giant underground: 237 stations on ten floors, every one joined to the next by tunnels you can walk. A run drops you at one station and sends you to a train at another.

## Decided

- First person, 3D, always in a real kind of subway.
- One giant underground instead of separate cities. 237 stations, ten floors, a million colors, and every station can be reached on foot.
- It is inspired by real subways (New York, Montreal, Tokyo and more) but does not copy them. The styles are combined into one place.
- The map never changes, so you can learn it. Each seed picks two random stations, and the crowd is different every time.
- It should feel complicated. Finding the way is supposed to be hard.
- Two skills: reading the signs, and competitive walking.
- You learn the goal as your train pulls up. It gives you a line, a time and a colored ring.
- The art style is footage: real stations and real people, filmed by a camera on your chest.
- As many people as the machine can handle, at a high frame rate.
- It runs on the Afterhours engine.
- There is color, and you can always read the signs well enough to navigate.

## The areas (proposed)

Parts of the underground take their look and their crowd from a real city, and blend where they meet. The first guess at what each one brings, easiest first:

| | Inspired by | How it looks | What it asks of you |
|---|---|---|---|
| 1 | Montreal | 1960s poster colors, huge tile circles, tall halls | Follow a color and an arrow. Wide halls and few people |
| 2 | New York | Green steel columns, mosaics, warm light | Choose uptown or downtown. Dodge columns, buskers and rats |
| 3 | Mexico City | Hot pink walls, orange trains, a picture for every station | Follow the pictures. The crowd is much bigger |
| 4 | Stockholm | Painted caves cut out of the rock | Few people, but the tunnels bend and you can't see far ahead |
| 5 | Paris | White tiled vaults and blue enamel signs | Signs name the last stop on the line, and the corridors keep splitting |
| 6 | London | Narrow round tunnels, red trains | People stand several deep on a thin platform. Find the one gap |
| 7 | Hong Kong | Bright mosaic walls and giant calligraphy | Two fast streams of people. Join the wrong one and it carries you off |
| 8 | Tokyo | White halls packed with signs | Dozens of signs at once, and people crossing from every side. One sign is yours |

Notes on the real places, with sources, are in [research](research/research.md), and the tricks that make big stations hard to walk are in [tricks](research/tricks.md).

![Montreal, the easy start](concept_art/cities/1_montreal.jpg)

![Tokyo, the expert city](concept_art/cities/8_tokyo.jpg)

All eight are in [concept_art](concept_art/README.md).

## Art style

Footage, picked from six styles drawn in all eight stations. This is a first test of it running in Afterhours, not a sketch:

![A walk through a New York platform, drawn by the engine](concept_art/engine_test/new_york.webp)

### Can the engine do it?

Yes. The test has one New York platform, a crowd that walks and steps around you, and the chest camera with its wide lens, motion blur, noise and blurred faces. Every frame is drawn by the engine.

| People on the platform | 1080p | 4K |
|---|---|---|
| 90 | 323 fps | 114 fps |
| 200 | 256 fps | 90 fps |
| 400 | 213 fps | 81 fps |
| 800 | 156 fps | 64 fps |

Measured on a 2021 MacBook Pro (M1 Pro), with no sound and no game rules running yet.

What the test does not solve:

- **Light for 237 stations.** The light was worked out ahead of time in Blender for this one platform. The map never changes, so the same can be done for all of it, once, and saved with the game.
- **Shadows.** People have a soft patch of shade under them, but cast no real shadow.
- **Your hands.** Nothing is in your hand yet.
- **Clothes.** The people are dressed for an office or a mild day. Cold cities need coats.
- **Other machines.** Only tried on one Mac. A browser version would need engine work, because the web side of Afterhours can't draw 3D models yet.

The people come from Microsoft's Rocketbox library (MIT license, 115 people, 14 used here). Some surfaces are photos from Poly Haven (CC0).

### The other styles

| Style | For | Against |
|---|---|---|
| **Footage** (picked) | Real stations and real people, seen through a camera on your chest. It looks like the commuter videos the game comes from. Faces are blurred, so there are none to build | A crowd this real is the most work, and the lens must never blur a sign |
| **Plain people** (backup) | Real stations with blank people. Easiest to read when you move fast, and a crowd is cheap | Less funny, and less like the videos |
| Realistic | Looks like a big-budget game | Every face and coat has to hold up close |
| Grungy toy | The most charm, and it holds up in every city | The cities turn into toys, so they stop being the real places |
| Old PlayStation | Cheap to build, with a strong mood | Dark and blurry, so far signs are hard to read |
| Low poly | Clean, bright and quick to build | Tile, brick and grime go away, and that is most of what makes a city itself |

![The footage style in all eight cities](concept_art/styles/footage.jpg)

Two more cameras could go with footage:

- **Security cameras** for the replay. You watch yourself cut through the crowd from the station's own cameras.
- **A drone** at the start of a run, to fly you through the station once.

In the footage pictures you carry something from the city: a bagel in Montreal, coffee in New York, churros in Mexico City, a cinnamon bun in Stockholm, a baguette in Paris, a wet umbrella in London, bubble tea in Hong Kong, a briefcase in Tokyo. Bumping into people could cost you some of it.

All six styles are in [concept_art](concept_art/README.md).

## One run (proposed)

1. **The goal.** The screen over the train doors tells you where to be.
2. **Doors open.** You step into the crowd and look for your line.
3. **Follow the signs.** Every fork is a decision at walking speed.
4. **Get through people.** Split gaps, draft behind fast walkers, get past whoever is standing on the wrong side of the escalator.
5. **Doors closing.** Reach the platform and get inside.
6. **The ticket.** Your time, the seconds you had to spare and the seed, so someone else can race the same trip.

![The goal on the train's screen](concept_art/run/1_the_goal.png)

## Who is in your way (proposed)

![Six kinds of walker](concept_art/walkers.png)

| Walker | What they do |
|---|---|
| Phone walker | Drifts and never looks up |
| Suitcase | Turns slowly and has a long tail |
| Wall of three | No gap until they turn |
| Sudden stop | Stops with no warning |
| The pacer | Fast and straight. Follow them |
| Lost tourist | Stands right under the sign you need |

Cities could add their own, like a drummer in New York or an accordion player in Paris.

## The finish (open)

A finish is a filter that goes over the 3D scene, so any of them can go on any art style and any city. The first idea was clean, minimal and dithered with color, a step up in detail from Return of the Obra Dinn. There are eight to choose from: soft color, ink, PC-98, city pop, woodblock, last train, riso print and manga.

## Open questions

- Is it all on foot, or can you ride a train partway?
- How far apart can the start and the train be?
- Is the whole underground open from the start?
- What are the stations called?
- How long is a run, and what happens when you miss the train?
- Is a run one station, or a chain of trains until you miss one?
- What does bumping into someone cost?
- Can you run at all?
- Is there a daily station? Ghosts? Leaderboards?
- Is there a commentator, and in which language?
- Where does it run first?

## Where it stands

Nothing is playable yet. The engine test walks itself through one platform. The city, style and camera pictures and the clips are AI-generated sketches, so small details drift. The pictures in `looks`, `run` and `seeds` come from a small generator that builds a platform, a set of ticket gates or a three-way fork from a seed and renders a still. It only knows a Japanese station so far, and the rooms do not connect into a full station yet.
