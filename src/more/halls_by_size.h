#pragma once
// Times Square answers a step according to the room around it. The big hall keeps it a little
// longer, the ramp throws it between two walls, and the passages swallow it almost at once.
// People in coats soak up some of every answer, so a packed hall never rings like an empty one.
namespace halls_by_size {
inline float steps = -1;
inline int played = 0;
inline Idea idea{{.name = "halls_by_size", .about = "each hall answers by its size", .start = [](Game &) { steps = -1; }, .sound = [](Game &g, Sounds &s, float) {
  const float was = std::exchange(steps, g.you.steps);
  if (g.station->name != "times_sq" || was < 0 || std::floor(g.you.steps) <= std::floor(was) || g.you.steps - was > .5f || g.inside() >= 0) return;
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  const char *room = zone.starts_with("hall42") || zone == "north_ent" ? "big"
                   : zone == "pa_ramp" ? "ramp"
                   : zone == "pa_passage" || zone.starts_with("upper_") || zone == "lower" || zone.ends_with("_40") ? "passage"
                   : zone.starts_with("tr_") || zone.starts_with("up_") || zone.starts_with("ex_") ? nullptr : "platform";
  if (!room) return;
  int near = 0;
  for (int i = 0; i < g.crowd.count(); i++) near += std::hypot(g.crowd.x[static_cast<size_t>(i)] - g.you.x, g.crowd.z[static_cast<size_t>(i)] - g.you.z) < 9;
  const float fast = std::hypot(g.you.vx, g.you.vz), coats = 1 - .45f * std::min(1.f, static_cast<float>(near) / 45);
  const int n = played++;
  s.once(std::format("halls_by_size_{}{}", room, n % 3), coats * std::clamp(.16f + .08f * fast, 0.f, .42f), .98f + .04f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(n)), .5f);
}}};
}
