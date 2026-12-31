#pragma once
#include "trips.h"
// The accessibility settings, together: words for the sounds, splits that do not depend on red
// and green, the keys on the screen, and the lights that flicker. They live on one page in Settings.

// One lamp that cannot stay on, and the car lights over a gap in the third rail. They were two
// switches in a list of decoration, which is the wrong place for the one thing in the game some
// people must not see. Together here, they are one thing a player can find and turn off.
inline Setting flickering_lights{"flickering_lights", "Lamps and car lights that flicker", 1, 0, 1, "flickering_lamp car_lights_blink"};

// Words for the sounds the trip depends on: doors, trains coming in, the reader, and somebody
// close behind you. A chime you cannot hear should not be the reason you missed a train.

namespace sound_captions {

std::string words;
float until = -1, was = -99, look = 0;
int hits = 0, punches = 0;

void say(const Game &g, std::string what) { words = std::move(what), until = g.trip.clock + 2; }

inline Idea idea{{
    .name = "sound_captions",
    .about = "words for the sounds, low on the screen",
    .start = [](Game &g) { words.clear(), until = -1, was = g.trip.clock, hits = 0, punches = 0, look = 0; },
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
          if (g.you.punches > punches) punches = g.you.punches, say(g, "[somebody punches you]");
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
          const float wide = h.wide(h.bold, words, 34) + 52, x = w / 2 - wide / 2, y = high - 250;  // over the tap prompt and the first keys, never on them
          h.box(x, y, wide, 70, {0, 0, 0, 225});
          h.write(h.bold, words, x + 26, y + 18, 34, Hud::CHALK);
        },
    .usual = 0,
}};

}  // namespace sound_captions

// Blue and orange splits, with a shape as well as a color. Ahead and behind should not depend on
// telling red from green at a glance while you are running through a crowd.

namespace clearer_splits {

Splits own;
bool put_away = false, begun = false;
std::string seed;
unsigned last_beat = 0;
void begin(Game &g, bool race) {
  seed = g.options.seed.name, own = trips::read_splits_file(Tape::shelf(seed).replace_extension(".splits")), put_away = false, begun = true, last_beat = g.beat;
  if (race && own.over && !g.to_beat.over) g.to_beat = own;
}
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".splits"); }

inline Idea idea{{
    .name = "colorblind",
    .about = "Blue and orange splits, with a shape as well as a color",
    .start =
        [](Game &g) { begin(g, true); },
    .step =
        [](Game &g) {
          // Turned on partway through a trip, the start handler never ran, so the seed would be
          // empty or the last trip's. Pick the trip up here without changing whom it is racing.
          if (!begun || seed != g.options.seed.name || g.beat < last_beat) begin(g, false);
          last_beat = g.beat;
          if (Setting *p = Setting::find("practice_mode"); p && *p > 0) return;  // practice runs never count
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          if (own.over && !own.gates.empty() && own.gates.back().time <= g.trip.time) return;
          paths::replace_file(shelf(), [&](std::ofstream &f) {
            f << g.splits.from << "\ngates\n";
            for (const Splits::Gate &gate : g.splits.gates) f << gate.place << ' ' << gate.time << ' ' << gate.left << '\n';
            f << "999\n";
            for (const Splits::Mark &m : g.splits.marks) f << m.left << ' ' << m.time << '\n';
          });
        },
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (g.trip.state == Trip::RIDING || !g.to_beat.over || (g.trip.state >= Trip::MADE_IT && w < 1460)) return;  // a narrow end screen has no clock to recolour
          const float x = w - 36 - 460, edge = w - 54, top = w < 1500 ? 214 : 36;
          const raylib::Color ahead{74, 178, 255, 255}, behind{255, 156, 36, 255};
          auto told = [&](float off, float y, bool gold, raylib::Color back = {13, 13, 14, 255}) {
            h.box(edge - 196, y + 2, 88, 38, back);
            const raylib::Color c = gold ? raylib::Color{246, 190, 40, 255} : off < 0 ? ahead : behind;
            const float cx = edge - 182, cy = y + 21;
            if (off < 0) raylib::DrawTriangle({cx * h.u, (cy - 10) * h.u}, {(cx - 10) * h.u, (cy + 8) * h.u}, {(cx + 10) * h.u, (cy + 8) * h.u}, c);
            else raylib::DrawTriangle({cx * h.u, (cy + 10) * h.u}, {(cx + 10) * h.u, (cy - 8) * h.u}, {(cx - 10) * h.u, (cy - 8) * h.u}, c);
            h.write(h.bold, Hud::behind(off), edge - 112 - h.wide(h.bold, Hud::behind(off), 28), y + 7, 28, c);
          };
          const std::vector<Splits::Gate> next = g.to_beat.ahead_of(g.splits);
          const bool quiet = g.trip.state == Trip::WALKING && Setting::find("quiet_screen") && *Setting::find("quiet_screen") > 0;
          size_t skip = quiet ? (g.splits.gates.empty() ? 0 : g.splits.gates.size() - 1) : g.splits.gates.size() + next.size() > 9 ? std::min(g.splits.gates.size(), g.splits.gates.size() + next.size() - 9) : 0;
          float y = top + 84;
          if (g.splits.looked >= 0) {  // and the clock itself
            const std::string now = Hud::timer(std::max(0.f, g.trip.state >= Trip::MADE_IT ? g.trip.time : g.trip.lasted()));
            h.box(edge - h.wide(h.bold, now, 64) - 8, top + 8, h.wide(h.bold, now, 64) + 16, 72, {13, 13, 14, 255});
            h.write(h.bold, now, edge - h.wide(h.bold, now, 64), top + 12, 64, g.splits.off < 0 ? ahead : behind);
          }
          (void)x;
          for (; skip < g.splits.gates.size(); skip++, y += 42)
            if (g.splits.gates[skip].raced) told(g.splits.gates[skip].off, y, g.splits.gates[skip].gold);
          if (!quiet && !next.empty() && g.trip.state == Trip::WALKING && g.splits.looked >= 0) told(g.splits.off, y, false, {38, 62, 116, 240});
        },
    .usual = 0,
}};

}  // namespace clearer_splits

// Your hands, in the corner: the walking keys lit while they are held. A run playing back shows
// the keys that made it, which is how you learn what the computer did with the stairs.

namespace keys_on_screen {

inline Idea idea{{
    .name = "keys_on_screen",
    .about = "the keys you are holding, in the corner",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::WALKING) return;
          const bool live = !g.watching && !g.you.alone;
          auto down = [&](int key, bool played) { return live ? graphics::is_key_down(key) : played; };
          const std::vector<std::tuple<std::string, float, float, bool>> caps{
              {"W", 62, 0, down(raylib::KEY_W, g.you.keys.forward > .2f)},
              {"A", 0, 62, down(raylib::KEY_A, g.you.keys.right < -.2f)},
              {"S", 62, 62, down(raylib::KEY_S, g.you.keys.forward < -.2f)},
              {"D", 124, 62, down(raylib::KEY_D, g.you.keys.right > .2f)},
          };
          const float x = w - 266, y = high - 220;  // the corner nothing else uses
          h.box(x - 16, y - 16, 230, 204, {13, 13, 14, 190});
          for (const auto &[name, dx, dy, lit] : caps) {
            h.box(x + dx, y + dy, 54, 54, lit ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
            h.write(h.bold, name, x + dx + 27 - h.wide(h.bold, name, 32) / 2, y + dy + 11, 32, lit ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
          }
          const bool shift = down(raylib::KEY_LEFT_SHIFT, g.you.keys.hurry), space = down(raylib::KEY_SPACE, g.you.keys.tap);
          h.box(x, y + 124, 86, 46, shift ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
          h.write(h.bold, "Shift", x + 43 - h.wide(h.bold, "Shift", 26) / 2, y + 134, 26, shift ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
          h.box(x + 94, y + 124, 84, 46, space ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
          h.write(h.bold, "Space", x + 136 - h.wide(h.bold, "Space", 26) / 2, y + 134, 26, space ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
        },
    .usual = 0,
}};

}  // namespace keys_on_screen
