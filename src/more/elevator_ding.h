#pragma once
// The elevators arrive now and then, whether or not anybody is waiting for one.
namespace elevator_ding {
struct Lift { const char *zone; float x, d, when; int trips; };
inline std::vector<Lift> lifts;
inline Idea idea{{.name = "elevator_ding", .about = "the elevators", .start = [](Game &g) {
  lifts = {{"hall", -18.9f, 43.1f, 0, 0}, {"main", 62.2f, -.7f, 0, 0}, {"l", 62.2f, -.7f, 0, 0}, {"out_se", 100.9f, 16.4f, 0, 0}, {"bway_down", -18.9f, 43.1f, 0, 0}};
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0xe1e7u);
  for (size_t i = 0; i < lifts.size(); i++) lifts[i].when = 7 + 30 * Crowd::share(dice, static_cast<uint32_t>(i * 17));
}, .sound = [](Game &g, Sounds &s, float) {
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0xe1e7u);
  for (size_t i = 0; i < lifts.size(); i++) {
    Lift &l = lifts[i];
    bool now = false;
    while (g.trip.clock >= l.when) now = g.trip.clock - l.when < .12f, l.when += 42 + 55 * Crowd::share(dice, static_cast<uint32_t>(i * 17 + ++l.trips));
    if (!now) continue;
    const Game::Place p = g.place(l.zone, l.x, l.d);
    const Game::Ear e = g.ear(p.at.x, p.at.z, p.zone, 12);
    if (e.volume > .02f) s.once("elevator_ding", .95f * e.volume, 1, e.pan);
  }
}}};
}
