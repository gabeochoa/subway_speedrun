# Subway Speedrun

A first-person game about getting across a New York subway station in time to catch your next train.

"Decided" is what Gabe has said so far. Anything marked proposed or open can still change.

## The idea

Your train pulls in and you are told one thing: make it to the 7:05, the uptown 6 to Pelham Bay Park. The doors open and the clock starts.

You read signs to find the way, and you walk through a crowd of people who are all going somewhere else. It comes from [competitive walking videos](research/competitive_walking.md), where ordinary walking turns into a race. The game plays it completely straight. No jokes and no commentator.

It all happens in the New York subway, as close to the real one as we can get it. New York comes first and everything else waits. A perfect run feels like a puzzle clicking into place.

## A run (decided)

1. **Five seconds.** Your train pulls in and you read where to be. You are always at the best door for it. Nobody says why you are in a hurry.
2. **Doors open.** The clock starts. The goal stays in the corner of the screen for now.
3. **Find the way.** This is the hard part, harder than the crowd.
4. **Make the doors.** Or watch them close in your face and the train slide away. Then you wait for the next one, with a worse time.

- One trip, door to door, takes at most about five minutes.
- Two ways to play: a single trip, or a chain of trips. A chain can last up to 30 minutes, with 15 to 30 seconds to breathe on each train.
- The goal can also be a street exit.
- Your start and your train can be anywhere on the map. So far they are both at Union Sq.

## Finding the way (decided)

- Signs never lie, and they say what the real ones say: the letter, uptown or downtown, and where it goes.
- You always know which train you came in on, so you can work out which stairs are yours.
- You have to read them. Some trains share a color and a letter but go to different places, or one of them is an express.
- You never need to see color to play. Every train has a letter, and the rush hour ones come in a diamond.
- There is no map before the doors open. Some walls have one, but it does not show where you are.
- Four or five ways will get you there in time, and some are faster than others. You should never feel like you are only following everybody else.
- A few shortcuts are on no sign.
- A wrong turn costs what it would in real life: the wrong platform means back up and around.
- You can stop and ask staff. They point the right way, and it costs you time.
- Loudspeakers are atmosphere, not clues.

## Walking (decided)

- You walk fast, 2.8 metres a second, and hurry at 4 for up to 20 seconds before you are out of breath. The quickest people around you do about 2.
- Turning and stopping feel real.
- Bumping into someone is a full stumble. You can give people a polite nudge.
- You turn sideways by yourself to squeeze through a gap. Try it and see.
- Staying behind a fast walker keeps your path clear.
- You can skip the last few stairs and walk up escalators.
- Turnstiles want a tap at the right moment, and the reader is on your right, like in New York. They are only at the street, because changing trains never takes you out.
- The street stairs come up on a real street at five past seven in the evening. People walk off down the sidewalk and are gone, and new ones come in the same way.
- You see your hands, your feet and your reflection. Your hands are empty. Carrying a coffee could be a harder mode later.
- The camera is held low and tilted down, like a phone in one hand. Look down and you see yourself: hands, legs and shoes.
- A hit throws you off for a few seconds, not just for a moment.
- The good moves: split a gap, ride behind someone fast, wait and then go, hug the wall, go against the flow, take the stairs while everyone waits for the escalator.
- The camera moves like a real one, and you can turn that off.
- No speed number on screen.

## People (decided)

- How packed it is depends on the seed, but there is always a way to pass. About 80% of the people going your way in the first version is the most there should be.
- Faces are always blurred. Nobody gets a real one.
- They ignore you until you bump into them. Then they stop and look.
- You get no warning before someone turns, but they turn for a reason you can see, like a trash can, a map or the stairs.
- Nobody is racing you.

Everybody comes in somewhere and is trying to get somewhere: a train, or the street. Every time the way splits there is a chance they have forgotten which way is theirs. They take another one, notice after a while, stop, look around, and turn back. How likely that is depends on who they are.

| Who | Walks at | Forgets the way | Stops | Keeps left |
|---|---|---|---|---|
| Local | 1.35 to 1.75 m/s | 2% | almost never | 1% |
| In a hurry | 1.8 to 2.1 | never | never | never |
| On their phone | 0.85 to 1.15, weaving about | 6% | now and then | 10% |
| Visitor | 1.1 to 1.4 | 15% | now and then | 10% |
| Tourist | 0.85 to 1.15 | 40% | every 12 seconds, to look around | 45% |

You can tell a tourist by the clothes: shorts, bright shirts, white sneakers. Suits and dark coats are locals. Friends stay together, so when one gets lost they all do.

Most of the seats in the trains are taken, and about half of the ones on the benches. Nearly half of the people sitting down are on their phones. So is everybody the crowd calls "on their phone": they walk along looking at it.

The busier it gets, the more everybody goes by the rules: keep right, single file, no stopping. That includes the tourists. On a crowded staircase 99 out of 100 people are on their right half, so there is always a lane for the people coming the other way, and for you.

Every train takes people on, and lets people off out of every car. Most people waiting let the others off first. The ones on their phone do not.

These are the walkers still to come, and the ones that are in already:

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

## The subway (decided)

- New York only for now, and as New York as possible.
- The map is the real one. We took the stations, platforms, trains, exits and transfers from public data and drew it ourselves: [map/nyc](map/nyc/README.md).
- Stations and trains are built from photos and walk-through videos of the real ones, down to the color of the columns.
- Stations keep their real shape: which platform is under which, where the stairs go, how the signs read. Lengths are rounded.
- You change trains without going outside. In the whole system there are two places where the free transfer is a walk on the street: Lexington Av/63 St to 59 St, and Junius St to Livonia Av.
- The map never changes, so you can learn it.
- It has stairs, escalators, elevators, turnstiles, newsstands and open-air platforms.
- Stand on the right, walk on the left.
- Footsteps are real shoes on tile.

![The subway map, drawn from the data](map/nyc/map.png)

### Other cities, later

The first idea was one giant underground made of twelve cities, with 237 stations on ten floors. [That map](map/map.png) is parked. If other cities come back, each is its own place with its own chimes, its own side of the escalator and station names a local would know.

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

- A seed is a short code of up to eight letters and numbers. Press T and type one in to play it.
- It sets everything: where you start, where you go, how busy it is, and what is wrong today. Closed tunnels, broken escalators, stairs shut halfway through, mopped floors, the time of day, a crowd from an event, a train unloading in front of you.
- A new seed every time you play.
- One daily seed that everybody gets. Only your first try counts, but you can keep playing it.
- A few famous trips to learn on.
- At the end you get a ticket with your time. You share a run as a short vertical clip, with your path, the seed, and room to talk over it.

## Borrowed from Trackmania (proposed)

The longer notes are in [research/trackmania.md](research/trackmania.md), and [research/speedrun_games.md](research/speedrun_games.md) is about what people like and hate in all of them.

- **Restart in an instant.** One button, same trip, same people in the same places.
- **Medals for every seed.** The computer plays every trip itself, as well as it can, and the medals are measured against that run.
- **A plus or minus along the way**, against your best.
- **The best human run.** The game keeps your fastest run on every trip and plays it back, next to the tool-assisted one. A saved run that no longer works, because the station or the crowd changed, is thrown away.
- **A run is the seed plus your button presses.** That makes ghosts, clips and checked records small and exact.
- **About 25 named trips**, so rivals have the same thing to chase.
- **Don't fence off the shortcuts players invent.**

## Art style

Footage, picked from six styles. This is the game running in Afterhours, not a sketch:

![Tool-assisted perfect run: off the 6 at one end and up to the street at the other](concept_art/engine_test/trip.webp)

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

The same seed and the same keys give exactly the same run every time and on every computer, which ghosts, restarts and the daily all need. Everything about a person comes out of their own dice, so what you do only changes the people you get in the way of. `zig build test` checks all that, with a second game that has to end up like the first.

Still to solve:

- **Light for 445 stations.** Union Sq takes five minutes to light and 39 MB to keep. Most stations are a lot smaller, but the whole system would still be a few gigabytes, so the pieces need to repeat.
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
- Which stations come after Union Sq, and do you ride between them?
- Where does it run first, and what does it cost?

## Where it stands

You can play 14 St-Union Sq, built from a [scan of the real one](CREDITS.md), with all ten tracks, every staircase and all twelve ways up to the street. The L runs along the bottom. The N Q R W and the 4 5 6 cross over it a floor up, and the mezzanine sits on top of everything.

- The seed picks a trip. Mostly you change trains. Sometimes you come in off the street and tap in, and sometimes you have to find an exit.
- The seed is on the screen the whole time. Off a train, the clock starts when the doors open. At the top of the stairs there are no doors to wait for, so you get 3, 2, 1, go.
- There are five ways up from the L platform. One staircase goes to each Broadway platform. The long escalator goes straight up to 14 St & 4 Av, and the stairs beside it get there in two steps. At the west end, stairs come up at 14 St & Broadway, and a quiet passage leads from there around everybody.
- Broadway and the 4 5 6 are about a minute and a half apart at a normal walk. The shortest way across is the corridor past the park, then over the open cut, where you can look down through the fence and see your train come in.
- Uptown and downtown are different platforms, and locals and expresses share them. The 4 and the 5 stop on the same track, so read the letter before you get on. Wrong train, no time.
- The clocks over the platforms show which train is next, and the ones in the halls show everything that leaves near them. Before the doors open you see which train you are on, and it stays in the corner while you walk.
- Your train is standing there before the tool-assisted perfect run could reach it, so nobody loses time waiting. It leaves when it said it would.
- Trains run to a timetable. Miss yours and you wait for the next one with that letter, with a worse time.
- Between 900 and 1,500 people, depending on the seed, and more in the trains. Nobody just stands there: they are all on the way somewhere.
- Tap in within the last couple of steps before the bar and you never break stride. Too early and it refuses you.
- Play a seed again and you race your best run. There is an invisible gate wherever you come into another part of the station: a hall, the corridor, the turnstiles, a platform. At each one you see how many seconds you are ahead or behind. If you go some other way, you are compared with when that run had as far left to go as you do. Gold is the fastest you have got from one gate to the next.
- You get your time on a HurryCard, with your medal, what the next one takes, and how you did against your best run. V plays the tool-assisted perfect run. R starts the same trip again in an instant.
- Every arrow in the station is checked: follow it and the train it promises gets closer.

Three kinds of train, each with its own length, doors and seats:

| Trains | Cars | How you know them |
|---|---|---|
| L, R | R160 | Amber lights in the window, long blue benches, yellow loops on the poles |
| N, Q, W | R68 | Roll signs, ribbed sides, orange and yellow seats, some of them facing forward |
| 4, 5, 6 | R142 | Narrower, green lights, a stripe that breaks into dots, red around the headlights |

The strip over the doors shows the next four stops, from the real timetable.

The steel sides show the platform: the yellow edge, the columns in their own color, the lamps, and people as dark shapes. The windows are real glass in metal frames, so you see through them and also see the lights in them.

| Platform | Columns | Walls behind the tracks |
|---|---|---|
| L | Gold, with two rows of round rivets | White tile panels, with a brown and green mosaic |
| N Q R W | Green | White tile panels, with a green and red mosaic |
| 4 5 6 | Navy, on platforms that curve | Upright strips of white glass |

What is not like the real one yet: the elevators do not run, two escalators up to Irving Pl are missing, and a few small landings that nobody has filmed are a guess. The ads are made up. Some 6 trains are older cars with red seats, and the N and Q sometimes run other cars too.

| Medal | Your time |
|---|---|
| Top time | within 4% of the tool-assisted perfect run |
| Gold | within 15% |
| Silver | within 35% |
| Bronze | you made your train |

The tool-assisted perfect run is played by the computer while you play yours. It has your walking speed, your breath and the same crowd. Every two seconds it goes back to its three best attempts and carries on from each of them in six ways, and the fastest one that gets there is the perfect run. A search three times as big was only about 1% faster.

One ordinary good run by the computer, with no going back, gets gold or better on about three trips in four. One that never hurries gets bronze.

Next: suitcases and photo stops, things that go wrong (a closed stair, a dead escalator), ghosts, and a second station to ride to.

The city, style and camera pictures are AI-generated sketches, so small details drift.
