#pragma once
// The walk signals change: walk, then the flashing hand with the count, then the hand while the other street gets its turn.
struct WalkSignalAt { const char *zone; float x, d, y, faces; };
static constexpr WalkSignalAt WALK_SIGNALS[] = {{"up_pw", -52.46f, 37.42f, 12.20f, 70.0f}, {"up_pk", 20.67f, 74.34f, 12.85f, 181.0f}, {"up_16w", -76.53f, 154.27f, 16.10f, 9.0f}, {"up_16", -59.08f, 187.25f, 16.40f, 187.0f}, {"up_lw", -44.89f, -7.93f, 11.30f, 89.0f}, {"up_sw", -7.23f, -19.92f, 11.30f, 269.0f}, {"up_4w", 47.91f, -1.88f, 11.40f, 90.0f}, {"up_4e", 68.94f, -15.29f, 11.40f, 270.0f}, {"up_se", 107.81f, -4.26f, 11.40f, 89.0f}, {"up_see", 127.32f, -17.29f, 11.40f, 270.0f}, {"up_zk", 121.16f, 12.30f, 12.10f, 270.0f}, {"up_15", 62.18f, 80.75f, 13.70f, 146.0f}};
static Idea walk_signals({.name = "walk_signals",
                          .about = "Walk signals change at the crosswalks, with the count",
                          .things = [](Game &g, const View &, const Zones &seen) {
                            if (!g.riding()) return;
                            static const char *FACES[] = {"signal_walk", "signal_hand", "signal_count_1", "signal_count_2", "signal_count_3", "signal_count_4", "signal_count_5",
                                                          "signal_count_6", "signal_count_7", "signal_count_8", "signal_count_9", "signal_count_10", "signal_count_11", "signal_count_12"};
                            for (const char *n : FACES) g.station->rooms.piece(n).placed.clear();
                            for (const WalkSignalAt &s : WALK_SIGNALS) {
                              Game::Place at = g.place(s.zone, s.x, s.d);
                              if (!seen[at.zone]) continue;
                              at.at.y = s.y;
                              const float t = std::fmod(g.crowd.time() + s.x * .13f, 30.0f);
                              const char *face = t < 9 ? "signal_walk" : t < 21 ? FACES[1 + std::min(12, static_cast<int>(21 - t) + 1)] : "signal_hand";
                              g.station->rooms.piece(face).placed.push_back(Game::stands(at, s.faces));
                              const bool go = t < 9;
                              g.sprites.add({s.x, s.y + 2.75f, -s.d}, .34f, go ? Sprites::Color{1.6f, 1.8f, 2.0f, .30f, 1} : Sprites::Color{2.4f, .8f, .2f, .34f, 1}, Sprites::SOFT);
                            }
                          }});
