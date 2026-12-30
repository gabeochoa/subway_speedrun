#pragma once
// A preacher with a bullhorn beside the stair wall in the main hall at Times Sq, his backpack
// still on, a folding wagon and two small signs low on the tiles behind him. He does not stand
// on anything and he does not stand still: he paces a metre out into the hall turning to
// whoever is coming, and then steps back again. The hall is wide there, so everybody still has
// plenty of room to walk past him, and nearly everybody does.
namespace preacher_box {
inline constexpr float AT_X = 13.55f, AT_D = 59.30f, FACES = 18.f;
inline Game::Place local(Game &g, float x, float z) {
  const float f = FACES * DEG2RAD;
  return g.place("hall42", AT_X - std::cos(f) * x + std::sin(f) * z, AT_D + std::sin(f) * x + std::cos(f) * z);
}
// The pacing, on the same eighteen seconds as the voice in tools/things/preacher_box.py. His
// five standing poses are in tools/playing/preacher_box.py, chained end to start: pointing at
// the people coming, palm out, hand to his own chest, arm thrown wide, and the hand up over his
// head. A key is a second, how far round that chain he is, and which way he faces. He walks
// the chain out into the hall, turning from one flow to the other as he goes, and steps it
// back again, quiet while he turns and loudest with the hand up.
struct Point { float x, y, z; };
inline Point mix(Point a, Point b, float k) { return {a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.z + (b.z - a.z) * k}; }
struct Pose { Point mouth, neck, left, right, left_toe, right_toe; };
// Where the baked poses put him, measured off the skeleton when they were made: his mouth, his
// neck, and an ankle and a toe for each foot. The bullhorn, the backpack and the shoes are
// put on these, so none of them can leave him however far round he turns.
inline constexpr Pose POSES[] = {
    {{.031f, 1.571f, .168f}, {.041f, 1.489f, .015f}, {.150f, .105f, .170f}, {-.170f, .138f, -.145f}, {.185f, .015f, .305f}, {-.195f, .040f, -.060f}},
    {{-.035f, 1.562f, .175f}, {-.050f, 1.481f, .023f}, {.180f, .135f, -.155f}, {-.140f, .105f, .160f}, {.205f, .040f, -.070f}, {-.170f, .015f, .295f}},
    {{.026f, 1.557f, .187f}, {.031f, 1.492f, .029f}, {.130f, .105f, .150f}, {-.200f, .132f, -.165f}, {.160f, .015f, .290f}, {-.225f, .040f, -.080f}},
    {{-.047f, 1.575f, .158f}, {-.062f, 1.485f, .008f}, {.200f, .132f, -.135f}, {-.150f, .105f, .180f}, {.225f, .040f, -.050f}, {-.185f, .015f, .315f}},
    {{.033f, 1.601f, .151f}, {.042f, 1.500f, .005f}, {.140f, .109f, .159f}, {-.230f, .120f, -.075f}, {.170f, .015f, .300f}, {-.255f, .035f, -.005f}}};
struct Key { float at, chain, faces; };
inline constexpr Key KEYS[] = {
    {0, 0, -56}, {.8f, 0, -52}, {1.6f, 1, -30}, {2.9f, 1, -26}, {3.7f, 2, -3}, {5.1f, 2, 1},
    {5.9f, 3, 25}, {7.2f, 3, 29}, {8.0f, 4, 54}, {9.6f, 4, 54}, {10.4f, 3, 29}, {11.7f, 3, 25},
    {12.5f, 2, 1}, {13.9f, 2, -3}, {14.7f, 1, -26}, {16.0f, 1, -30}, {16.8f, 0, -52}, {18.0f, 0, -56}};
inline Pose pose_at(float chain) {
  const int i = (static_cast<int>(std::floor(chain)) % 5 + 5) % 5;
  const Pose &a = POSES[i], &b = POSES[(i + 1) % 5];
  const float k = chain - std::floor(chain);
  return {mix(a.mouth, b.mouth, k), mix(a.neck, b.neck, k), mix(a.left, b.left, k), mix(a.right, b.right, k),
          mix(a.left_toe, b.left_toe, k), mix(a.right_toe, b.right_toe, k)};
}
struct Pace { float chain, faces, x, z, lift; Pose pose; };
// A point on him, turned to the way he faces. Turning to his right takes his front toward his right.
inline Point turned(Point p, float faces) {
  const float f = faces * DEG2RAD, c = std::cos(f), s = std::sin(f);
  return {p.x * c - p.z * s, p.y, p.x * s + p.z * c};
}
// The foot he is standing on through one step. The chain alternates front and back the way a
// slow walk does, and through a hold he turns between the two of them.
inline Point standing(const Key &a, const Key &b, const Pose &p) {
  if (a.chain == b.chain) return mix(p.left, p.right, .5f);
  const int way = (static_cast<int>(std::floor((a.chain + b.chain) / 2)) % 5 + 5) % 5;
  return way == 1 || way == 3 ? p.right : p.left;
}
inline Pace pace(float time) {
  float at = std::fmod(time - 1.5f, 18.f);  // the crowd is stepped 1.5 s before a trip starts, and the loop is not
  if (at < 0) at += 18;
  int i = 0;
  while (KEYS[i + 1].at <= at) i++;
  // Where he is comes from his feet, not from a path somebody drew for him. The steps travel
  // because each one is planted where the last one left him, and the foot he is standing on
  // stays on its tile through a step and the turn that comes with it.
  float x = 0, z = 0;
  auto planted = [&](const Key &a, const Key &b, float chain, float faces) {
    const Point was = turned(standing(a, b, pose_at(a.chain)), a.faces), now = turned(standing(a, b, pose_at(chain)), faces);
    x += was.x - now.x, z += was.z - now.z;
  };
  for (int j = 0; j < i; j++) planted(KEYS[j], KEYS[j + 1], KEYS[j + 1].chain, KEYS[j + 1].faces);
  const Key &a = KEYS[i], &b = KEYS[i + 1];
  const float t = std::clamp((at - a.at) / (b.at - a.at), 0.f, 1.f), k = t * t * (3 - 2 * t);
  const float chain = a.chain + (b.chain - a.chain) * k, faces = a.faces + (b.faces - a.faces) * k;
  planted(a, b, chain, faces);
  return {chain, faces, x, z, a.chain == b.chain ? 0.f : .008f * std::sin(PI_F * t), pose_at(chain)};
}
// One of his pieces, put where a point on him has paced to.
inline Placed worn(Game &g, const Pace &d, float x, float z, float y, float turn = 0) {
  const Point at = turned({x, 0, z}, d.faces);
  return Game::stands(local(g, d.x + at.x, d.z + at.z), FACES + d.faces + turn, y + d.lift);
}
inline Idea idea{{.name = "preacher_box", .about = "a preacher with a bullhorn in the hall at Times Sq", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.station->name != "times_sq") return;
    const Pace d = pace(g.crowd.time());
    const int way = (static_cast<int>(std::floor(d.chain)) % 5 + 5) % 5;
    auto s = g.somebody(local(g, d.x, d.z), FACES + d.faces, 7.50f, CrowdView::PLAYING + static_cast<float>(way));
    s.idle = d.chain - std::floor(d.chain), s.y += d.lift;
    out.push_back(s);
  },
  .things = [](Game &g, const View &, const Zones &) {
    for (const char *name : {"preach_horn", "preach_pack", "preach_shoe"}) g.station->rooms.piece(name).placed.clear();
    if (g.station->name != "times_sq") return;
    const Pace d = pace(g.crowd.time());
    // The bullhorn stays at his mouth for the whole eighteen seconds, and the backpack stays
    // on his back, straps and all, because he never took it off.
    g.station->rooms.piece("preach_horn").placed.push_back(worn(g, d, d.pose.mouth.x, d.pose.mouth.z, d.pose.mouth.y));
    g.station->rooms.piece("preach_pack").placed.push_back(worn(g, d, d.pose.neck.x, d.pose.neck.z - .015f, d.pose.neck.y - 1.488f));
    // A shoe on each foot, turned the way its toe points. The heel comes up by as much as the
    // ankle has, and the sole slopes down to the toe, so a foot he is standing on is flat and
    // the other is on its ball, in the poses and everywhere between them.
    for (const auto &[ankle, toe] : {std::pair{d.pose.left, d.pose.left_toe}, {d.pose.right, d.pose.right_toe}}) {
      const float splay = -std::atan2(toe.x - ankle.x, toe.z - ankle.z) / DEG2RAD, heel = std::max(0.f, ankle.y - .105f);
      Placed shoe = worn(g, d, ankle.x, ankle.z, heel, splay);
      const float f = (FACES + d.faces + splay) * DEG2RAD, slope = -heel / .17f;
      shoe.lean_x = slope * std::sin(f), shoe.lean_z = -slope * std::cos(f);
      g.station->rooms.piece("preach_shoe").placed.push_back(shoe);
    }
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (g.station->name != "times_sq") return;
    // The voice comes out of the bullhorn, where he has paced to, and it is louder in front of
    // him than behind him. The loops are asked for even when they are too far away to hear, so
    // they start with the trip and his hand stays on the same clock as the phrases.
    const Pace d = pace(g.crowd.time());
    const Point front = turned({0, 0, 1}, d.faces);
    const Game::Place at = local(g, d.x, d.z), toward = local(g, d.x + front.x, d.z + front.z);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 13);
    const Berth::Moved me = g.where();
    const float dx = g.you.x + me.at.x - at.at.x, dz = g.you.z + me.at.z - at.at.z, off = std::hypot(dx, dz);
    const float facing = off > .5f ? std::clamp((dx * (toward.at.x - at.at.x) + dz * (toward.at.z - at.at.z)) / off * .5f + .5f, 0.f, 1.f) : .5f;
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("preacher_close", .84f * ear.volume * close_by * (.66f + .48f * facing), ear.pan);
    s.loop("preacher_far", .84f * ear.volume * (1 - close_by * .82f) * (.88f + .18f * facing), ear.pan);
  }}};
}
