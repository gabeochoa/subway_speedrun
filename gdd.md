# Subway Speedrun

A first-person game about getting through a busy subway station in time to catch your next train.

"Decided" is what Gabe has said so far. Anything marked proposed or open can still change.

## The idea

Your train pulls in and you are told one thing: make it to the 7:05pm Asakusa Line, red ring, letter A. The doors open and you have until that train leaves.

You read signs to find the way, and you walk through a crowd of people who are all going somewhere else. It borrows its attitude from commuter POV videos, where ordinary walking gets called like a sport: split the gap, draft behind the fast suitcase, know the map better than everyone else.

As you get better you move on to harder cities. Tokyo is the expert one.

## Decided

- First person, 3D, always in a real kind of subway station.
- The game goes to different cities, and each city gets its own visuals.
- Some cities are easier than others. Montreal or New York is an easy one. Tokyo is expert.
- Two skills: reading the signs, and competitive walking.
- You learn the goal as your train pulls up. It gives you a line, a time and a colored ring.
- Stations are generated from a seed, so each one is different.
- Maps and cities are realistic, and one art style has to fit all of them.
- There is color, and you can always read the signs well enough to navigate.

## The cities (proposed)

Easiest first. Everything here is a first guess except the easy start and Tokyo at the end.

| | City | How it looks | What it asks of you |
|---|---|---|---|
| 1 | Montreal | 1960s poster colors, huge tile circles, tall halls | Follow a color and an arrow. Wide halls and few people |
| 2 | New York | Green steel columns, mosaics, warm light | Choose uptown or downtown. Dodge columns, buskers and rats |
| 3 | Mexico City | Hot pink walls, orange trains, a picture for every station | Follow the pictures. The crowd is much bigger |
| 4 | Stockholm | Painted caves cut out of the rock | Few people, but the tunnels bend and you can't see far ahead |
| 5 | Paris | White tiled vaults and blue enamel signs | Signs name the last stop on the line, and the corridors keep splitting |
| 6 | London | Narrow round tunnels, red trains | People stand several deep on a thin platform. Find the one gap |
| 7 | Hong Kong | Bright mosaic walls and giant calligraphy | Two fast streams of people. Join the wrong one and it carries you off |
| 8 | Tokyo | White halls packed with signs | Dozens of signs at once, and people crossing from every side. One sign is yours |

![Montreal, the easy start](concept_art/cities/1_montreal.jpg)

![Tokyo, the expert city](concept_art/cities/8_tokyo.jpg)

All eight are in [concept_art](concept_art/README.md).

## Art style (open)

Six styles, each drawn in all eight stations. **Footage is the proposed pick. Gabe has not chosen yet.**

![Walking through New York in the footage style](concept_art/clips/footage_new_york.webp)

| Style | For | Against |
|---|---|---|
| **Footage** (proposed) | Real stations and real people, seen through a camera on your chest. It looks like the commuter videos the game comes from. Faces are blurred, so there are none to build | A crowd this real is the most work, and the lens must never blur a sign |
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
6. **The ticket.** Your time, the seconds you had to spare and the seed, so someone else can race the same station.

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

- Which art style?
- Which cities are in, and in what order?
- How do you get to the next city?
- Real line names, or made-up ones?
- How long is a run, and what happens when you miss the train?
- Is a run one station, or a chain of trains until you miss one?
- What does bumping into someone cost?
- Can you run at all?
- Is there a daily station? Ghosts? Leaderboards?
- Is there a commentator, and in which language?
- What do we build it with, and where does it run first?

## Where it stands

Nothing is playable yet. The city, style and camera pictures and the clips are AI-generated sketches, so small details drift. The pictures in `looks`, `run` and `seeds` come from a small generator that builds a platform, a set of ticket gates or a three-way fork from a seed and renders a still. It only knows a Japanese station so far, and the rooms do not connect into a full station yet.
