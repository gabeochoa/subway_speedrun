# Subway Speedrun

A first-person game about getting through a Japanese subway station in time to catch your next train.

First draft. "Decided" is what Gabe has said so far. Anything marked proposed or open can still change.

## The idea

Your train pulls in and you are told one thing: make it to the 7:05pm Asakusa Line, red ring, letter A. The doors open and you have until that train leaves.

You read signs to find the way, and you walk through a crowd of people who are all going somewhere else. It borrows its attitude from commuter POV videos, where ordinary walking gets called like a sport: split the gap, draft behind the fast suitcase, know the map better than everyone else.

## Decided

- First person, 3D, set in a Japanese subway station.
- Two skills: reading the signs, and competitive walking.
- You learn the goal as your train pulls up. It gives you a line, a time and a colored ring.
- Stations are generated from a seed, so each one is different.
- The look is clean, minimal and dithered, a step up in detail from Return of the Obra Dinn. It has color, and you can always read it well enough to navigate.

## One run (proposed)

1. **The goal.** The screen over the train doors tells you where to be.
2. **Doors open.** You step into the crowd and look for the ring.
3. **Follow the signs.** Ring, letter, arrow. Every fork is a decision at walking speed.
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

## How it looks (open)

There are two separate choices: the world, and the finish on top of it. All the pictures are in [concept_art](concept_art/README.md).

### Worlds

| World | What it is | What it changes about playing |
|---|---|---|
| See-through station | Floors and walls are line drawings | You can see your train three floors down and plan a route to it |
| Subway map | You walk on the map. Each line is a ribbon | People wear the color of the line they are walking to, so you can tell where they will turn |
| Toy box | Wooden blocks and kokeshi dolls on a tatami floor | People wobble and tip over when you bump them |
| Paper pop-up | A layered paper book with flat cut-out people | When someone turns sideways they are nearly gone, and a gap opens |
| Concrete giant | A huge concrete hall with signs painted ten meters tall | You know where to go from far away. Getting there is the problem |
| Umbrella night | Rain, neon and a platform full of umbrellas | The umbrellas hide the signs, so you read them upside down in the puddles |
| Sea station | Rows of colored torii gates over shallow water | You follow gates instead of corridors, through see-through ghosts |
| Street circuit | The station is a race track | Kerbs and a racing line show the fast way around each corner |

### Finishes

Soft color, ink, PC-98, city pop, woodblock, last train, riso print and manga. These are filters over the same 3D scene, so any of them can go on any world.

## Open questions

- How long is a run, and what happens when you miss the train?
- Is a run one station, or a chain of trains until you miss one?
- What does bumping into someone cost?
- Can you run at all?
- Is there a daily station? Ghosts? Leaderboards?
- Is there a commentator, and in which language?
- What do we build it with, and where does it run first?

## Where it stands

Nothing is playable yet. The pictures in `looks`, `run` and `seeds` come from a small generator that builds a platform, a set of ticket gates or a three-way fork from a seed and renders a still. The rooms do not connect into a full station yet.
