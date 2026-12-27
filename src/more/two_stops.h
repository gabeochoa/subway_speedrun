#pragma once
// The trip has a stop on the way: coffee at the newsstand in the 4 5 6 hall, then your train.
// Standing at the counter for a moment is part of the time.
namespace coffee_mode {
struct State { float x = 0, z = 0; size_t zone = 0; float poured = 0, got = 0; bool on = false; };
inline State &state() { static State s; return s; }
}
static Idea two_stops({.name = "two_stops",
                       .about = "Coffee on the way, then the train",
                       .start = [](Game &g) {
                         g.by_hand = false;
                         coffee_mode::State &s = coffee_mode::state(); s = {};
                         const auto &stands = g.station->rooms.piece("newsstand").placed;
                         if (stands.empty()) return;
                         const Placed &p = stands.front();
                         s.zone = static_cast<size_t>(p.own) - 1;
                         const Spot shift = g.floor->shift[s.zone];
                         s.x = p.x - shift.x, s.z = p.z - shift.z, s.on = true;
                       },
                       .step = [](Game &g) {
                         g.by_hand = false;
                         coffee_mode::State &s = coffee_mode::state();
                         if (!s.on || s.got) return;
                         if (g.floor->zone[g.here()] == s.zone && std::hypot(g.you.x - s.x, g.you.z - s.z) < 3.4f) {
                           s.poured += Player::STEP;
                           if (s.poured > 1.6f) s.got = g.trip.lasted();
                         } else s.poured = std::max(0.f, s.poured - Player::STEP);
                         if (g.trip.state == Trip::MADE_IT && !s.got) g.trip.state = Trip::WALKING, g.over = false;
                       },
                       .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = coffee_mode::state().got ? std::format("Coffee in hand at {:.2f}s   now the train", coffee_mode::state().got) : coffee_mode::state().poured > .05f ? "They are pouring it" : "First a coffee   the newsstand in the 4 5 6 hall";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                       .usual = 0});
