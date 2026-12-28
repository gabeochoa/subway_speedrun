#pragma once
// With a suitcase. Stairs take longer, gaps are narrower than they were, the wheels clatter on
// the tile joints, and the case rolls beside you, handle up. The computer
// pulls one too, because the drag and the width are in the player and not in a hook.

namespace with_a_suitcase {

inline modes::Added mode{modes::Mode{
    .id = "with_a_suitcase",
    .number = 3,
    .order = 30,
    .label = "With a suitcase",
    .detail = "",
    .suitcase = true,
    .color = {0, 57, 166, 255},
    .medal = {.86f, .97f, 1.13f},
}};

inline Idea idea{{
    .name = "with_a_suitcase",
    .about = "the suitcase you are pulling",
    .things = [](Game &g, const View &, const Zones &) {
      Piece &piece = g.station->rooms.piece("with_a_suitcase");
      piece.placed.clear();
      if (!g.you.suitcase) return;
      const Berth::Moved real = g.where();
      const float yaw = g.you.yaw + real.turn - PI_F / 2;  // upright, handle up from its back edge toward your hip
      const float x = g.you.x + std::sin(g.you.yaw) * .65f + std::cos(g.you.yaw) * .55f;
      const float z = g.you.z + std::cos(g.you.yaw) * .65f - std::sin(g.you.yaw) * .55f;
      Placed p{x + real.at.x, g.floor->height(x, z) + real.up, z + real.at.z, yaw};
      p.sx = real.at.x, p.floor = p.y, p.sz = real.at.z, p.own = static_cast<float>(g.floor->zone[g.here()] + 1);
      piece.placed.push_back(p);
    },
    .sound = [](Game &g, Sounds &s, float) {
      const float fast = std::hypot(g.you.vx, g.you.vz);
      if (g.you.suitcase && fast > .4f && !g.you.held) s.loop("with_a_suitcase", std::min(.75f, fast / 4), .42f, .65f + fast / 5);
    },
    .usual = 1,
}};

}  // namespace with_a_suitcase
