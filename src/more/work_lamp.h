#pragma once
// Work lamps on tripods at the ends of platforms, with orange cords looped along the ceiling.
namespace lamp_detail {
struct Spot_ { const char *zone; float x, d, faces; };
inline constexpr Spot_ SPOTS[] = {{"l", -70, 2.2f, 205}, {"lex_down", 42.0f, 132, 205}, {"bway_up", -59.2f, 190, 170}};
}  // namespace lamp_detail

static Idea work_lamp({.name = "work_lamp",
                       .about = "Work lamps and orange cords where a gang has been",
                       .things =
                           [](Game &g, const View &, const Zones &seen) {
                             if (!g.riding()) return;
                             auto &placed = g.station->rooms.piece("work_lamp").placed;
                             placed.clear();
                             for (const lamp_detail::Spot_ &s : lamp_detail::SPOTS) {
                               const Game::Place at = g.place(s.zone, s.x, s.d);
                               if (!seen[at.zone]) continue;
                               const Placed q = Game::stands(at, s.faces);
                               placed.push_back(q);
                               for (float x : {-.26f, .26f}) {
                                 const raylib::Vector3 p = to_world(q, x, -.16f);
                                 g.sprites.add({p.x, q.y + 1.45f, p.z}, .38f, {1.2f, .98f, .60f, 1, 1});
                                 g.sprites.add({p.x, q.y + 1.45f, p.z}, .13f, {4.5f, 3.9f, 2.7f, 1, 1}, Sprites::DISC);
                               }
                               // a pool of light on the floor in front of it
                               std::array<raylib::Vector3, 4> corners;
                               int n = 0;
                               for (auto [x, d] : {std::pair{-1.6f, -2.8f}, {1.6f, -2.8f}, {1.1f, -.2f}, {-1.1f, -.2f}}) {
                                 const raylib::Vector3 p = to_world(q, x, d);
                                 corners[static_cast<size_t>(n++)] = {p.x, q.y + .02f, p.z};
                               }
                               g.sprites.quad(corners, {.85f, .70f, .45f, 1, 1}, Sprites::SOFT);
                             }
                           }});
