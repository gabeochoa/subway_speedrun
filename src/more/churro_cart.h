#pragma once
// The woman who sells the churros, small and bundled up behind her cart against the west wall of the hall where the
// mezzanine opens out south of the stairs. The cart itself stands in resources/things. Her two
// poses are waiting, bent a little over the case with the tongs over the back tray, and attending
// to somebody, straightened up with the tongs lifted clear (tools/playing/churro_cart.py), and
// how near you are decides where between them she is. She also turns toward you, only as far as
// somebody with one palm flat on her work shelf and a case in front of her can: eighteen degrees
// either way, which is enough to meet your eye as you come along the hall and little enough that
// the hand on the shelf slides a few centimetres and stays on it, and the tongs sweep over the
// churros without leaving the open half of the case. Nobody buys one, which is how the morning goes.
namespace churro_cart {
inline constexpr float CART_X = -21.52f, CART_D = 32.92f, FACES = 73;
// She stands .52 behind the middle of the cart, between it and the wall, close enough that the
// work shelf is under her left palm and the back tray is at the end of her tongs.
inline const Game::Place seller(const Game &g) {
  return g.place("hall", CART_X - .52f * std::sin(FACES * DEG2RAD), CART_D - .52f * std::cos(FACES * DEG2RAD));
}
struct Now { float turn, attending, pose; };
// Where she is looking and what she is doing about you. It is only where you are, eased at both
// ends, and only while you are somewhere she could see you from, so a player on a platform below
// the mezzanine does not get attended to through the floor. --stand moves you rather than a
// camera, so a picture taken close to her shows what a player standing there would get. A little
// of the pose is left over for breathing, so she is never quite a statue at either end.
inline Now now(const Game &g) {
  const float breathe = .05f + .05f * std::sin(g.crowd.time() * 1.3f);
  const Game::Place at = seller(g);
  if (at.zone >= g.floor->zones.size() || !g.floor->sees[g.floor->zone[g.here()]][at.zone]) return {0, 0, breathe};
  const Berth::Moved me = g.where();
  const float dx = g.you.x + me.at.x - at.at.x, dd = -(g.you.z + me.at.z) + at.at.z, off = std::hypot(dx, dd);
  const float away = std::remainder(std::atan2(dx, dd) / DEG2RAD - FACES, 360.f);
  const auto ease = [](float v) { v = std::clamp(v, 0.f, 1.f); return v * v * (3 - 2 * v); };
  const float seen = ease((125 - std::fabs(away)) / 55), attending = ease((3.8f - off) / 2.2f) * (.25f + .75f * seen);
  const float turn = std::clamp(away, -24.f, 24.f) * .75f * ease((5.2f - off) / 3.4f) * seen;
  return {turn, attending, std::clamp(breathe + .90f * attending, 0.f, 1.f)};
}
// A piece in her own axes, after she has turned: x to her left, z in front of her, up off the
// floor, turned a little further than she is if it wants to be.
inline Placed hers(const Game &g, float turn, float x, float z, float up, float more = 0) {
  const Game::Place at = seller(g);
  const raylib::Vector3 world = to_world(Game::stands(at, FACES + turn), x, -z);
  Placed p = Game::stands(at, FACES + turn + more);
  p.x = world.x, p.z = world.z, p.y += up;
  return p;
}
inline float was = -1;
inline Idea idea{{.name = "churro_cart", .about = "a churro cart in the hall, and the woman behind it", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!g.riding() || g.station->name != "union_sq") return;
    const Now n = now(g);
    auto s = g.somebody(seller(g), FACES + n.turn, 18.50f, CrowdView::KEYS);
    s.idle = n.pose;   // the two frames are waiting and attending, not a beat to keep
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    auto &hat = g.station->rooms.piece("churro_cart_hat").placed;
    auto &tongs = g.station->rooms.piece("churro_cart_tongs").placed;
    hat.clear(), tongs.clear();
    for (int i = 0; i < 5; i++) g.station->rooms.piece(std::format("churro_worn_{}", i)).placed.clear();
    if (!g.riding() || g.station->name != "union_sq") return;
    const Now n = now(g);
    // Her jacket and apron are baked in five frames of her pose, so they bend with her arms.
    g.station->rooms.piece(std::format("churro_worn_{}", static_cast<int>(std::lround(n.pose * 4)))).placed.push_back(hers(g, n.turn, 0, 0, 0));
    // Her head comes back and up out of the case as she looks at you, and stops being turned down
    // her right at the tray, so the hat goes with it rather than staying where her head was.
    hat.push_back(hers(g, n.turn, 0, -.028f * n.pose, -.002f * n.pose, 9 - 9 * n.pose));
    // The tongs are built round the grip under her right palm, so they are put in it in both frames and every
    // frame between, over the back tray waiting and lifted clear of the pile attending.
    tongs.push_back(hers(g, n.turn, -.18f - .020f * n.pose, .355f + .020f * n.pose, 1.120f + .050f * n.pose));
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (g.station->name != "union_sq") return;
    const float attending = now(g).attending;
    if (was < 0) { was = attending; return; }
    const bool crossed = (was < .45f && attending >= .45f) || (was > .45f && attending <= .45f);
    was = attending;
    if (!crossed) return;
    const Game::Place at = seller(g);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 3.0f);
    if (ear.volume > .01f) s.once("churro_cart_tongs", .7f * ear.volume, 1, ear.pan);
  }}};
}
