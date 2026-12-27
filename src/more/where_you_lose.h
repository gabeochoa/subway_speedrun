#pragma once
// Where the time actually goes, over every try on this seed. The plan of each floor is colored
// by how long you have spent at every spot, so a staircase that eats your trips says so.
#include <map>

namespace where_you_lose {

struct Cell { int layer, x, z; auto operator<=>(const Cell &) const = default; };
std::map<Cell, float> spent;
std::vector<std::tuple<float, float, float>> floors;
float next = 0;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".spent"); }
int layer(float y) { return y < 2.5f ? 0 : y < 7 ? 1 : y < 11.2f ? 2 : 3; }

inline Idea idea{{
    .name = "where_you_lose",
    .about = "the plan, colored by where your time goes",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, spent.clear(), next = 0, put_away = false;
          std::ifstream f(shelf());
          for (Cell s; f >> s.layer >> s.x >> s.z;) f >> spent[s];
        },
    .step =
        [](Game &g) {
          if (g.trip.state == Trip::WALKING && g.inside() < 0 && g.trip.lasted() >= next) {
            next = g.trip.lasted() + .25f;
            const Spot to = g.floor->shift[g.floor->zone[g.here()]];
            spent[{layer(g.floor->height(g.you.x, g.you.z)), static_cast<int>(std::floor((g.you.x + to.x) / 2)), static_cast<int>(std::floor((g.you.z + to.z) / 2))}] += .25f;
          }
          if (put_away || g.trip.state < Trip::MADE_IT || g.watching || !g.counts()) return;
          put_away = true;
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          for (const auto &[s, t] : spent) f << s.layer << ' ' << s.x << ' ' << s.z << ' ' << t << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.state != Trip::MADE_IT || spent.size() < 12) return;
          if (floors.empty()) {
            const FloorPlan &f = *g.floor;
            for (int z = 0; z < f.h; z += 4)
              for (int x = 0; x < f.w; x += 4) {
                const size_t c = static_cast<size_t>(z * f.w + x);
                if (!f.open[c] || f.car[f.zone[c]] >= 0) continue;
                const Spot to = f.shift[f.zone[c]];
                floors.push_back({f.x0 + (static_cast<float>(x) + .5f) * FloorPlan::CELL + to.x, f.z0 + (static_cast<float>(z) + .5f) * FloorPlan::CELL + to.z, f.rise[c]});
              }
          }
          bool used[4]{};
          float most = 0;
          for (const auto &[s, t] : spent) used[s.layer] = true, most = std::max(most, t);
          std::vector<int> layers;
          for (int i = 3; i >= 0; i--)
            if (used[i]) layers.push_back(i);
          const float each = std::min(220.f, 620 / static_cast<float>(layers.size()));
          const auto at = h.board(92 + each * static_cast<float>(layers.size()));
          if (!at) return;
          h.write(h.bold, "Where the time goes", at->x + 22, at->y + 20, 36, Hud::CHALK);
          h.write(h.plain, "every try on this seed, red is longest", at->x + 22, at->y + 66, 25, Hud::FAR);
          static constexpr const char *NAME[] = {"L", "Platforms", "Mezzanine", "Street"};
          float top = at->y + 100;
          for (int lay : layers) {
            float ax = 1e9, az = 1e9, bx = -1e9, bz = -1e9;
            for (const auto &[s, t] : spent)
              if (s.layer == lay) ax = std::min(ax, s.x * 2.f), az = std::min(az, s.z * 2.f), bx = std::max(bx, s.x * 2.f), bz = std::max(bz, s.z * 2.f);
            ax -= 7, az -= 7, bx += 9, bz += 9;
            h.write(h.bold, NAME[lay], at->x + 22, top, 27, Hud::SOFT);
            const float room_y = top + 36, room_h = each - 44, scale = std::min((Hud::BOARD_WIDE - 36) / (bx - ax), room_h / (bz - az));
            const float ox = at->x + 18 + (Hud::BOARD_WIDE - 36 - (bx - ax) * scale) / 2, oy = room_y + (room_h - (bz - az) * scale) / 2;
            for (const auto &[x, z, y] : floors)
              if (layer(y) == lay && x >= ax && x <= bx && z >= az && z <= bz) h.box(ox + (x - ax) * scale, oy + (z - az) * scale, std::max(2.f, scale), std::max(2.f, scale), {62, 65, 72, 255});
            for (const auto &[s, t] : spent) {
              if (s.layer != lay) continue;
              const float k = std::sqrt(std::clamp(t / most, 0.f, 1.f));
              h.box(ox + (s.x * 2.f - ax) * scale, oy + (s.z * 2.f - az) * scale, std::max(4.f, 2 * scale), std::max(4.f, 2 * scale),
                    {static_cast<unsigned char>(40 + 215 * k), static_cast<unsigned char>(150 - 90 * k), static_cast<unsigned char>(230 - 190 * k), 255});
            }
            top += each;
          }
        },
}};

}  // namespace where_you_lose
