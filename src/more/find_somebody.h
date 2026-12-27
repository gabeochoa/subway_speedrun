#pragma once
// A friend in a yellow coat is waiting somewhere in the station. They tell you what the
// nearest sign says, and the clock stops when you reach them.
namespace friend_mode {
struct State { float x = 0, z = 0, y = 0; size_t zone = 0; std::string where; float found = 0; bool on = false; };
inline State &state() { static State s; return s; }
}
static Idea find_somebody({.name = "find_somebody",
                           .about = "Find a friend in a yellow coat from one clue",
                           .start = [](Game &g) {
                             g.by_hand = false;
                             friend_mode::State &s = friend_mode::state(); s = {};
                             const FloorPlan &f = *g.floor;
                             std::vector<size_t> spots;
                             for (size_t c = 0; c < f.open.size(); c += 29) {
                               const size_t z = f.zone[c];
                               if (f.open[c] && !f.steep[c] && f.wall[c] > 1.1f && f.car[z] < 0 && f.place[z] >= 0) spots.push_back(c);
                             }
                             if (spots.empty()) return;
                             const size_t c = spots[Crowd::scramble(g.options.seed.number() * 7919 + 43) % spots.size()];
                             s.x = f.x0 + (static_cast<float>(c % static_cast<size_t>(f.w)) + .5f) * FloorPlan::CELL;
                             s.z = f.z0 + (static_cast<float>(c / static_cast<size_t>(f.w)) + .5f) * FloorPlan::CELL;
                             s.y = f.height(s.x, s.z), s.zone = f.zone[c], s.where = f.places[static_cast<size_t>(f.place[s.zone])], s.on = true;
                             std::erase(s.where, '('), std::erase(s.where, ')');
                             if (s.where.size() > 1 && s.where[1] == ' ') s.where = "the " + s.where;
                           },
                           .step = [](Game &g) {
                             g.by_hand = false;
                             friend_mode::State &s = friend_mode::state();
                             if (s.on && !s.found && g.floor->zone[g.here()] == s.zone && std::hypot(g.you.x - s.x, g.you.z - s.z) < 1.6f) s.found = g.trip.lasted(), g.over = true;
                             if (s.found) g.you.vx = g.you.vz = 0;
                           },
                           .people = [](Game &g, std::vector<CrowdView::Seat> &sitters) {
                             friend_mode::State &s = friend_mode::state();
                             if (!s.on) return;
                             const Spot shift = g.floor->shift[s.zone];
                             sitters.push_back({s.x, s.y, s.z, 2.4f, 0, std::fmod(g.crowd.time() * 3.f, 24.f), 1, 10.46f, shift.x, shift.z});
                           },
                           .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = friend_mode::state().found ? std::format("Found them   {:.2f}s", friend_mode::state().found) : std::format("Yellow coat   \"the sign says {}\"", friend_mode::state().where);
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                           .usual = 0});
