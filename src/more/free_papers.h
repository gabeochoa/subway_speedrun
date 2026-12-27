#pragma once
// Somebody handing out the free paper by the stairs up to 16th St, east of the mouth of them with
// his back near the wall, the way a hander stands so the people coming off the stairs have to pass
// within arm's reach. His two poses are waiting and reaching (tools/people_playing.py), and how
// near you are decides where between them he is, so the copy comes out as you get close and goes
// back down on the stack once you are past him. Nobody takes it, which is also how it goes.
namespace free_papers {
inline const Game::Place spot(const Game &g) { return g.place("north_out", -65.55f, 161.90f); }
inline constexpr float FACES = 308;
// How far out the copy is, 0 on the stack and 1 offered to you. It is only distance, eased at both
// ends, and only while you are somewhere he can see you from, so a player on a platform below the
// mezzanine does not get offered a paper through the floor. --stand moves you rather than a
// camera, so a picture taken close to him shows the reach a player would get.
inline float offered(const Game &g) {
  const Game::Place at = spot(g);
  if (at.zone >= g.floor->zones.size() || !g.floor->sees[g.floor->zone[g.here()]][at.zone]) return 0;
  const Berth::Moved me = g.where();
  const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
  const float k = std::clamp((4.4f - off) / 2.7f, 0.f, 1.f);
  return k * k * (3 - 2 * k);
}
// A piece in his own axes: x to his left, z in front of him, up off the floor, turned a little
// further than he is if it wants to be.
inline Placed his(const Game &g, float x, float z, float up, float turn = 0) {
  const Game::Place at = spot(g);
  const raylib::Vector3 world = to_world(Game::stands(at, FACES), x, -z);
  Placed p = Game::stands(at, FACES + turn);
  p.x = world.x, p.z = world.z, p.y += up;
  return p;
}
inline float was = -1;
inline Idea idea{{.name = "free_papers", .about = "somebody handing out the free paper by the stairs",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!g.riding()) return;
    auto s = g.somebody(spot(g), FACES, 30.50f, CrowdView::STRUMMING);
    s.idle = offered(g);   // the two frames are waiting and reaching, not a beat to keep
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    auto &copy = g.station->rooms.piece("free_papers_copy").placed;
    auto &apron = g.station->rooms.piece("free_papers_apron").placed;
    auto &cap = g.station->rooms.piece("free_papers_cap").placed;
    copy.clear(), apron.clear(), cap.clear();
    if (!g.riding()) return;
    const float k = offered(g);
    // The copy hangs from his fingers, so it follows the hand between resting on the stack and
    // being held out, and it turns toward the flow as it comes up. His wrist places are in
    // tools/playing/free_papers.py; these are where his fingers end up, which is where the paper is.
    copy.push_back(his(g, -.010f - .258f * k, .440f + .172f * k, 1.120f + .105f * k, 2 + 16 * k));
    // He turns and leans into the reach, so what he wears goes with him rather than staying
    // standing where he was. The apron gets most of the turn and some of the lean, because it is
    // tied at the waist; the cap gets nearly all of both, because it is on his head.
    apron.push_back(his(g, .004f * k, .020f * k, -.004f * k, -6.5f * k));
    cap.push_back(his(g, .006f * k, .048f * k, -.010f * k, -3.0f * k));
  },
  .sound = [](Game &g, Sounds &s, float) {
    const float now = offered(g);
    if (was < 0) { was = now; return; }
    const bool crossed = (was < .45f && now >= .45f) || (was > .45f && now <= .45f);
    was = now;
    if (!crossed) return;
    const Game::Place at = spot(g);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 3.5f);
    if (ear.volume > .01f) s.once("free_papers_rustle", .55f * ear.volume, 1, ear.pan);
  }}};
}
