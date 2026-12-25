# Subway Speedrun

A first-person game about getting across a giant underground in time to catch your next train.

"Decided" is what Gabe has said so far. Anything marked proposed or open can still change.

## The idea

Your train pulls in and you are told one thing: make it to the 7:05pm Asakusa Line, red ring, letter A. The doors open and the clock starts.

You read signs to find the way, and you walk through a crowd of people who are all going somewhere else. It comes from [competitive walking videos](research/competitive_walking.md), where ordinary walking turns into a race. The game plays it completely straight. No jokes and no commentator.

It all happens in one giant underground: 237 stations on ten floors, every one joined to the next by tunnels you can walk. A perfect run feels like a puzzle clicking into place.

## A run (decided)

1. **Five seconds.** Your train pulls in and you read where to be. You are always at the best door for it. Nobody says why you are in a hurry.
2. **Doors open.** The clock starts. The goal stays in the corner of the screen for now.
3. **Find the way.** This is the hard part, harder than the crowd.
4. **Make the doors.** Or watch them close in your face and the train slide away. Then you wait for the next one, with a worse time.

- One trip, door to door, takes at most about five minutes.
- Two ways to play: a single trip, or a chain of trips. A chain can last up to 30 minutes, with 15 to 30 seconds to breathe on each train.
- The goal can also be a street exit.
- Your start and your train can be anywhere, right across the map.

## Finding the way (decided)

- Signs never lie, and every sign is in two languages.
- You have to read them. Some trains share a color and a letter but go to different places, or one of them is an express.
- Every line has a letter in a ring, its own ring shape and its own pattern, so nobody needs to see color to play.
- There is no map before the doors open. Some walls have one, but it does not show where you are.
- Four or five ways will get you there in time, and some are faster than others.
- A few shortcuts are on no sign.
- A wrong turn costs what it would in real life: the wrong platform means back up and around.
- You can stop and ask staff. They point the right way, and it costs you time.
- Loudspeakers are atmosphere, not clues.

## Walking (decided)

- You walk, with short bursts that tire you out.
- Turning and stopping feel real.
- Bumping into someone is a full stumble. You can give people a polite nudge.
- You turn sideways by yourself to squeeze through a gap. Try it and see.
- Staying behind a fast walker keeps your path clear.
- You can skip the last few stairs and walk up escalators.
- Ticket gates want a tap at the right moment.
- You see your hands, your feet and your reflection. Your hands are empty. Carrying a coffee could be a harder mode later.
- The camera is held low and tilted down, like a phone in one hand.
- A hit throws you off for a few seconds, not just for a moment.
- The good moves: split a gap, ride behind someone fast, wait and then go, hug the wall, go against the flow, take the stairs while everyone waits for the escalator.
- The camera moves like a real one, and you can turn that off.
- No speed number on screen.

## People (decided)

- As many as the machine can handle, at a high frame rate. How packed it is depends on the seed.
- Faces are always blurred. Nobody gets a real one.
- They ignore you until you bump into them. Then they stop and look.
- You get no warning before someone turns, but they turn for a reason you can see, like a trash can, a map or the stairs.
- Nobody is racing you.

| Walker | What they do |
|---|---|
| Phone walker | Drifts and never looks up |
| Suitcase | Turns slowly and has a long tail |
| Wall of two or three | No gap until they turn |
| The drifter | Slow, and slides into you every time you try to pass |
| The one behind | Hidden by somebody tall until it is too late |
| Photo stop | One poses, one takes the picture, and everybody walks around |
| Wrong way | Comes at you through the same turnstile |
| Sudden stop | Stops with no warning |
| The pacer | Fast and straight. Follow them |
| Lost tourist | Stands right under the sign you need |

![Six kinds of walker](concept_art/walkers.png)

## The underground (decided)

- 237 stations, ten floors, a million colors, and every station can be reached on foot. The bottom floor is just a normal station.
- Each area is one real city, with station names a local would know. New York is the biggest.
- It is inspired by those subways and does not copy them.
- It has stairs, escalators, lifts, ticket gates, moving walkways, shops and open-air platforms. Open-air platforms are the only time you go outside.
- The side people stand on changes from area to area. Let it trip you up.
- Every area has its own chimes and announcements. Footsteps are real shoes on tile.
- The map never changes, so you can learn it by its shops, art, clocks and floors.
- Trains carry you between areas. A little under half of all station pairs can be walked in five minutes, and trains cover the rest.
- Cities: New York, Montreal, Tokyo, London, Paris, Osaka, Seoul, Rome, San Francisco, Mexico City, Stockholm and Hong Kong.

The first draft of the whole map, with real neighborhood names in all twelve cities. The data is in [map](map/underground.json), and there is [a picture of each floor](map/floors.png).

![A first draft of the map](map/map.png)

What some of the areas ask of you (proposed):

| Area | How it looks | What it asks of you |
|---|---|---|
| Montreal | 1960s poster colors, huge tile circles, tall halls | Follow a color and an arrow. Wide halls and few people |
| New York | Green steel columns, mosaics, warm light | Choose uptown or downtown. Dodge columns, buskers and rats |
| Mexico City | Hot pink walls, orange trains, a picture for every station | Follow the pictures. The crowd is much bigger |
| Stockholm | Painted caves cut out of the rock | Few people, but the tunnels bend and you can't see far ahead |
| Paris | White tiled vaults and blue enamel signs | Signs name the last stop on the line, and the corridors keep splitting |
| London | Narrow round tunnels, red trains | People stand several deep on a thin platform. Find the one gap |
| Hong Kong | Bright mosaic walls and giant calligraphy | Two fast streams of people. Join the wrong one and it carries you off |
| Tokyo | White halls packed with signs | Dozens of signs at once, and people crossing from every side. One sign is yours |

Notes on the real places are in [research](research/research.md), and what makes big stations hard to walk is in [tricks](research/tricks.md).

![Montreal](concept_art/cities/1_montreal.jpg)

![Tokyo](concept_art/cities/8_tokyo.jpg)

## Seeds (decided)

- A seed is a short code of letters and numbers, printed on a train ticket.
- It sets everything: where you start, where you go, how busy it is, and what is wrong today. Closed tunnels, broken escalators, stairs shut halfway through, mopped floors, the time of day, a crowd from an event, a train unloading in front of you.
- A new seed every time you play.
- One daily seed that everybody gets. Only your first try counts, but you can keep playing it.
- A few famous trips to learn on.
- At the end you get a ticket with your time. You share a run as a short vertical clip, with your path, the seed, and room to talk over it.

## Borrowed from Trackmania (proposed)

The longer notes are in [research/trackmania.md](research/trackmania.md).

- **Restart in an instant.** One button, same trip, same people in the same places.
- **Medals for every seed.** The game finds the fastest route itself and works out bronze, silver, gold and a top time from it.
- **A plus or minus at each ticket gate**, against your best.
- **A run is the seed plus your button presses.** That makes ghosts, clips and checked records small and exact.
- **About 25 named trips**, so rivals have the same thing to chase.
- **Don't fence off the shortcuts players invent.**

## Art style

Footage, picked from six styles. This is the game running in Afterhours, not a sketch:

![A walk down a New York platform, held low like a phone](concept_art/engine_test/walk.webp)

![A walk through a hall with 8,000 people in it](concept_art/engine_test/crowd.webp)

### How many people?

20,000 people in one giant hall, at 112 frames a second.

| People in the hall | On screen | 1080p | 4K |
|---|---|---|---|
| 1,000 | 455 | 275 fps | 165 fps |
| 3,000 | 1,017 | 211 fps | 168 fps |
| 6,000 | 2,239 | 172 fps | 128 fps |
| 10,000 | 3,191 | 174 fps | 105 fps |
| 15,000 | 3,943 | 125 fps | 92 fps |
| 20,000 | 5,526 | 112 fps | 93 fps |

Measured on a 2021 MacBook Pro (M1 Pro) that was busy with other work, so expect some wobble between rows. 4K is drawn with a little less smoothing. The first test managed 156 fps with 800 people.

The same seed and the same keys give exactly the same run every time, which ghosts, restarts and the daily all need. `make test` checks that.

Still to solve:

- **Light for 237 stations.** Lighting two whole stations and the tunnels between them took about two minutes and 36 MB. At that size the full map would be a few gigabytes, so the pieces need to repeat or get smaller.
- **Shadows.** People have a soft patch of shade under them, but cast no real shadow.
- **Your reflection.**
- **Clothes.** Everyone is dressed for an office or a mild day.
- **Other machines.** It only builds on a Mac so far. A browser version needs engine work, because the web side of Afterhours can't draw 3D models yet.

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

## The finish (open)

A finish is a filter that goes over the 3D scene, so any of them can go on any art style and any city. The first idea was clean, minimal and dithered with color, a step up in detail from Return of the Obra Dinn. There are eight to choose from: soft color, ink, PC-98, city pop, woodblock, last train, riso print and manga.

## Still open

- Who tells you where to go? Maybe a text from a friend.
- What does a perfect dodge give you? Maybe speed.
- Is the clock on your wrist? You would have to look down to see it.
- Does the music speed up as time runs out?
- Which other walkers are in the way, and what is the funniest one?
- Ghosts and leaderboards
- Is there an ending, a story, or anything to unlock?
- Is the whole underground open from the start?
- Which city do we build first, and what should be playable first?
- Where does it run first, and what does it cost?

## Where it stands

The first trips are playable. Two New York stations, Flatiron on the F and Park Slope on the J, with a hall, ticket gates, a long passage and a quiet way around it.

- You ride in, read the sign, and the clock starts when the doors open.
- A trip takes about a minute and a half at a steady walk. The shortest way, with nobody in it, is about a minute.
- The seed picks which train you step off, which one you have to catch, and who is in the way. Two of the trains are both a blue J. One is an express and they leave from opposite sides of the same platform.
- Trains run to a timetable. Miss yours and another comes about a minute later, with a worse time.
- Tap the ticket gate in the last couple of steps and you never break stride. Too early and it refuses you.
- Your ticket shows your time, your medal and the next one up. R starts the same trip again in an instant.

| Medal | Your time, next to the shortest way at a good walk |
|---|---|
| Top time | up to 1.06 times as long |
| Gold | 1.15 |
| Silver | 1.3 |
| Bronze | 1.6 |

These are first guesses. A computer walker that never hurries usually gets bronze.

Next: a second way up from the platform, an escalator, people who turn for a reason, ghosts, and more of the map.

The city, style and camera pictures are AI-generated sketches, so small details drift.
