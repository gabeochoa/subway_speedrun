#pragma once
// The Hare Krishna group on the mezzanine over the 4 5 6, backs to the stainless railing between two
// columns where they really sit, with the book table past the column and one passerby who stopped to
// clap overhead. You hear the words from the stairs before you can see them: a real kirtan recording,
// the leader singing the whole mantra over the harmonium and everybody answering, slow at first and
// faster later (tools/things/hare_krishna.py). Every clock here is that recording's beats, so the
// drum hands come down on them, the kartals close on them, the man in orange claps overhead and
// sways both ways, and mouths are open on the words. Nobody is exactly in step: only the drum is on
// the beat, and the crowd gets a second and a half of steps before a trip starts, which is why the
// music does too.
namespace hare_krishna {
inline bool here(Game &g) { return g.riding() && musicians::there("hare_krishna", g.station->name, g.options.seed.number()); }
// Beats into the 91.1 second recording: sixty slow ones, forty as it gathers, sixty four fast.
inline float beats_at(float now) {
  const float t = std::fmod(std::fmod(now, 91.1f) + 91.1f, 91.1f);
  return t < 39 ? t / .65f : t < 61.3f ? 60 + (t - 39) / .5575f : 100 + (t - 61.3f) / .465625f;
}
inline float swing(float beats, float period) { return .5f - .5f * std::cos(2 * PI_F * beats / period); }
inline float closing(float beats) { return std::pow(std::abs(std::cos(PI_F * beats)), .65f); }  // shut on every beat, open between
inline std::pair<int, float> chain(float beats, float a_pose, bool smooth = true) {
  const float at = std::fmod(std::fmod(beats / a_pose, 4.f) + 4, 4.f), t = at - std::floor(at);
  return {static_cast<int>(std::floor(at)), smooth ? t * t * (3 - 2 * t) : t};
}
inline Idea idea{{.name = "hare_krishna", .about = "the Hare Krishna group over the 4 5 6", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!here(g)) return;
    const float b = beats_at(g.crowd.time() - 1.5f);
    const auto lead = chain(b - .02f, 1), drum = chain(b, .5f, false), orange = chain(b - .05f, 1);
    // x, d, which way they face, the body (luck .50, so their own triangles are where the clothes
    // were baked), their way of playing, and where they are in it. The leader and the man in orange
    // and the drummer walk a chain of four sitting ways; everybody else is a hit, a clap or a raised
    // hand and back, each a little late and a size of its own.
    struct One { float x, d, faces, who, rest, idle; };
    const One group[] = {
      {61.30f, 4.02f, 42, 32.50f, CrowdView::STRUMMING_SITTING, closing(b - .04f)},
      {62.35f, 3.95f, 0, 21.50f, CrowdView::PLAYING + 5.f + static_cast<float>(lead.first), lead.second},
      {63.40f, 3.98f, -38, 27.50f, CrowdView::PLAYING + 5.f + static_cast<float>(drum.first), drum.second},
      {64.38f, 4.02f, -18, 16.50f, CrowdView::STRUMMING_SITTING, closing(b - .09f)},
      {61.70f, 3.12f, 12, 13.50f, CrowdView::BOWING_SITTING, swing(b - .10f, 4)},
      {62.70f, 3.08f, 0, 20.50f, CrowdView::PLAYING + 5.f + static_cast<float>(orange.first), orange.second},
      {63.65f, 3.12f, -8, 34.50f, CrowdView::BOWING_SITTING, 1 - closing(b - .13f)},
      {64.55f, 3.10f, -14, 6.50f, CrowdView::BOWING_SITTING, swing(b - .07f, 4)},
      {67.75f, 4.05f, -25, 29.50f, CrowdView::SQUEEZING, swing(b, 32)},
      {65.20f, 6.70f, 192, 26.50f, CrowdView::BOWING, closing(b - .16f)},
    };
    for (const One &o : group) {
      auto s = g.somebody(g.place("main", o.x, o.d), o.faces, o.who, o.rest);
      s.idle = o.idle;
      out.push_back(s);
    }
  },
  .things = [](Game &g, const View &, const Zones &) {
    // Every piece is built where it belongs, so this only slides it as far as the hand holding it
    // travels, and puts everybody's clothes in the frame their body is in.
    const char *names[] = {"hk_person_0", "hk_person_1", "hk_person_2", "hk_person_3", "hk_person_4", "hk_person_5", "hk_person_6", "hk_person_7",
                           "hk_book_man", "hk_bellows", "hk_kartal_ml", "hk_kartal_mr", "hk_shaker_l", "hk_shaker_r", "hk_egg", "hk_book"};
    for (const char *name : names) g.station->rooms.piece(name).placed.clear();
    for (int i = 0; i < 8; i++) if (i != 6) for (int k = 0; k < (i == 1 || i == 2 || i == 5 ? 12 : 7); k++) g.station->rooms.piece(std::format("hk_worn_{}_{}", i, k)).placed.clear();
    for (int k = 0; k < 7; k++) g.station->rooms.piece(std::format("hk_worn_book_{}", k)).placed.clear();
    g.station->rooms.piece("hare_krishna").placed.clear();
    if (!here(g)) return;
    g.station->rooms.piece("hare_krishna").placed.push_back(Game::stands(g.place("main", 62.9f, 3.6f), 0));
    const float b = beats_at(g.crowd.time() - 1.5f);
    auto put = [&](const std::string &name, float dx, float dd, float dh, float turn = 0) {
      const float c = std::cos(turn * DEG2RAD), s = std::sin(turn * DEG2RAD);
      Placed p = Game::stands(g.place("main", 62.9f, 3.6f), 0);
      p.x -= dx * c + dd * s, p.z += -dx * s + dd * c, p.y += dh;
      g.station->rooms.piece(name).placed.push_back(p);
    };
    for (const char *name : {"hk_person_0", "hk_person_1", "hk_person_2", "hk_person_3", "hk_person_4", "hk_person_5", "hk_person_6", "hk_person_7", "hk_book_man"}) put(name, 0, 0, 0);
    const float his = closing(b - .04f), hers = closing(b - .09f), egg = 1 - closing(b - .13f), book = swing(b, 32);
    const float idles[] = {his, 0, 0, hers, swing(b - .10f, 4), 0, 0, swing(b - .07f, 4), book};
    for (int i = 0; i < 9; i++) {
      if (i == 6) continue;
      if (i == 1 || i == 2 || i == 5) {
        const auto at = i == 1 ? chain(b - .02f, 1) : i == 2 ? chain(b, .5f, false) : chain(b - .05f, 1);
        put(std::format("hk_worn_{}_{}", i, (at.first * 3 + static_cast<int>(std::round(at.second * 3))) % 12), 0, 0, 0);
      } else
        put(i < 8 ? std::format("hk_worn_{}_{}", i, static_cast<int>(std::round(idles[i] * 6)))
                  : std::format("hk_worn_book_{}", static_cast<int>(std::round(idles[i] * 6))), 0, 0, 0);
    }
    // The bellows with his left hand, round the chain: shut, half, open, half.
    const auto lead = chain(b - .02f, 1);
    const float bellows[] = {.462f, .520f, .578f, .520f};
    const float pumped = bellows[lead.first] + (bellows[(lead.first + 1) % 4] - bellows[lead.first]) * lead.second;
    put("hk_bellows", 0, .520f - pumped, 0);
    put("hk_kartal_ml", .050f - .120f * his, 0, -.025f + .050f * his, 42);
    put("hk_kartal_mr", -.050f + .120f * his, 0, -.025f + .050f * his, 42);
    // Shakers in the clapping hands overhead, and the egg in the ordinary man's.
    const float apart = .045f + .230f * std::abs(std::sin(PI_F * (b - .05f) / 2)), sway = .075f * std::sin(PI_F * (b - .05f) / 2);
    const float high = 1.125f - .105f * std::abs(std::sin(PI_F * (b - .05f) / 2));
    put("hk_shaker_l", apart + sway - .210f, 0, high + .025f - 1.045f);
    put("hk_shaker_r", -apart + sway + .210f, 0, high + .025f - 1.045f);
    put("hk_egg", -.040f + .070f * egg, .035f - .060f * egg, -.085f + .280f * egg, -8);
    put("hk_book", -.030f + .060f * book, .055f - .110f * book, -.035f + .070f * book, -25);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("main", 62.9f, 3.9f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 13);
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    // Both asked for even when they are too far to hear, so the loops start with the trip and keep
    // time with the hands. A group with a drum, not a train: -21 LUFS right in front of them.
    s.loop("hare_krishna_close", .435f * std::max(ear.volume, 0.f) * close_by, ear.pan);
    s.loop("hare_krishna_far", .435f * std::max(ear.volume, 0.f) * (1 - close_by * .92f), ear.pan);
  }}};
}
