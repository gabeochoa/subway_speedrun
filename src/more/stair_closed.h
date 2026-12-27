#pragma once
// One stair on the quickest way is taped off, a different one for every seed. The game checks
// there is another way round before it closes anything, and the floor plan doesn't change.
namespace closed_mode {
struct State {
  std::unordered_set<size_t> blocked;
  float x = 0, z = 0, y = 0, turn = 0, was_x = 0, was_z = 0;
  size_t zone = 0;
  bool on = false;
};
inline State &state() { static State s; return s; }
inline bool way_round(Game &g, const std::unordered_set<size_t> &blocked, size_t from) {
  const FloorPlan &f = *g.floor;
  std::vector<uint8_t> seen(f.open.size(), 0);
  std::vector<size_t> queue{from};
  Doors open; open.shut.fill(false), open.showing.fill(0);
  seen[queue[0]] = 1;
  const size_t route = g.trip.to * f.tastes;
  for (size_t at = 0; at < queue.size(); at++) {
    const size_t c = queue[at];
    if (f.left(route, c) < 7.f) return true;
    const int x = static_cast<int>(c % static_cast<size_t>(f.w)), z = static_cast<int>(c / static_cast<size_t>(f.w));
    std::vector<size_t> next;
    for (auto [dx, dz] : {std::pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) next.push_back(static_cast<size_t>(f.at(x + dx, z + dz)));
    for (const uint8_t hop : {f.hop_at(c, open), f.twin[c]}) if (hop) next.push_back(static_cast<size_t>(f.cell(f.x0 + (x + .5f) * FloorPlan::CELL + f.hops[hop].x, f.z0 + (z + .5f) * FloorPlan::CELL + f.hops[hop].z)));
    for (const size_t n : next)
      if (f.open[n] && !seen[n] && !blocked.contains(n)) seen[n] = 1, queue.push_back(n);
  }
  return false;
}
}  // namespace closed_mode

static Idea stair_closed({.name = "stair_closed",
                          .about = "One stair on the quickest way is taped off",
                          .start = [](Game &g) {
                            g.by_hand = false;
                            closed_mode::State &s = closed_mode::state(); s = {};
                            const FloorPlan &f = *g.floor;
                            if (!g.riding()) return;
                            struct Entry { float x, z, turn; size_t cell, before; };
                            Doors open; open.shut.fill(false), open.showing.fill(0);
                            size_t before = static_cast<size_t>(f.cell(g.you.x, g.you.z));
                            std::vector<Entry> entries;
                            float x = g.you.x, z = g.you.z;
                            const size_t route = g.trip.to * f.tastes;
                            bool was_steep = false;
                            for (int i = 0; i < 2400; i++) {
                              const size_t c = static_cast<size_t>(f.cell(x, z));
                              if (f.left(route, c) < 1.2f) break;
                              const uint8_t way = f.way(route, c);
                              if (way == FloorPlan::STUCK) break;
                              const float a = static_cast<float>(way) / 254 * 2 * PI_F;
                              if (f.steep[c] && !was_steep && !f.belt[c]) entries.push_back({x, z, a, c, before});
                              was_steep = f.steep[c];
                              if (!f.steep[c]) before = c;
                              if (const uint8_t hop = f.hop_at(c, open)) { x += f.hops[hop].x, z += f.hops[hop].z; continue; }
                              x += std::sin(a) * .3f, z += std::cos(a) * .3f;
                              if (!f.walkable(x, z)) x -= std::sin(a) * .18f, z -= std::cos(a) * .18f;
                            }
                            if (entries.empty()) return;
                            const size_t first = Crowd::scramble(g.options.seed.number() * 104729 + 7) % entries.size();
                            for (size_t k = 0; k < entries.size(); k++) {
                              const Entry &e = entries[(first + k) % entries.size()];
                              std::unordered_set<size_t> blocked{e.cell};
                              std::vector<size_t> queue{e.cell};
                              for (size_t at = 0; at < queue.size(); at++) {
                                const size_t c = queue[at];
                                const int cx = static_cast<int>(c % static_cast<size_t>(f.w)), cz = static_cast<int>(c / static_cast<size_t>(f.w));
                                for (auto [dx, dz] : {std::pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                                  const size_t n = static_cast<size_t>(f.at(cx + dx, cz + dz));
                                  if (f.steep[n] && f.zone[n] == f.zone[e.cell] && blocked.insert(n).second) queue.push_back(n);
                                }
                              }
                              if (!closed_mode::way_round(g, blocked, e.before)) continue;
                              s.blocked = blocked, s.x = e.x, s.z = e.z, s.turn = e.turn, s.zone = f.zone[e.cell], s.y = f.height(e.x, e.z), s.on = true;
                              return;
                            }
                          },
                          .step = [](Game &g) {
                            g.by_hand = false;
                            closed_mode::State &s = closed_mode::state();
                            if (!s.on) return;
                            if (s.blocked.contains(g.here())) g.you.x = s.was_x, g.you.z = s.was_z, g.you.vx *= .2f, g.you.vz *= .2f;
                            else s.was_x = g.you.x, s.was_z = g.you.z;
                          },
                          .things = [](Game &g, const View &, const Zones &) {
                            closed_mode::State &s = closed_mode::state();
                            if (!s.on) return;
                            const Spot shift = g.floor->shift[s.zone];
                            const float across_x = std::cos(s.turn), across_z = -std::sin(s.turn);
                            for (const float up : {.55f, 1.0f})
                              for (int i = -8; i <= 8; i++) {
                                const float d = i * .16f, sag = .07f * (1 - d * d / 1.7f);
                                g.sprites.add({s.x + shift.x + across_x * d, s.y + up - sag, s.z + shift.z + across_z * d}, .085f, i % 2 ? Sprites::Color{1.2f, .42f, .05f, 1, 0} : Sprites::Color{.12f, .10f, .09f, 1, 0}, Sprites::SQUARE, .38f);
                              }
                            for (const float d : {-1.25f, 1.25f})
                              g.sprites.add({s.x + shift.x + across_x * d, s.y + .28f, s.z + shift.z + across_z * d}, .20f, {1.1f, .38f, .04f, 1, 0}, Sprites::DISC, 1.5f);
                          },
                          .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = "A stair is closed";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                          .usual = 0});
