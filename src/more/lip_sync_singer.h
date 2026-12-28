#pragma once
// A singer in a long red dress under the enamel mural in the main hall at Times Sq, dancing to a
// big ballad that comes out of a small speaker on the tiles. It is a good day, so a loose half
// circle has stopped for her and three of them are filming. The hall is wide there, and everybody
// else still has plenty of room to walk behind them.
namespace lip_sync_singer {
inline bool here(Game &g) { return g.riding() && musicians::there("lip_sync_singer", g.station->name, g.options.seed.number()); }
// She starts a metre off the mural wall. Her left runs along the wall and her front points out
// into the hall, so everything below is said in metres to her left and in front of her.
inline constexpr float AT_X = 9.135f, AT_D = 78.982f, FACES = 212.5f;
inline Game::Place local(Game &g, float x, float z) {
  const float f = FACES * DEG2RAD;
  return g.place("hall42", AT_X - std::cos(f) * x + std::sin(f) * z, AT_D + std::sin(f) * x + std::cos(f) * z);
}
inline void nudge(Placed &p, float faces, float x, float z, float y = 0) {
  const float f = faces * DEG2RAD;
  p.x += -std::cos(f) * x + std::sin(f) * z, p.z -= std::sin(f) * x + std::cos(f) * z, p.y += y;
}
// The dance. The song in tools/things/lip_sync_singer.py is sixteen bars at 76 beats a minute,
// eight bars of verse and then the chorus twice, and this is the same sixty four beats. Her five
// standing poses are in tools/playing/lip_sync_singer.py, chained end to start: gather with the
// phone hand on her chest, step out wide, cross one foot in front and sit into her hip, step the
// other foot behind her, and unwind with her head back. A key is a beat, how far round that chain
// she is, and which way she faces. The verse walks the chain and back in two beats a step, the
// build does it wider, and every chorus is the same move: the step and the arm come on the
// downbeat, she crosses, steps behind, and turns all the way round on the ball of that foot while
// the long note holds, then gathers facing the half circle again. Between the choruses she dances
// the chain back the way she came, so she ends the song where she started it.
struct Point { float x, y, z; };
inline Point mix(Point a, Point b, float k) { return {a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.z + (b.z - a.z) * k}; }
struct Pose { Point hips, neck, head, mouth, phone, left, left_toe, right, right_toe, cloth; float pelvis, chest, head_turn; };
// Where the baked poses put her, measured off the skeleton when they were made: her hips, her neck
// and her head against where they stand still, then her mouth, the hand with the phone in it, an
// ankle and a toe for each foot, and how far her pelvis, her chest and her head are turned. The
// dress, the hair, the microphone, the phone and the sneakers are put on these, so nothing she
// wears or holds can leave her however far round she turns. Cloth is how far the skirt is
// pulled toward her knees in that pose, which is where a long skirt goes when a leg crosses.
inline constexpr Pose POSES[] = {
    {{.030f, -.010f, .005f}, {.056f, -.006f, .047f}, {.062f, -.010f, .056f}, {.090f, 1.486f, .143f}, {-.016f, 1.313f, .225f},
     {.170f, .100f, -.050f}, {.200f, .010f, .100f}, {-.180f, .110f, .090f}, {-.210f, .010f, .240f}, {0, 0, .030f}, 18, 10, 18},
    {{-.080f, -.006f, -.010f}, {-.103f, -.009f, -.005f}, {-.108f, -.010f, -.003f}, {-.160f, 1.539f, .078f}, {-.676f, .988f, .018f},
     {.170f, .100f, -.050f}, {.200f, .010f, .100f}, {-.360f, .100f, -.070f}, {-.420f, .010f, .050f}, {-.010f, 0, .005f}, -16, -12, -22},
    {{-.100f, -.012f, .020f}, {-.072f, -.008f, .075f}, {-.067f, -.014f, .086f}, {-.019f, 1.490f, .166f}, {-.774f, 1.195f, -.055f},
     {-.030f, .130f, .230f}, {-.060f, .010f, .360f}, {-.360f, .100f, -.070f}, {-.420f, .010f, .050f}, {.015f, 0, .085f}, 22, 12, 28},
    {{-.010f, -.010f, .005f}, {-.012f, -.012f, .029f}, {-.013f, -.015f, .036f}, {-.078f, 1.512f, .114f}, {-.316f, 1.318f, .454f},
     {-.030f, .130f, .230f}, {-.060f, .010f, .360f}, {.080f, .150f, -.290f}, {.110f, .010f, -.210f}, {.005f, 0, .085f}, -24, -12, -30},
    {{.040f, 0, 0}, {.031f, -.009f, -.030f}, {.029f, -.006f, -.041f}, {.083f, 1.573f, .020f}, {-.689f, 1.471f, -.080f},
     {.150f, .100f, .190f}, {.180f, .010f, .330f}, {.080f, .150f, -.290f}, {.110f, .010f, -.210f}, {0, 0, -.015f}, 10, 12, 24}};
struct Key { float beat, chain, faces; };
inline constexpr Key KEYS[] = {
    {0, 0, 0}, {2, 1, -14}, {3, 2, 12}, {4, 2, 12}, {5, 3, -32}, {7, 4, 10}, {8, 5, 0},              // the verse, out
    {9, 4, 10}, {11, 3, -32}, {12, 3, -32}, {13, 2, 12}, {15, 1, -14}, {16, 0, 0},                    // and back
    {18, 1, -20}, {19, 2, 20}, {20, 2, 20}, {21, 3, -48}, {23, 4, 18}, {24, 5, 0},                    // the build, wider
    {25, 4, 18}, {26, 3, -48}, {27, 2, 20}, {28, 2, 20}, {29, 1, -20}, {31, 0, 8},                     // home, and gather
    {32, 1, -20}, {33, 2, 20}, {34, 3, -42}, {35, 3, -52}, {37, 4, 308}, {38, 4, 308}, {39, 5, 360},  // the chorus turn
    {40, 4, 378}, {42, 3, 318}, {43, 3, 318}, {44, 2, 380}, {46, 1, 340}, {47, 0, 368},                // back the way she came
    {48, 1, 340}, {49, 2, 380}, {50, 3, 318}, {51, 3, 308}, {53, 4, 668}, {54, 4, 668}, {55, 5, 720},  // the chorus again
    {56, 4, 724}, {58, 3, 702}, {59, 3, 702}, {60, 2, 732}, {62, 1, 714}, {64, 0, 720}};               // and settle
inline Pose pose_at(float chain) {
  const int i = (static_cast<int>(std::floor(chain)) % 5 + 5) % 5;
  const Pose &a = POSES[i], &b = POSES[(i + 1) % 5];
  const float k = chain - std::floor(chain);
  return {mix(a.hips, b.hips, k), mix(a.neck, b.neck, k), mix(a.head, b.head, k), mix(a.mouth, b.mouth, k), mix(a.phone, b.phone, k),
          mix(a.left, b.left, k), mix(a.left_toe, b.left_toe, k), mix(a.right, b.right, k), mix(a.right_toe, b.right_toe, k), mix(a.cloth, b.cloth, k),
          a.pelvis + (b.pelvis - a.pelvis) * k, a.chest + (b.chest - a.chest) * k, a.head_turn + (b.head_turn - a.head_turn) * k};
}
struct Dance { float chain, faces, x, z, lift; Pose pose; };
// A point on her, turned to the way she faces. Turning to her right takes her front toward her right.
inline Point turned(Point p, float faces) {
  const float f = faces * DEG2RAD, c = std::cos(f), s = std::sin(f);
  return {p.x * c - p.z * s, p.y, p.x * s + p.z * c};
}
// The foot she is standing on through one step. Only the other foot moves in any pose of the
// chain, and through a hold she turns between the two of them.
inline Point standing(const Key &a, const Key &b, const Pose &p) {
  if (a.chain == b.chain) return mix(p.left, p.right, .5f);
  const int way = (static_cast<int>(std::floor((a.chain + b.chain) / 2)) % 5 + 5) % 5;
  return way == 1 || way == 3 ? p.right : p.left;
}
inline Dance dance(float time) {
  float beat = std::fmod((time - 1.5f) * 76 / 60, 64.f);  // the crowd is given 45 steps before anybody arrives
  if (beat < 0) beat += 64;
  int i = 0;
  while (KEYS[i + 1].beat <= beat) i++;
  // Where she is comes from her feet, not from a path somebody drew for her. The steps travel
  // because each one is planted where the last one left her, and the foot she is standing on
  // stays on its tile through a step, a hip sway and the whole turn.
  float x = .16f, z = -.05f;
  auto planted = [&](const Key &a, const Key &b, float chain, float faces) {
    const Point was = turned(standing(a, b, pose_at(a.chain)), a.faces), now = turned(standing(a, b, pose_at(chain)), faces);
    x += was.x - now.x, z += was.z - now.z;
  };
  for (int j = 0; j < i; j++) planted(KEYS[j], KEYS[j + 1], KEYS[j + 1].chain, KEYS[j + 1].faces);
  const Key &a = KEYS[i], &b = KEYS[i + 1];
  const float t = std::clamp((beat - a.beat) / (b.beat - a.beat), 0.f, 1.f), k = t * t * (3 - 2 * t);
  const float chain = a.chain + (b.chain - a.chain) * k, faces = a.faces + (b.faces - a.faces) * k;
  planted(a, b, chain, faces);
  return {chain, faces, x, z, a.chain == b.chain ? 0.f : .010f * std::sin(PI_F * t), pose_at(chain)};
}
// One of her pieces, put where a point on her has danced to.
inline Placed worn(Game &g, const Dance &d, float x, float z, float turn, float y) {
  const Point at = turned({x, 0, z}, d.faces);
  return Game::stands(local(g, d.x + at.x, d.z + at.z), FACES + d.faces + turn, y + d.lift);
}
struct Watcher { float x, z, off, who; int films; float phone_x, phone_y; };
// The half circle. Three are filming her, most of the rest are watching, and a few are only half
// watching, turned a little toward wherever they were going. Their own poses for filming are in
// tools/people_playing.py, and nobody here is a body another musician uses.
inline constexpr Watcher CIRCLE[] = {
    {-3.55f, .95f, 28, 8.23f, 0, 0, 0},       {-3.00f, 2.30f, 0, 10.50f, 1, -.10f, -.07f},
    {-1.85f, 3.20f, -8, 20.71f, 0, 0, 0},     {-.60f, 3.85f, 0, 21.50f, 1, 0, .05f},
    {.55f, 3.60f, 10, 1.34f, 0, 0, 0},         {1.35f, 4.15f, -6, 26.58f, 0, 0, 0},
    {2.55f, 2.90f, 0, 23.50f, 1, 0, -.03f},    {3.60f, 1.60f, -24, 19.16f, 0, 0, 0},
    {4.30f, .25f, -42, 3.82f, 0, 0, 0},        {-1.35f, 4.75f, 16, 13.44f, 0, 0, 0},
    {2.05f, 4.85f, 30, 17.27f, 0, 0, 0}};
inline float facing(const Watcher &w) { return FACES - std::atan2(-w.x, -w.z) / DEG2RAD + w.off; }
inline Idea idea{{.name = "lip_sync_singer", .about = "a singer under the mural at Times Sq, dancing, with people filming her", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (!here(g)) return;
    const Dance d = dance(g.crowd.time());
    const int way = (static_cast<int>(std::floor(d.chain)) % 5 + 5) % 5;
    auto s = g.somebody(local(g, d.x, d.z), FACES + d.faces, 16.492f, CrowdView::PLAYING + static_cast<float>(way));
    s.idle = d.chain - std::floor(d.chain), s.y += d.lift;
    out.push_back(s);
    for (const Watcher &w : CIRCLE) {
      auto q = g.somebody(local(g, w.x, w.z), facing(w), w.who, w.films ? CrowdView::PLAYING + 1 : 1.f);
      if (w.films) q.idle = std::fmod(g.crowd.time() / 5.7f + w.x, 2.f);
      out.push_back(q);
    }
  },
  .things = [](Game &g, const View &, const Zones &) {
    for (const char *name : {"sing_dress", "sing_skirt", "sing_hem", "sing_sneaker", "sing_hair", "sing_hair_fall", "sing_mic", "sing_phone", "sing_film_phone"})
      g.station->rooms.piece(name).placed.clear();
    g.station->rooms.piece("lip_sync_singer").placed.clear();
    if (!here(g)) return;
    g.station->rooms.piece("lip_sync_singer").placed.push_back(Game::stands(g.place("hall42", AT_X, AT_D), FACES));
    const float time = g.crowd.time();
    const Dance d = dance(time), skirt = dance(time - .05f), hem = dance(time - .10f), hair = dance(time - .13f);
    // Her bodice goes with her chest, and the skirt, the hem and the fall of her hair are the same
    // dance a fraction of a second ago, which is all cloth and loose hair ever do: they follow
    // her hips, arrive after them, and swing out past her when she stops turning.
    const Point chest = mix(d.pose.hips, d.pose.neck, .55f);
    g.station->rooms.piece("sing_dress").placed.push_back(worn(g, d, chest.x, chest.z, d.pose.chest, chest.y));
    g.station->rooms.piece("sing_skirt").placed.push_back(worn(g, skirt, skirt.pose.hips.x + skirt.pose.cloth.x * .65f, skirt.pose.hips.z + skirt.pose.cloth.z * .65f, skirt.pose.pelvis * .75f, skirt.pose.hips.y));
    g.station->rooms.piece("sing_hem").placed.push_back(worn(g, hem, hem.pose.hips.x + hem.pose.cloth.x, hem.pose.hips.z + hem.pose.cloth.z, hem.pose.pelvis * .55f, hem.pose.hips.y * .7f + .020f));
    g.station->rooms.piece("sing_hair").placed.push_back(worn(g, d, d.pose.head.x, d.pose.head.z, d.pose.head_turn * .8f, d.pose.head.y));
    g.station->rooms.piece("sing_hair_fall").placed.push_back(worn(g, hair, hair.pose.head.x, hair.pose.head.z, hair.pose.head_turn * .8f, hair.pose.head.y));
    // The microphone stays at her mouth for the whole song, and the phone stays in her other hand.
    g.station->rooms.piece("sing_mic").placed.push_back(worn(g, d, d.pose.mouth.x, d.pose.mouth.z - .092f, 0, d.pose.mouth.y - 1.544f));
    g.station->rooms.piece("sing_phone").placed.push_back(worn(g, d, d.pose.phone.x, d.pose.phone.z, 0, d.pose.phone.y - 1.20f));
    for (const auto &[ankle, toe] : {std::pair{d.pose.left, d.pose.left_toe}, {d.pose.right, d.pose.right_toe}}) {
      const float splay = -std::atan2(toe.x - ankle.x, toe.z - ankle.z) / DEG2RAD, heel = std::max(0.f, ankle.y - .10f);
      Placed shoe = worn(g, d, ankle.x, ankle.z, splay, heel);
      // Lean is how fast a piece climbs, which is also a heel coming up off the tiles.
      const float f = (FACES + d.faces + splay) * DEG2RAD, slope = -heel / .17f;
      shoe.lean_x = slope * std::sin(f), shoe.lean_z = -slope * std::cos(f);
      g.station->rooms.piece("sing_sneaker").placed.push_back(shoe);
    }
    for (const Watcher &w : CIRCLE) {
      if (!w.films) continue;
      const float idle = std::fmod(g.crowd.time() / 5.7f + w.x, 2.f), sway = .008f * (1 - 2 * std::fabs(idle - 1));
      Placed p = Game::stands(local(g, w.x, w.z), facing(w));
      nudge(p, facing(w), w.phone_x + sway, 0, w.phone_y);
      g.station->rooms.piece("sing_film_phone").placed.push_back(p);
    }
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    // The song comes out of the little speaker beside her, not out of her, so that is where it is
    // placed and it sounds the same whichever way you are facing. It is asked for every frame,
    // however far away you are, so the song and the dance start together and stay together.
    const Game::Place at = local(g, -.72f, -.10f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 13);
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("lip_sync_singer_close", .86f * ear.volume * close_by, ear.pan);
    s.loop("lip_sync_singer_far", .86f * ear.volume * (1 - close_by * .82f), ear.pan);
  }}};
}
