#pragma once
// Five a cappella singers against the tile in the main hall at Times Sq, with a card, a cap for
// money and a phone filming them from the side. Nobody has an instrument: the man in the black
// jacket does the drums with his mouth, the bass sings under the other three, and the lead is
// a step out of the line. The song in tools/things/harmony_singers.py is twenty bars at a hundred
// beats a minute, and every clock here is that bar and beat, so a build gathers them low, the
// drop steps them out, and the drums stopping is something you can see from down the hall. The
// crowd gets a second and a half of steps before a trip starts, which is why the music does too.
namespace harmony_singers {
inline bool here(Game &g) { return g.riding() && musicians::there("harmony_singers", g.station->name, g.options.seed.number()); }
// Where somebody is in the song: which two posed frames, and how far between them. The ways are
// quiet to sway, quiet to the low gather, and the gather up into the drop, the last chorus or a
// step (tools/playing/harmony_singers.py), so parts only ever change where two ways share a
// frame and nobody jumps.
inline std::pair<float, float> in_the_song(float now) {
  const float bars = std::fmod(std::fmod(now, 48.f) + 48, 48.f) / 2.4f;  // twenty bars, 2.4 seconds apiece
  const int bar = static_cast<int>(bars);
  const float beat = (bars - static_cast<float>(bar)) * 4;
  const auto bounce = [&](float high) { return high * std::pow(std::sin(PI_F * (beat - std::floor(beat))), .6f); };
  const auto build = [&](float from) { return std::clamp(from + beat / 8 - .055f * std::pow(std::sin(PI_F * (beat - std::floor(beat))), .8f), 0.f, 1.f); };
  if (bar == 19 || bar == 11) return {1, build(0)};        // the drums come in under the chord
  if (bar == 0 || bar == 12) return {1, build(.5f)};       // and everybody gathers for it
  if (bar <= 2) return {2, bounce(1)};                     // the drop
  if (bar <= 4) return {4, bounce(.94f)};                  // still loud, one toe out
  if (bar <= 8) return {2, bounce(.62f)};                  // the verse, knees but no show
  if (bar <= 16 && bar >= 13) return {3, bounce(1)};       // the last chorus
  // The drums stop, twice. A beat and a half to stand up out of the gather, then one slow sway
  // across what is left of the two bars, ending where the next build needs them.
  const float since = static_cast<float>(bar == 9 || bar == 17 ? 0 : 4) + beat;
  if (since < 1.5f) return {1, 1 - since / 1.5f};
  return {0, std::sin(PI_F * (since - 1.5f) / 6.5f)};
}
inline Idea idea{
    {.name = "harmony_singers",
     .about = "five a cappella singers with a beatboxer in the hall at Times Sq", .part = true,
     .people =
         [](Game &g, std::vector<CrowdView::Seat> &out) {
           if (!here(g)) return;
           const float now = g.crowd.time() - 1.5f;
           // Almost a straight line a step off the tile, the way groups stand when they have to
           // hear each other over a station: the ends turned in, the lead out of it a little.
           // December clothes, dark coats and hoodies, jackets open because they are moving.
           // Only the beatboxer is exactly on the beat.
           struct Singer { float x, d, faces, who, late; };
           const Singer group[] = {
               {31.20f, 68.12f, 164, 22.50f, 0},       // the drums, in the black jacket
               {32.10f, 68.34f, 174, 13.62f, .020f},   // alto, in the brown coat
               {33.00f, 67.98f, 181, 17.46f, .010f},   // lead, in the olive coat
               {33.90f, 68.34f, 187, 32.38f, .035f},   // tenor, in the black hoodie
               {34.80f, 68.12f, 197, 34.50f, .014f},   // bass
           };
           for (const Singer &who : group) {
             const auto [way, idle] = in_the_song(now - who.late);
             CrowdView::Seat s = g.somebody(g.place("hall42", who.x, who.d), who.faces, who.who, CrowdView::PLAYING + way);
             s.idle = idle;
             out.push_back(s);
           }
           // A loose half circle of people who have stopped, well back and far enough apart that
           // the hall walks between them.
           out.push_back(g.somebody(g.place("hall42", 30.00f, 65.40f), 47, 13.56f));
           out.push_back(g.somebody(g.place("hall42", 31.80f, 64.40f), 17, 24.38f));
           out.push_back(g.somebody(g.place("hall42", 34.40f, 64.40f), 340, 18.67f));
           out.push_back(g.somebody(g.place("hall42", 36.20f, 65.60f), 309, 30.44f));
         },
     .things =
         [](Game &g, const View &, const Zones &) {
           auto &placed = g.station->rooms.piece("harmony_singers").placed;
           placed.clear();
           if (here(g)) placed.push_back(Game::stands(g.place("hall42", 33.03f, 67.55f), 180));
         },
     .sound =
         [](Game &g, Sounds &s, float) {
           if (!here(g)) return;
           const Game::Place at = g.place("hall42", 33.f, 67.8f);
           const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 10);
           const Berth::Moved me = g.where();
           const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
           const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
           // Both asked for even when they are too far to hear, so the two loops start together
           // and keep time with the five of them. Down the hall it is tile and the bass.
           s.loop("harmony_close", .62f * ear.volume * close_by, ear.pan);
           s.loop("harmony_far", .62f * ear.volume * (1 - close_by * .82f), ear.pan);
         }}};
}
