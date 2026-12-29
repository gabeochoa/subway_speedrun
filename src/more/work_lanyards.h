#pragma once
// Half the evening crowd came straight from an office and never took the badge off. People in work clothes may have a lanyard now, badge down at the waist.
static Idea work_lanyards({.name = "work_lanyards",
                    .about = "People still have their work badges on", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"work_lanyards"};
                      static constexpr raylib::Vector3 HEAD[] = {{0.025f, 0.279f, 0.112f}, {0.034f, 0.268f, 0.085f}, {0.037f, 0.238f, 0.079f}, {0.004f, 0.320f, 0.131f}, {0.007f, 0.320f, 0.132f}, {-0.002f, 0.331f, 0.176f}, {0.003f, 0.411f, 0.145f}, {0.009f, 0.430f, 0.157f}, {0.037f, 0.249f, 0.089f}, {0.038f, 0.225f, 0.099f}, {0.033f, 0.230f, 0.116f}, {0.013f, 0.295f, 0.162f}, {-0.021f, 0.257f, 0.115f}, {-0.020f, 0.250f, 0.096f}, {-0.004f, 0.318f, 0.077f}, {-0.021f, 0.265f, 0.113f}, {0.036f, 0.258f, 0.075f}, {0.030f, 0.381f, 0.106f}, {-0.007f, 0.233f, 0.152f}, {0.038f, 0.236f, 0.071f}, {0.016f, 0.310f, 0.127f}, {0.004f, 0.325f, 0.126f}, {0.002f, 0.357f, 0.170f}, {0.004f, 0.311f, 0.176f}, {0.017f, 0.319f, 0.145f}, {0.009f, 0.350f, 0.130f}, {0.009f, 0.322f, 0.135f}, {-0.000f, 0.304f, 0.177f}, {0.004f, 0.320f, 0.160f}, {0.004f, 0.318f, 0.116f}, {0.007f, 0.373f, 0.171f}, {0.006f, 0.322f, 0.142f}, {0.007f, 0.315f, 0.161f}, {-0.003f, 0.423f, 0.100f}, {0.004f, 0.315f, 0.155f}};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (s.rest > 1 && s.rest < CrowdView::BUSY) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        const int bodies[] = {g.view.named("Business_Female_01"), g.view.named("Business_Female_02"), g.view.named("Business_Female_04"), g.view.named("Business_Male_01"), g.view.named("Business_Male_02"), g.view.named("Business_Male_05"), g.view.named("Business_Male_07"), g.view.named("Business_Female_03"), g.view.named("Business_Male_03"), g.view.named("Business_Male_04"), g.view.named("Business_Male_06")};
                        const int heads[] = {0, 1, 2, 3, 4, 5, 6, 0, 4, 3, 5};
                        const auto at = std::ranges::find(bodies, static_cast<int>(s.who));
                        if (at == std::end(bodies) || Crowd::share(dice, 61) > .025f) continue;  // one in forty people from an office
                        const CrowdView::Hold h = g.view.hold(s, false);
                        const raylib::Vector3 o = HEAD[heads[at - std::begin(bodies)]];
                        const float k = .95f + .1f * (s.who - std::floor(s.who)), si = std::sin(s.yaw), co = std::cos(s.yaw);
                        const float mx = h.at.x + o.x * k, mz = h.at.z + o.z * k;
                        Placed p{s.x + s.sx + mx * co + mz * si, s.y + h.at.y + o.y * k, s.z + s.sz - mx * si + mz * co, s.yaw + h.twist * .5f};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 79) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

static Idea work_lanyards_row({.name = "work_lanyards_row", .about = "Close row", .terminal = true, .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
  if (!g.riding()) return;
  out.push_back(g.somebody(g.place("main", 64.6f, 8.5f), 255, static_cast<float>(g.view.named("Business_Male_02")) + 0.237846f));
}, .usual = 0});
