#pragma once
// Your last ten tries on this seed, all walking at once and all faint. Where they part is where
// the trip is decided, and you can see it without a single number.

namespace ten_ghosts {

struct Frame { float t, x, z, y, sx, sz, yaw, steps, speed; int car; };
std::vector<std::vector<Frame>> tries;
std::vector<Frame> mine;
float next = 0;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".ghosts"); }

std::optional<Frame> at(const std::vector<Frame> &one, float t) {
  if (one.size() < 2 || t < one.front().t || t > one.back().t) return {};
  const size_t i = std::min(one.size() - 2, static_cast<size_t>(std::upper_bound(one.begin(), one.end(), t, [](float v, const Frame &f) { return v < f.t; }) - one.begin() - 1));
  Frame a = one[i], b = one[i + 1];
  if (a.car >= 0) return {};
  if (b.car >= 0 || a.sx != b.sx || a.sz != b.sz || std::hypot(b.x - a.x, b.z - a.z) > 2) return a;
  const float k = std::clamp((t - a.t) / std::max(.01f, b.t - a.t), 0.f, 1.f);
  a.x += (b.x - a.x) * k, a.z += (b.z - a.z) * k, a.y += (b.y - a.y) * k, a.yaw += std::remainder(b.yaw - a.yaw, 2 * PI_F) * k, a.steps += (b.steps - a.steps) * k;
  return a;
}

inline Idea idea{{
    .name = "ten_ghosts",
    .about = "your last ten tries walk at once",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, tries.clear(), mine.clear(), next = 0, put_away = false;
          std::ifstream f(shelf(), std::ios::binary);
          uint32_t many = 0;
          f.read(reinterpret_cast<char *>(&many), 4);
          for (uint32_t i = 0; i < std::min(many, 10u); i++) {
            uint32_t n = 0;
            f.read(reinterpret_cast<char *>(&n), 4);
            if (!f || n > 30 * 1200) return;
            std::vector<Frame> one(n);
            f.read(reinterpret_cast<char *>(one.data()), static_cast<std::streamsize>(n * sizeof(Frame)));
            if (f) tries.push_back(std::move(one));
          }
        },
    .step =
        [](Game &g) {
          if (g.watching) return;
          if (g.trip.state == Trip::WALKING && g.trip.lasted() >= next) {
            next = g.trip.lasted() + .1f;
            const size_t here = g.floor->zone[g.here()];
            const Spot to = g.floor->shift[here];
            mine.push_back({g.trip.lasted(), g.you.x, g.you.z, CrowdView::footing(*g.floor, g.you.x, g.you.z, g.you.yaw).y, to.x, to.z, g.you.yaw, g.you.steps, std::hypot(g.you.vx, g.you.vz), g.floor->car[here]});
          }
          if (put_away || g.trip.state != Trip::MADE_IT || !g.counts() || mine.size() < 40 || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          tries.push_back(mine);
          if (tries.size() > 10) tries.erase(tries.begin(), tries.end() - 10);
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf(), std::ios::binary);
          const uint32_t many = static_cast<uint32_t>(tries.size());
          f.write(reinterpret_cast<const char *>(&many), 4);
          for (const auto &one : tries) {
            const uint32_t n = static_cast<uint32_t>(one.size());
            f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(one.data()), static_cast<std::streamsize>(n * sizeof(Frame)));
          }
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &seats) {
          if (g.trip.state != Trip::WALKING || g.watching) return;
          const Spot here = g.floor->shift[g.floor->zone[g.here()]];
          for (const auto &one : tries)
            if (const auto f = at(one, g.trip.lasted()); f && std::hypot(f->x + f->sx - g.you.x - here.x, f->z + f->sz - g.you.z - here.z) > 1.2f)
              seats.push_back({f->x, f->y, f->z, f->yaw, (f->steps / 2 - std::floor(f->steps / 2)) * 24, 0, f->speed < .3f ? 1.f : 0.f, static_cast<float>(g.view.you_kind) + .45f, f->sx, f->sz});
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (g.trip.state != Trip::WALKING || g.watching) return;
          const Sprites::Color colors[]{{.3f, 1.2f, 3.4f, .45f, 1}, {.3f, 2.8f, 1.4f, .45f, 1}, {3.4f, 2.2f, .3f, .45f, 1}, {3.2f, .6f, 2.6f, .45f, 1}};
          for (size_t k = 0; k < tries.size(); k++)
            if (const auto f = at(tries[k], g.trip.lasted()))
              g.sprites.add({f->x + f->sx, f->y + .92f, f->z + f->sz}, .30f, colors[k % 4], Sprites::SOFT, 2.8f), g.sprites.add({f->x + f->sx, f->y + 2.02f, f->z + f->sz}, .12f, colors[k % 4], Sprites::DISC);
        },
    .usual = 0,
}};

}  // namespace ten_ghosts
