#pragma once
// The big caged fans over the platforms, turning. Every fan keeps its own pace, and one or two have given up.
namespace fan_detail {
struct Spot_ { const char *zone; float x, d, faces; };
inline constexpr Spot_ SPOTS[] = {{"l", -64.0f, 0.0f, 90}, {"l", -50.5f, -0.0f, 90}, {"l", -32.0f, 0.0f, 90}, {"l", -16.0f, 0.0f, 90}, {"l", 0.0f, 0.0f, 90}, {"l", 13.8f, -0.0f, 90}, {"l", 31.5f, -0.0f, 90}, {"l", 48.0f, 0.0f, 90}, {"l", 63.0f, -0.0f, 90}, {"lex_down", 39.3f, 127.6f, 183}, {"lex_down", 38.8f, 117.6f, 182}, {"lex_down", 38.5f, 107.8f, 181}, {"lex_down", 38.5f, 98.0f, 179}, {"lex_down", 38.8f, 91.6f, 176}, {"lex_down", 40.1f, 76.1f, 173}, {"lex_down", 41.2f, 69.4f, 169}, {"lex_down", 44.2f, 57.5f, 168}, {"lex_down", 45.0f, 50.9f, 159}, {"lex_down", 50.5f, 42.7f, 150}, {"lex_down", 54.4f, 35.0f, 154}, {"lex_down", 58.8f, 25.4f, 151}, {"lex_down", 62.8f, 19.4f, 146}, {"lex_down", 69.6f, 9.3f, 148}, {"lex_down", 74.7f, 0.6f, 145}, {"lex_down", 81.0f, -6.7f, 139}, {"lex_up", 139.0f, -75.0f, 329}, {"lex_up", 133.8f, -66.3f, 329}, {"lex_up", 128.6f, -57.5f, 329}, {"lex_up", 123.3f, -48.9f, 328}, {"lex_up", 117.8f, -40.3f, 326}, {"lex_up", 111.9f, -31.8f, 326}, {"lex_up", 106.3f, -23.4f, 326}, {"lex_up", 100.7f, -14.9f, 327}, {"lex_up", 95.1f, -6.1f, 328}, {"lex_up", 91.0f, 0.5f, 327}, {"lex_up", 83.8f, 11.2f, 327}, {"lex_up", 78.7f, 19.8f, 330}, {"lex_up", 74.5f, 27.1f, 330}, {"lex_up", 68.7f, 37.3f, 332}, {"lex_up", 64.2f, 46.7f, 333}, {"lex_up", 58.4f, 57.3f, 331}};

// Where each fan is and the pieces it is made of, worked out once for each station. Looking a zone
// up by name and reading the floor under it, twice a frame for all of them, plus sixteen piece
// names made and looked up to clear them, was most of what this cost. A fan is a couple of metres
// across, so its reach says so instead of the usual six.
struct Fans { Rooms *rooms = nullptr; const FloorPlan *floor = nullptr; Piece *cage, *blades[16]; Game::Place at[std::size(SPOTS)]; };
Fans &fans(Game &g) {
  static Fans f;
  if (f.rooms != &g.station->rooms) {
    f.rooms = &g.station->rooms, f.cage = &f.rooms->piece("turning_fans"), f.cage->reach = 3;
    for (int i = 0; i < 16; i++) f.blades[i] = &f.rooms->piece(std::format("fan_blades_{}", i)), f.blades[i]->reach = 3;
  }
  if (f.floor != g.floor) {
    f.floor = g.floor;
    for (size_t i = 0; i < std::size(SPOTS); i++) f.at[i] = g.place(SPOTS[i].zone, SPOTS[i].x, SPOTS[i].d);
  }
  return f;
}
}  // namespace fan_detail

static Idea turning_fans({.name = "turning_fans",
                          .about = "Fans over the platforms that really turn",
                          .things =
                              [](Game &g, const View &, const Zones &seen) {
                                if (!g.riding()) return;
                                fan_detail::Fans &f = fan_detail::fans(g);
                                f.cage->placed.clear();
                                for (Piece *q : f.blades) q->placed.clear();
                                for (size_t i = 0; i < std::size(fan_detail::SPOTS); i++) {
                                  if (!seen[f.at[i].zone]) continue;
                                  const Placed q = Game::stands(f.at[i], fan_detail::SPOTS[i].faces);
                                  f.cage->placed.push_back(q);
                                  const float luck = Crowd::share(Crowd::scramble(static_cast<uint32_t>((i + 1) * 977)), 3);
                                  const float turns = luck < .12f ? luck * 3 : g.crowd.time() * (.55f + luck * .35f) + luck * 7;
                                  f.blades[static_cast<int>(std::floor(turns * 16)) & 15]->placed.push_back(q);
                                }
                              },
                          .sound =
                              [](Game &g, Sounds &s, float) {
                                Game::Ear best{0, .5f};
                                for (const Game::Place &at : fan_detail::fans(g).at) {
                                  const Game::Ear e = g.ear(at.at.x, at.at.z, at.zone, 5);
                                  if (e.volume > best.volume) best = e;
                                }
                                s.loop("turning_fans", .42f * best.volume, best.pan);
                              }});
