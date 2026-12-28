#pragma once
// A violinist against the tile in the hall over the 4 5 6, west of the children's drawings, where
// the hall is wide and the wall is plain. No amp and no music stand: in tile a violin carries on
// its own, and that is how you know she is there before the bend in the hall lets you see her.
// Sixteen seconds of a slow line in D minor, a bow stroke every two, in
// tools/things/violin_player.py. A stroke is one of her four standing poses to the next, round
// twice, and the violin and the bow are moved off the same clock as the sound, so the hair is on
// the strings and the frog is in her hand in every frame. The crowd gets a second and a half of
// steps before a trip starts, which is why the music does too.
//
// She is never here the days the group over the 4 5 6 is. It is their hall as much as hers, and
// musicians.h gives them one pitch between them.
namespace violin_player {
inline bool here(Game &g) { return g.riding() && musicians::there("violin_player", g.station->name, g.options.seed.number()); }
inline constexpr float AT_X = 47.8f, AT_D = -1.68f, FACES = 14;

// The notes, when each one starts and ends. Her hand only needs them for the vibrato, which
// arrives after a note has landed and goes when the next one does, the way the sound does it.
inline constexpr std::pair<float, float> NOTES[] = {{0, 1.2f}, {1.2f, 2}, {2, 4}, {4, 5}, {5, 6}, {6, 8}, {8, 9},
                                                    {9, 10}, {10, 12}, {12, 13}, {13, 14}, {14, 15}, {15, 16}};
// A key is how far the frog is from the strings and how far she has gone with the phrase, in her
// own metres. tools/playing/violin_player.py posed her on these, so change one and you change both.
inline constexpr std::array<float, 4> KEYS[] = {{.08f, 0, 0, 0}, {.34f, -.018f, -.006f, .014f},
                                                {.09f, .008f, .004f, -.004f}, {.33f, -.014f, -.004f, .010f}};
inline constexpr std::array<float, 3> BOW{-.4426f, -.4436f, .7793f};   // along the bow, frog first

struct Playing { int way; float idle, bow, x, y, z; };
inline Playing playing(float now) {
  const float time = std::fmod(std::fmod(now - 1.5f, 16.f) + 16, 16.f);
  const int stroke = std::min(7, static_cast<int>(time / 2)), way = stroke % 4;
  const float along = (time - static_cast<float>(stroke) * 2) / 2;
  float idle = along - .14f * std::sin(2 * PI_F * along) / (2 * PI_F);   // slow where the bow turns
  for (const auto [from, to] : NOTES)
    if (time >= from && time < to)
      idle += .010f * std::sin(2 * PI_F * 5.4f * time) * std::clamp((time - from - .45f) / .55f, 0.f, 1.f);
  idle = std::clamp(idle, 0.f, 1.f);
  const auto &a = KEYS[way], &b = KEYS[(way + 1) % 4];
  const auto mix = [&](int i) { return a[i] + (b[i] - a[i]) * idle; };
  return {way, idle, mix(0), mix(1), mix(2), mix(3)};
}
inline void nudge(Placed &p, float x, float y, float z) {
  // Her metres into the station's: x to her left, z in front of her.
  const float f = FACES * DEG2RAD;
  p.x += -std::cos(f) * x + std::sin(f) * z, p.z -= std::sin(f) * x + std::cos(f) * z, p.y += y;
}

inline Idea idea{{.name = "violin_player", .about = "a violinist in the hall over the 4 5 6",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time());
    auto s = g.somebody(g.place("main", AT_X, AT_D), FACES, 14.50f, CrowdView::PLAYING + static_cast<float>(p.way));
    s.idle = p.idle;
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    for (const char *name : {"violin_player", "violin_in_hands", "violin_bow"}) g.station->rooms.piece(name).placed.clear();
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time());
    const Placed at = Game::stands(g.place("main", AT_X, AT_D), FACES);
    g.station->rooms.piece("violin_player").placed.push_back(at);
    Placed held = at;
    nudge(held, p.x, p.y, p.z);                       // the violin goes with her shoulders
    g.station->rooms.piece("violin_in_hands").placed.push_back(held);
    Placed bow = at;
    nudge(bow, p.x + BOW[0] * p.bow, p.y + BOW[1] * p.bow, p.z + BOW[2] * p.bow);
    g.station->rooms.piece("violin_bow").placed.push_back(bow);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("main", AT_X, AT_D);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 12);
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    // Both asked for however far away you are, so the line and her bow start together. About as
    // loud as the cello at three metres and plainer about it, because a violin in tile is mostly
    // the tile by the time it reaches the stairs.
    s.loop("violin_player_close", .46f * ear.volume * near, ear.pan);
    s.loop("violin_player_far", .46f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}
