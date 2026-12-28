#pragma once
// A man with double seconds at the far end of the uptown Broadway platform, past the last
// stairs, facing back down it with the trains either side of him. Two chrome pans tipped
// toward him on spider stands, a yellow bucket for money and the round cases stacked at his
// left. Nothing plugged in: a pan carries the length of a platform on its own, and you hear
// the tile in it long before the chrome catches a lamp.
//
// Five places his sticks land, in tools/playing/steel_pan.py, and the tune in
// tools/things/steel_pan.py walks between them for sixteen bars. The three tables below are
// that tune again, because the picture and the sound are the same clock: he stays in a place
// for two beats, a stick falls only where a note sounds, the other hovers, and he crosses to
// the next place in the last part of the second beat with both tips clear of the steel. The
// crowd gets a second and a half of steps before a trip starts, which is why the music does too.
namespace steel_pan {
inline bool here(Game &g) { return g.riding() && musicians::there("steel_pan", g.station->name, g.options.seed.number()); }
inline constexpr float AT_X = -55.35f, AT_D = 182.20f, FACES = 161;
inline constexpr float BEAT = 60.f / 104;

inline constexpr int SEQUENCE[] = {0, 1, 2, 1, 2, 3, 4, 0, 1, 2, 3, 2, 3, 4, 0, 4,
                                   0, 4, 3, 4, 0, 1, 2, 3, 4, 0, 1, 2, 1, 2, 3, 4};
inline constexpr int PATTERNS[] = {0, 1, 2, 1, 3, 2, 3, 0, 1, 3, 4, 2, 1, 3, 5, 3,
                                   0, 3, 2, 3, 0, 1, 4, 2, 3, 0, 1, 3, 1, 4, 3, 5};
struct Stick { float when; int hand; float how; };
// When in the two beats, which hand (0 left, 1 right), and how hard. The left stick is a
// breath behind the right on a chord, the way two hands are.
inline constexpr Stick STICKS[][7] = {
    {{0, 1, .95f}, {.02f, 0, .92f}, {.75f, 1, .55f}, {1, 0, .72f}, {1.5f, 1, .62f}, {-1, 0, 0}, {-1, 0, 0}},
    {{0, 0, .90f}, {.5f, 1, .58f}, {.75f, 0, .52f}, {1, 1, .80f}, {1.03f, 0, .78f}, {1.5f, 0, .55f}, {-1, 0, 0}},
    {{0, 1, .90f}, {.02f, 0, .88f}, {1, 0, .62f}, {1.5f, 1, .58f}, {-1, 0, 0}, {-1, 0, 0}, {-1, 0, 0}},
    {{0, 1, .94f}, {.02f, 0, .90f}, {.5f, 1, .60f}, {.75f, 0, .62f}, {1, 1, .70f}, {1.25f, 0, .60f}, {1.5f, 1, .72f}},
    {{0, 1, .92f}, {.02f, 0, .88f}, {.75f, 1, .50f}, {.875f, 1, .42f}, {1, 1, .66f}, {1.25f, 0, .58f}, {1.5f, 1, .62f}},
    {{0, 0, .85f}, {.75f, 1, .55f}, {1.5f, 0, .60f}, {-1, 0, 0}, {-1, 0, 0}, {-1, 0, 0}, {-1, 0, 0}},
};
// His wrists at the five places, in his own metres: a stick's length behind and above the
// note areas in tools/playing/steel_pan.py, so a stick put here is a stick in his hand.
inline constexpr std::array<float, 3> WRISTS[5][2] = {
    {{0.4880f, 1.0274f, 0.1880f}, {-0.1118f, 1.0807f, 0.3344f}},
    {{0.4297f, 1.0057f, 0.2840f}, {-0.4351f, 1.0474f, 0.3985f}},
    {{0.4309f, 1.0499f, 0.4053f}, {-0.3332f, 1.0691f, 0.4583f}},
    {{0.2229f, 1.0474f, 0.3985f}, {-0.3290f, 1.0076f, 0.3529f}},
    {{0.2331f, 1.0034f, 0.2775f}, {-0.3248f, 0.9870f, 0.2327f}},
};

struct Playing { float beats, place; int way; float idle; };
inline Playing playing(float now) {
  const float beats = std::fmod(std::fmod((now - 1.5f) / BEAT, 64.f) + 64, 64.f);
  const int visit = std::min(31, static_cast<int>(beats / 2));
  const float local = beats - static_cast<float>(visit) * 2;
  const int key = SEQUENCE[visit], next = SEQUENCE[(visit + 1) % 32];
  // He plays where he is, then crosses. The ring only joins neighbours, and the tune only
  // ever asks for a neighbour, so a crossing is one way of his body run either way round.
  float place = static_cast<float>(key);
  if (local > 1.58f) {
    const float k = std::clamp((local - 1.58f) / .42f, 0.f, 1.f);
    place += ((next - key + 5) % 5 == 1 ? 1.f : -1.f) * k * k * (3 - 2 * k);
  }
  place = std::fmod(place + 5, 5.f);
  const int way = std::min(4, static_cast<int>(place));
  return {beats, place, way, place - static_cast<float>(way)};
}
// How far a tip is off the steel: down on its own notes and nowhere else, up fast after one,
// falling late onto the next, and never as high between two quick ones as it is on a crossing.
inline int lift(float beats, int hand) {
  float since = 64, until = 64, how = .7f;
  for (int visit = 0; visit < 32; visit++)
    for (const Stick &s : STICKS[PATTERNS[visit]]) {
      if (s.when < 0 || s.hand != hand) continue;
      const float at = static_cast<float>(visit) * 2 + s.when;
      const float gone = std::fmod(beats - at + 64, 64.f), coming = std::fmod(at - beats + 64, 64.f);
      since = std::min(since, gone);
      if (coming < until) until = coming, how = s.how;
    }
  const float up = std::min(std::clamp(since * BEAT / .085f, 0.f, 1.f), std::clamp(until * BEAT / .105f, 0.f, 1.f));
  const float hover = std::fmod(beats, 2.f) > 1.58f ? 1.f : .62f + .30f * how;
  return std::clamp(static_cast<int>(std::round(up * hover * 6)), 0, 6);
}
inline void nudge(Placed &p, float x, float y, float z) {
  // His metres into the station's: x to his left, z in front of him.
  const float f = FACES * DEG2RAD;
  p.x += -std::cos(f) * x + std::sin(f) * z, p.z -= std::sin(f) * x + std::cos(f) * z, p.y += y;
}

inline Idea idea{{.name = "steel_pan", .about = "a man playing double seconds at the far end of the Broadway platform", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time());
    auto s = g.somebody(g.place("bway_up", AT_X, AT_D), FACES, 33.50f, CrowdView::PLAYING + static_cast<float>(p.way));
    s.idle = p.idle;
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    g.station->rooms.piece("steel_pan").placed.clear();
    for (int i = 0; i < 25; i++) g.station->rooms.piece(std::format("steel_pan_worn_{}", i)).placed.clear();
    for (const char *hand : {"l", "r"})
      for (int i = 0; i < 7; i++) g.station->rooms.piece(std::format("steel_pan_stick_{}_{}", hand, i)).placed.clear();
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time());
    const Placed at = Game::stands(g.place("bway_up", AT_X, AT_D), FACES);
    g.station->rooms.piece("steel_pan").shine = 1;   // the Broadway lamps, the ones over him, not the L's a loose prop starts with
    g.station->rooms.piece("steel_pan").placed.push_back(at);
    g.station->rooms.piece(std::format("steel_pan_worn_{}", p.way * 5 + static_cast<int>(std::round(p.idle * 4)))).placed.push_back(at);
    for (int hand = 0; hand < 2; hand++) {
      Placed stick = at;
      const auto &a = WRISTS[p.way][hand], &b = WRISTS[(p.way + 1) % 5][hand];
      nudge(stick, a[0] + (b[0] - a[0]) * p.idle, a[1] + (b[1] - a[1]) * p.idle, a[2] + (b[2] - a[2]) * p.idle);
      g.station->rooms.piece(std::format("steel_pan_stick_{}_{}", hand ? "r" : "l", lift(p.beats, hand))).placed.push_back(stick);
    }
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("bway_up", AT_X, AT_D);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 12);
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    // Both asked for however far away you are, so the tune and his sticks start together.
    // A pan is louder than a cello and carries further than a guitar, and down a platform
    // in tile it is mostly ring by the time it gets to the stairs.
    s.loop("steel_pan_close", .48f * ear.volume * near, ear.pan);
    s.loop("steel_pan_far", .48f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}
