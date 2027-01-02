// Glass, shutters and brushed steel in the shipped rooms cannot stand in walkable floor.
//
// A pane was easy to draw without blocking, and the crowd is a point on the plan, so
// people walked through shop glass, open door leaves and the ends of escalator
// balustrades. The fix isn't blocks everywhere: crossed glass is drawn open or moved,
// and only untouched frontages take plan blocks. This reads the .room geometry back,
// pane by pane, and asks the plan the game actually loads. It is deliberately narrow:
// glass, shutters and brushed steel in the station pieces, not every wall material
// and not placed props. Boundary walls sit on diagonal cell edges all over these
// stations and would need a different test, and props carry their own foot or block
// where they need one.
#include "floor_plan.h"

static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}

int main() {
  for (const std::string station : {"union_sq", "times_sq", "fulton_st"}) {
    const std::string file = "resources/rooms/" + station + ".plan";
    const FloorPlan plan = FloorPlan::read(file, false);
    std::vector<std::string> pieces;
    for (std::ifstream f(file);;) {
      std::string line;
      if (!std::getline(f, line)) break;
      std::string word, name;
      if (std::istringstream(line) >> word >> name && word == "piece") pieces.push_back(name);
    }
    int panes = 0, bad = 0, damaged = 0;
    std::set<std::string> seen;
    for (const std::string &piece : pieces) {
      std::ifstream f("resources/rooms/" + piece + ".room", std::ios::binary);
      uint32_t head[4]{};
      float grid[6]{};
      int32_t cells[3]{};
      float brightest = 0;
      if (!f.read(reinterpret_cast<char *>(head), sizeof head) || !f.read(reinterpret_cast<char *>(grid), sizeof grid) ||
          !f.read(reinterpret_cast<char *>(cells), sizeof cells) || !f.read(reinterpret_cast<char *>(&brightest), sizeof brightest) ||
          head[0] != 0x344d4f52u || head[1] > 10000 || head[2] > 16384 || head[3] > 16384 || cells[0] < 0 || cells[1] < 0 || cells[2] < 0 ||
          static_cast<uint64_t>(cells[0]) * cells[1] * cells[2] > (1ull << 28)) {
        std::printf("      %s is not a packed room this test can read\n", piece.c_str());
        damaged++;
        continue;
      }
      // Baked light and its people grid come before the geometry, the way rooms.py writes them.
      const size_t texels = static_cast<size_t>(head[2]) * head[3];
      f.seekg(static_cast<std::streamoff>(texels / 2 + texels / 8), std::ios::cur);
      if (cells[0]) f.seekg(static_cast<std::streamoff>(static_cast<size_t>(cells[0]) * cells[1] * cells[2] * 24), std::ios::cur);
      bool whole = static_cast<bool>(f);
      for (uint32_t m = 0; whole && m < head[1]; m++) {
        char name[33]{};
        uint32_t count = 0;
        whole = static_cast<bool>(f.read(name, 32) && f.read(reinterpret_cast<char *>(&count), sizeof count));
        const bool solid = std::string(name) == "glass" || std::string(name) == "glass*" || std::string(name).contains("shutter") || std::string(name) == "brushed";
        for (uint32_t i = 0; whole && i < count; i++) {
          float q[15];
          uint16_t light[4];
          whole = static_cast<bool>(f.read(reinterpret_cast<char *>(q), sizeof q) && f.read(reinterpret_cast<char *>(light), sizeof light));
          if (!whole || !solid) continue;
          // A vertical pane: one edge runs along the floor, the other straight up.
          // Slanted roofs and the diagonal run of an escalator balustrade are not
          // this shape. Their level ends are, and those are where people crossed.
          const float *o = q, *hor = q + 3, *ver = q + 6;
          if (std::fabs(hor[1]) > std::fabs(ver[1])) std::swap(hor, ver);
          const float len = std::hypot(hor[0], hor[2]);
          if (std::fabs(hor[1]) > .2f || std::fabs(ver[1]) < .4f || std::hypot(ver[0], ver[2]) > .2f || len < .2f) continue;
          panes++;
          const float y0 = std::min(o[1], o[1] + ver[1]), y1 = std::max(o[1], o[1] + ver[1]);
          const float nx = -hor[2] / len, nz = hor[0] / len;
          for (size_t z = 0; z < plan.zones.size(); z++) {
            int hits = 0;
            float hit_x = 0, hit_d = 0;
            const int samples = std::max(1, static_cast<int>(std::ceil(len / .1f)));
            for (int i = 0; i < samples; i++) {
              const float t = (static_cast<float>(i) + .5f) / static_cast<float>(samples);
              const float wx = o[0] + hor[0] * t, wz = o[2] + hor[2] * t;
              // Floor at the pane's own height, in one zone, on the line and a
              // stride to either side of it. Glass on a floor edge, glass over a
              // doorway and a pane in another level's sheet all fail one of these.
              const auto open = [&](float aside) {
                const float x = wx + nx * aside - plan.shift[z].x, at_z = wz + nz * aside - plan.shift[z].z;
                if (!plan.walkable(x, at_z)) return false;
                const size_t c = static_cast<size_t>(plan.cell(x, at_z));
                return plan.zone[c] == z && plan.rise[c] > y0 - .4f && plan.rise[c] < y1 - .25f;
              };
              if (open(0) && open(.32f) && open(-.32f)) hits++, hit_x = wx, hit_d = -wz;
            }
            if (!hits) continue;
            float ax = o[0], az = o[2], bx = o[0] + hor[0], bz = o[2] + hor[2];
            if (ax > bx || (ax == bx && az > bz)) std::swap(ax, bx), std::swap(az, bz);
            const auto key = std::format("{} {} {:.2f} {:.2f} {:.2f} {:.2f} {:.2f}", z, name, ax, -az, bx, -bz, y0);
            if (seen.insert(key).second) {
              bad++;
              std::printf("      walk-through %s %s %s %s (%.2f,%.2f)-(%.2f,%.2f) y%.1f-%.1f at %.2f,%.2f\n", station.c_str(), piece.c_str(),
                          plan.zones[z].c_str(), name, ax, -az, bx, -bz, y0, y1, hit_x, hit_d);
            }
          }
        }
      }
      damaged += !whole;
    }
    check(!damaged && !pieces.empty(), std::format("{}: all {} station pieces read whole", station, pieces.size()));
    check(!bad, std::format("{}: {} glass, shutter and brushed panes, and nobody can walk through any of them", station, panes));
    // A block near a sheet edge can also strand the edge itself. The plan builder
    // prunes a hop whose far side is gone, so the shipped plan has to say the same.
    int hops = 0, stranded = 0;
    for (size_t i = 0; i < plan.open.size(); i++)
      if (plan.open[i] && plan.hop[i]) {
        hops++;
        const int to = static_cast<int>(i) + plan.hops[plan.hop[i]].cells;
        stranded += to < 0 || to >= static_cast<int>(plan.open.size()) || !plan.open[static_cast<size_t>(to)];
      }
    check(!stranded, std::format("{}: all {} sheet-edge hops land on floor", station, hops));
  }
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}
