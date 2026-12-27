#pragma once
// Words for the sounds the trip depends on: doors, trains coming in, the reader, and somebody
// close behind you. A chime you cannot hear should not be the reason you missed a train.

namespace sound_captions {

std::string words;
float until = -1, was = -99, look = 0;
int hits = 0;

void say(const Game &g, std::string what) { words = std::move(what), until = g.trip.clock + 2; }

inline Idea idea{{
    .name = "sound_captions",
    .about = "words for the sounds, low on the screen",
    .start = [](Game &g) { words.clear(), until = -1, was = g.trip.clock, hits = 0, look = 0; },
    .step =
        [](Game &g) {
          if (!g.riding()) return;
          const float clock = g.trip.clock;
          auto passed = [&](float when) { return clock >= when && was < when; };
          const size_t here = g.floor->zone[g.here()];
          for (size_t t = 0; t < g.trip.trains.size(); t++) {
            if (!g.floor->sees[here][static_cast<size_t>(g.floor->trains[t].zone)] && static_cast<int>(t) != g.inside()) continue;
            for (const Train::Visit &v : g.trip.trains[t].visits) {
              if (passed(v.due - 6)) say(g, "[train coming in]");
              if (passed(v.due + .5f)) say(g, "[doors opening]");
              if (passed(v.leaves - 4.2f)) say(g, "[door chime]");
              if (passed(v.leaves - 1.2f)) say(g, "[doors closing]");
            }
          }
          if (g.you.heard & Player::BEEP) say(g, "[reader beep]");
          if (g.you.heard & Player::NO) say(g, "[reader refuses you]");
          if (g.you.hits > hits) hits = g.you.hits, say(g, "[you bump into somebody]");
          if (g.trip.state == Trip::WALKING && clock >= look) {
            look = clock + .5f;
            for (size_t i = 0; i < g.crowd.x.size(); i++) {
              const float dx = g.crowd.x[i] - g.you.x, dz = g.crowd.z[i] - g.you.z;
              if (std::hypot(dx, dz) < 1.1f && dx * std::sin(g.you.yaw) + dz * std::cos(g.you.yaw) < -.7f) {
                if (clock > until) say(g, "[somebody right behind you]");
                break;
              }
            }
          }
          was = clock;
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (words.empty() || g.trip.clock > until) return;
          const float wide = h.wide(h.bold, words, 34) + 52, x = w / 2 - wide / 2, y = high - 122;
          h.box(x, y, wide, 70, {0, 0, 0, 225});
          h.write(h.bold, words, x + 26, y + 18, 34, Hud::CHALK);
        },
    .usual = 0,
}};

}  // namespace sound_captions
