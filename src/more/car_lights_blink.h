#pragma once
// The lights go out for a moment where the third rail has a gap, coming in and going out.
namespace carblink {
// How far into a blink we are, or -1. A blink flickers before it settles.
inline float at(Game &g) {
  const int t = g.inside();
  if (t < 0 || !g.riding()) return -1;
  const Train::Visit *v = g.trip.trains[static_cast<size_t>(t)].visit(g.trip.clock);
  if (!v) return -1;
  for (float start : {v->due - 4.7f, v->leaves + 2.2f}) {
    const float x = g.trip.clock - start;
    if (x >= 0 && x < 1.05f) return x;
  }
  return -1;
}
inline bool dark(float x) { return x >= 0 && (x < .34f || (x > .48f && x < .92f)); }
}  // namespace carblink

static Idea car_lights_blink({.name = "car_lights_blink",
                              .about = "The car lights blink over a gap in the third rail", .part = true,
                              .things = [](Game &g, const View &, const Zones &) {
                                if (flickering_lights > 0 && carblink::dark(carblink::at(g))) g.film.looks.push_back("car_lights_blink");
                              },
                              .sound = [](Game &g, Sounds &s, float dt) {
                                const float x = carblink::at(g);
                                if (flickering_lights > 0 && x >= 0 && x - dt < 0) s.once("car_lights_blink", .45f);
                              }});
