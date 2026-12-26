# What Trackmania knows about speedruns

Trackmania is a racing game where the clock is the only opponent. Players have chased records on the same short tracks for 18 years. These are the parts worth taking, checked against the sources linked below.

## Restarting costs nothing

One key puts you back at the start, with no loading and no menu. Players try one corner over and over because a bad try costs two seconds ([design notes](https://hayao.dev/docs/codex/anchor-trackmania)).

**For us:** one button restarts the same trip at any moment, with the same people standing in the same places.

## One track, four goals

Every track has bronze, silver, gold and author times. The author time is a real run by whoever made the track. The game works out the others from it: gold is 106% of it, silver 120%, bronze 150% ([medals](https://www.trackmania.wiki/wiki/STM)). A beginner and an expert play the same track for different medals.

**For us:** nobody can drive an author time for every random trip. The game can: the computer plays each trip many times over with the same legs as you, and its best run is the author time. Every seed gets medals for free.

## The clock talks to you on the way

Passing a checkpoint shows your time and how far ahead or behind your best you are ([checkpoints](https://www.trackmania.wiki/wiki/CP)). That tells you whether to keep going or restart.

**For us:** ticket gates are natural checkpoints. A small +2.4 as you tap through is enough.

## A run is its button presses

A ghost is a see-through recording of another run. The game saves what the player pressed, many times a second, and can play the run back exactly, because the same presses always give the same result ([ghosts](https://www.trackmania.wiki/w/index.php?title=Ghost&oldid=4192)).

**For us:** a run is a seed plus button presses, a few kilobytes. That gives us ghosts, replays, shareable clips and a way to check records. It only works if the crowd behaves the same every time for the same seed and the same presses.

It matters for trust too. In 2021 players found that more than ten years of records had been set with the game slowed down ([riolu](https://www.trackmania.wiki/wiki/Riolu)).

## The best shortcuts were accidents

- **A12-Speed** has an author time of 19.09. For four years nobody proved a shortcut was faster. Then one player did, and the record is now 10.41, close to half the intended time ([A12](https://www.trackmania.wiki/wiki/A12-Speed)).
- **C14-Endurance** has had four new cuts since 2011, each one starting a new record chase ([C14](https://www.trackmania.wiki/wiki/C14-Endurance)).

**For us:** hide a few shortcuts on purpose, but do not fence off the ones players invent, like cutting through a train that is standing with its doors open on both sides.

## Records need the same track

**D13-Race** has had 42 records in 17 years, from 1:11.02 down to 1:02.53. Two players once traded it eight times in two years ([D13](https://www.trackmania.wiki/wiki/D13-Race)).

**For us:** random trips keep the game fresh, but rivalries need trips everyone knows. A set of about 25 named trips would give records somewhere to live.

## Everybody, the same day

A new track goes up every evening, and people have 24 hours to set a time. The same track hosts a knockout cup three times a day ([track of the day](https://dailygamestoplay.com/games/trackmania-track-of-the-day), [cup](https://doc.trackmania.com/play/how-to-play-cotd/)).

**For us:** the daily seed, with one try that counts.

## A tower can be the whole story

**Deep Dip 2** is a 16 floor tower with no checkpoints. The first player to finish needed 36 days and 220 hours, and people watched all of it ([Deep Dip](https://en.wikipedia.org/wiki/Deep_Dip)).

**For us:** the longest possible chain across all ten floors could be the one run nobody has finished.
