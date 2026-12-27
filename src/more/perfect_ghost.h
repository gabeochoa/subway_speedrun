#pragma once
// The tool-assisted perfect run, walking beside you in gold. The computer plays the trip again
// in the background once it knows the moves, so asking for the ghost never makes you wait.

namespace perfect_ghost {

struct Frame { float t, x, z, yaw, steps, speed, sx, sz, y; int car; };
std::vector<Frame> ghost;
std::future<std::vector<Frame>> soon;
std::string whose;
bool asked = false;

std::optional<Frame> now(Game &g) {
  if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) ghost = soon.get();
  const float t = g.trip.lasted();
  if (ghost.size() < 2 || g.watching || g.trip.state != Trip::WALKING || t < ghost.front().t || t > ghost.back().t) return {};
  const size_t i = std::min(ghost.size() - 2, static_cast<size_t>(std::upper_bound(ghost.begin(), ghost.end(), t, [](float v, const Frame &f) { return v < f.t; }) - ghost.begin() - 1));
  Frame a = ghost[i], b = ghost[i + 1];
  if (a.car >= 0) return {};
  const Spot mine = g.floor->shift[g.floor->zone[g.here()]];
  if (std::hypot(a.x + a.sx - g.you.x - mine.x, a.z + a.sz - g.you.z - mine.z) < 1.5f && std::fabs(a.y - g.floor->height(g.you.x, g.you.z)) < 1.5f) return {};
  if (b.car >= 0 || a.sx != b.sx || a.sz != b.sz || std::hypot(b.x - a.x, b.z - a.z) > 2) return a;
  const float k = std::clamp((t - a.t) / std::max(.001f, b.t - a.t), 0.f, 1.f);
  a.x += (b.x - a.x) * k, a.z += (b.z - a.z) * k, a.y += (b.y - a.y) * k;
  a.yaw += std::remainder(b.yaw - a.yaw, 2 * PI_F) * k, a.steps += (b.steps - a.steps) * k;
  return a;
}

inline Idea idea{{
    .name = "perfect_ghost",
    .about = "the tool-assisted perfect run walks beside you",
    .start =
        [](Game &g) {
          const std::string trip = std::format("{}:{}:{}:{}", g.options.seed.name, g.options.people, g.trip.from, g.trip.to);
          if (trip != whose) whose = trip, ghost.clear(), soon = {}, asked = false;
        },
    .step =
        [](Game &g) {
          if (asked || g.perfect.moves.empty()) return;
          asked = true;
          soon = std::async(std::launch::async, [run = g.opening, moves = g.perfect.moves, plan = *g.floor]() mutable {
            std::vector<Frame> out;
            run.floor = &plan, run.crowd.plan = &plan;
            Workers none(2);
            run.you.alone = true, run.you.moves = moves;
            float next = 0;
            while (run.trip.state < Trip::MADE_IT && run.trip.clock < 600) {
              run.step(none);
              if (run.trip.state != Trip::WALKING || run.trip.lasted() < next) continue;
              next = run.trip.lasted() + 1.f / 30;
              const size_t here = run.floor->zone[run.here()];
              const Spot to = run.floor->shift[here];
              out.push_back({run.trip.lasted(), run.you.x, run.you.z, run.you.yaw, run.you.steps, std::hypot(run.you.vx, run.you.vz), to.x, to.z, CrowdView::footing(*run.floor, run.you.x, run.you.z, run.you.yaw).y, run.floor->car[here]});
            }
            return out;
          });
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &seats) {
          const std::optional<Frame> f = now(g);
          if (f) seats.push_back({f->x, f->y, f->z, f->yaw, (f->steps / 2 - std::floor(f->steps / 2)) * 24, 0, f->speed < .3f ? 1.f : 0.f, static_cast<float>(g.view.you_kind) + .45f, f->sx, f->sz});
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          const std::optional<Frame> f = now(g);
          if (!f) return;
          g.sprites.add({f->x + f->sx, f->y + .92f, f->z + f->sz}, .5f, {4.5f, 2.8f, .35f, .82f, 1}, Sprites::SOFT, 2.2f);
          g.sprites.add({f->x + f->sx, f->y + 2.02f, f->z + f->sz}, .13f, {4.5f, 2.9f, .4f, .95f, 1}, Sprites::DISC);
        },
    .usual = 0,
}};

}  // namespace perfect_ghost
