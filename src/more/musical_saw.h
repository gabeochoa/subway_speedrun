#pragma once
// A woman with a musical saw at the north end of the gallery, on a folding chair against the
// railing with the blade between her knees, a gold bucket and a little amp playing the backing.
// She is a real institution in this station and the other one, and the sound is the reason people
// stop: a pure line with vibrato, always arriving from the last note, over a waltz nobody would
// look at twice. Sixteen seconds and four bow strokes, in tools/things/musical_saw.py. A stroke
// is one of her four sitting poses to the next, her left hand bending the tip to the note and the
// bow travelling the whole time, so the blade piece, the bow and her coat are all chosen off the
// same clock as the sound. The crowd gets a second and a half of steps before a trip starts,
// which is why the music does too.
namespace musical_saw {
inline bool here(Game &g) { return g.riding() && musicians::there("musical_saw", g.station->name, g.options.seed.number()); }
inline constexpr float AT_X = 41.57f, AT_D = 75.04f, FACES = 256;

// The line, as how bent the blade is and when. These are the bends in the sound and in her poses:
// low at the handle end of the blade, high with the tip pulled down and back.
inline constexpr std::pair<float, float> LINE[] = {
    {0, .15f}, {.85f, .15f}, {1.15f, .406f}, {1.85f, .406f}, {2.15f, .598f}, {2.85f, .598f}, {3.15f, .726f},
    {4.55f, .726f}, {4.85f, .598f}, {5.55f, .598f}, {5.85f, .406f}, {6.55f, .406f}, {6.90f, .278f},
    {8.45f, .278f}, {8.75f, .406f}, {9.35f, .406f}, {9.65f, .598f}, {10.25f, .598f}, {10.55f, .726f},
    {11.00f, .726f}, {11.30f, .854f}, {12.65f, .854f}, {12.95f, .726f}, {13.45f, .726f}, {13.75f, .598f},
    {14.25f, .598f}, {14.55f, .406f}, {15.00f, .406f}, {15.45f, .15f}, {16, .15f}};
inline constexpr std::pair<float, float> KEYS[] = {{.15f, .12f}, {.72f, .92f}, {.28f, .08f}, {.86f, .96f}, {.15f, .12f}};  // bend and bow at a stroke's ends

struct Playing { int stroke; float idle, bend, bow; };
inline Playing playing(float now) {
  const float time = std::fmod(std::fmod(now - 1.5f, 16.f) + 16, 16.f);
  const int stroke = std::min(3, static_cast<int>(time / 4));
  const float along = (time - static_cast<float>(stroke) * 4) / 4;
  // Where the note is, between this stroke's ends. Her hand is never only the note and never only
  // the bow: a bow that stopped on every held note would be as wrong as a hand that ignored one,
  // so the pose goes a little more than half with the stroke and the rest with the line, easing
  // where the bow turns and with the tip hand's vibrato in it once a note has landed.
  float bend = LINE[0].second;
  for (size_t i = 1; i < std::size(LINE); i++)
    if (time <= LINE[i].first) {
      const auto [t0, b0] = LINE[i - 1];
      const auto [t1, b1] = LINE[i];
      const float k = std::clamp((time - t0) / std::max(t1 - t0, .001f), 0.f, 1.f);
      bend = b0 + (b1 - b0) * k * k * (3 - 2 * k);
      break;
    }
  const auto [from, bow_from] = KEYS[stroke];
  const auto [to, bow_to] = KEYS[stroke + 1];
  const float note = std::clamp((bend - from) / (to - from), 0.f, 1.f);
  const float eased = along + .12f * std::sin(2 * PI_F * along) / (2 * PI_F) * -1;  // slow at both ends of a stroke
  float idle = std::clamp(.56f * eased + .44f * note, 0.f, 1.f);
  idle += .004f * std::sin(2 * PI_F * 5.1f * time) * std::sin(PI_F * along);
  return {stroke, idle, from + (to - from) * idle, bow_from + (bow_to - bow_from) * idle};
}

// The frog in her right hand, in her own metres: the sweet spot on the blade's smooth edge, less
// however much bow the stroke has used. The pose was built on this, so the bow cannot leave her.
inline std::array<float, 3> wrist(float bend, float bow) {
  const float s = .36f + .24f * bend;
  const std::array<float, 3> tip{.35f + .07f * bend, 1.46f - .16f * bend, .30f - .10f * bend};
  std::array<float, 3> at{s * tip[0] + .012f * std::sin(PI_F * s) + .050f,
                          .56f * (1 - s) + s * tip[1] - .025f,
                          .37f * (1 - s) + s * tip[2] + (.032f + .038f * bend) * std::sin(2 * PI_F * s) + .010f};
  const float used = .10f + .38f * bow;
  return {at[0] - .989f * used, at[1] - .071f * used - .015f, at[2] - .131f * used};
}
inline void nudge(Placed &p, float x, float y, float z) {
  // Her metres into the station's: x to her left, z in front of her.
  const float f = FACES * DEG2RAD;
  p.x += -std::cos(f) * x + std::sin(f) * z, p.z -= std::sin(f) * x + std::cos(f) * z, p.y += y;
}

inline Idea idea{{.name = "musical_saw", .about = "a woman playing a musical saw at the north end of the gallery", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time());
    auto s = g.somebody(g.place("gallery_d", AT_X, AT_D), FACES, 12.50f, CrowdView::PLAYING + 5.f + static_cast<float>(p.stroke));
    s.idle = p.idle;
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    g.station->rooms.piece("musical_saw").placed.clear();
    g.station->rooms.piece("saw_bow").placed.clear();
    for (int i = 0; i < 17; i++) g.station->rooms.piece(std::format("saw_blade_{}", i)).placed.clear();
    for (int i = 0; i < 12; i++) g.station->rooms.piece(std::format("saw_worn_{}", i)).placed.clear();
    if (!here(g)) return;
    const Playing p = playing(g.crowd.time() - .035f);  // the blade and the coat a breath behind her hands
    const Placed at = Game::stands(g.place("gallery_d", AT_X, AT_D), FACES);
    g.station->rooms.piece("musical_saw").placed.push_back(at);
    const int blade = std::clamp(static_cast<int>(std::round((p.bend - .10f) / .05f)), 0, 16);
    g.station->rooms.piece(std::format("saw_blade_{}", blade)).placed.push_back(at);
    g.station->rooms.piece(std::format("saw_worn_{}", (p.stroke * 3 + static_cast<int>(std::round(p.idle * 3))) % 12)).placed.push_back(at);
    Placed bow = at;
    const auto hand = wrist(p.bend, p.bow);
    nudge(bow, hand[0], hand[1], hand[2]);
    g.station->rooms.piece("saw_bow").placed.push_back(bow);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("gallery_d", AT_X, AT_D);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 11);
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    // Both asked for however far away you are, so the line and her hands start together. Down
    // the gallery it is tile and the sine, which is how you know she is there before the bend.
    s.loop("musical_saw_close", .50f * ear.volume * near, ear.pan);
    s.loop("musical_saw_far", .50f * ear.volume * (1 - near * .85f), ear.pan);
  }}};
}
