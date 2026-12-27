#pragma once
// Another person wants the same train, from the same door. They are quick without being perfect,
// so mostly you see their back and sometimes they see yours.
namespace rival_mode {
struct State { Player who; bool on = false; float done = 0; };
inline State &state() { static State s; return s; }
}
static Idea somebody_else({.name = "somebody_else",
                           .about = "Another person hurries for the same train",
                           .start = [](Game &g) {
                             g.by_hand = false;
                             rival_mode::State &s = rival_mode::state(); s = {};
                             s.who = g.you, s.who.alone = true, s.who.x += .55f, s.who.last_x = s.who.x, s.on = g.riding();
                           },
                           .step = [](Game &g) {
                             g.by_hand = false;
                             rival_mode::State &s = rival_mode::state();
                             if (!s.on || s.done) return;
                             s.who.held = g.trip.state != Trip::WALKING;
                             if (g.beat % 4 == 0) s.who.notice(g.crowd, 5.5f);
                             // Quicker than a walker, slower than somebody who knows every corner.
                             s.who.step(g.crowd, 1);
                             s.who.vx *= 1.012f, s.who.vz *= 1.012f;
                             const size_t here = static_cast<size_t>(g.floor->cell(s.who.x, s.who.z));
                             if (g.trip.state == Trip::WALKING && ((g.trip.boards >= 0 && g.floor->car[g.floor->zone[here]] == g.trip.boards) || (g.trip.boards < 0 && g.floor->goals[g.trip.to].street == g.floor->zone[here]))) s.done = g.trip.lasted();
                           },
                           .people = [](Game &g, std::vector<CrowdView::Seat> &sitters) {
                             rival_mode::State &s = rival_mode::state();
                             if (!s.on) return;
                             Player &r = s.who;
                             const size_t here = static_cast<size_t>(g.floor->cell(r.x, r.z));
                             const Spot shift = g.floor->shift[g.floor->zone[here]];
                             float up = 0, turn = 0; Spot carried{0, 0};
                             if (const int t = g.floor->car[g.floor->zone[here]]; t >= 0) {
                               const Berth::Moved m = g.floor->trains[static_cast<size_t>(t)].carry({r.x, r.z}, g.gone[static_cast<size_t>(t)]);
                               carried = {m.at.x - r.x, m.at.z - r.z}, up = m.up, turn = m.turn;
                             }
                             const float fast = std::hypot(r.vx, r.vz);
                             sitters.push_back({r.x, g.floor->height(r.x, r.z) + up, r.z, r.yaw + turn, std::fmod(r.steps * 12.f, 24.f), 0, fast > .4f ? 0.f : 1.f, 3.62f, shift.x + carried.x, shift.z + carried.z});
                           },
                           .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = rival_mode::state().done ? std::format("They made it in {:.2f}s", rival_mode::state().done) : "Somebody else wants the same train";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                           .usual = 0});
