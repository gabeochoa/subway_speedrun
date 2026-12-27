#pragma once
// The ticker runs round the corner, a little further along every moment.
struct TickerStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr TickerStreet TICKERSTREETS[] = {{"up_42_7w", -42.17f, 92.77f, 0.826f, 0.563f, -0.563f, 0.826f, 18.30f}, {"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}, {"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}, {"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}, {"up_41_bway", 11.45f, -42.77f, -0.953f, 0.303f, -0.303f, -0.953f, 18.30f}, {"up_40_7", -109.64f, -56.02f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_w", -10.84f, -98.80f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_e", 39.76f, -127.71f, -0.707f, -0.707f, 0.707f, -0.707f, 18.30f}};
static Idea ticker_news({.name = "ticker_news",
                         .about = "A news ticker runs round the corner",
                         .things = [](Game &g, const View &, const Zones &seen) {
                           if (g.station->name != "times_sq") return;
                           static const char *PARTS[] = {"ticker_news", "ticker_1", "ticker_2", "ticker_3", "ticker_4", "ticker_5", "ticker_6", "ticker_7", "ticker_8", "ticker_9", "ticker_10", "ticker_11"};
                           for (const char *n : PARTS) g.station->rooms.piece(n).placed.clear();
                           for (const TickerStreet &s : TICKERSTREETS) {
                             const Game::Place base = g.place(s.zone, s.x, s.d);
                             if (!seen[base.zone]) continue;
                             const int k = static_cast<int>(g.crowd.time() * 2.2f) % 12;
                             for (auto [x, l, faces, off] : {std::array<float, 4>{6.0f, 12.8f, 180, 0}}) {
                               Game::Place at = base;
                               at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                               const float a = faces * PI_F / 180;
                               const float dx = std::cos(a) * s.vx + std::sin(a) * s.ux, dd = std::cos(a) * s.vd + std::sin(a) * s.ud;
                               g.station->rooms.piece(PARTS[(k + static_cast<int>(off)) % 12]).placed.push_back(Game::stands(at, std::atan2(dx, dd) * 180 / PI_F));
                             }
                           }
                         }});
