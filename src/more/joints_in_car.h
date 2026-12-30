#pragma once
// The track under the car, kept under everything else: a low thump as each axle of a truck meets
// a joint, so the pair comes closer together as the train gets faster, and a little flange
// squeal only where the track really bends.
static Idea joints_in_car({.name = "joints_in_car",
                         .about = "Rail joints and flange squeal while you ride", .part = true,
                         .sound = [](Game &g, Sounds &s, float dt) {
                           const int t = g.inside();
                           if (t < 0 || !g.riding()) return;
                           const Berth &b = g.floor->trains[static_cast<size_t>(t)];
                           const Train &train = g.trip.trains[static_cast<size_t>(t)];
                           const float a = train.along(g.trip.clock), was = train.along(g.trip.clock - dt);
                           if (a > 1e5f || was > 1e5f) return;
                           const float fast = std::fabs(a - was) / std::max(dt, .001f);
                           if (fast < .8f) return;
                           for (float axle : {0.f, 2.2f})
                             if (std::floor((a + axle) / 11.2f) != std::floor((was + axle) / 11.2f)) s.once("joints_in_car", std::min(.34f, .10f + fast / 55));
                           const float here = b.how_far({g.you.x, g.you.z}) + g.gone[static_cast<size_t>(t)];
                           const float bend = std::fabs(std::remainder(b.track(here - 12).at.turn - b.track(here + 12).at.turn, 2 * PI_F));
                           const float squeal = std::clamp((bend - .05f) * 4, 0.f, 1.f) * std::min(1.f, fast / 10);
                           if (squeal > .03f) s.loop("joints_squeal", squeal * .10f, .5f, .95f + fast / 120);
                         }});
