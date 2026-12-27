#pragma once
// It is late December, so a loose procession of cheap Santas and a couple of elves crosses the main hall and eventually comes back, because nobody in the group knows which stairs they want.
static Idea santacon({.name = "santacon",
                    .about = "Ten Santas cross the hall",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      const float t=g.crowd.time(), pi=3.14159265f;
                      const float who[]={10.301918f,20.302192f,27.306987f,15.304795f,30.302192f,12.305754f,18.302192f,25.304795f,22.302192f,17.303836f};
                      for(int i=0;i<10;i++){ const float u=2*pi*(t-i*1.1f)/90.f, going=std::cos(u);
                        out.push_back(g.somebody(g.place("hall42",30.f+17.f*std::sin(u),64.f+2.f*std::sin(i*2.3f)+1.f*std::sin(u*2)),going>=0?90:270,who[i],std::fabs(going)<.15f?1.f:0.f,(t-i)*1.3f)); }
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"santacon", "santacon", "santacon", "santacon_elf", "santacon", "santacon", "santacon", "santacon_elf", "santacon", "santacon"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 10.301918f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 27.306987f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 15.304795f) < .00001f) piece = "santacon_elf";
                                 if (std::fabs(s.who - 30.302192f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 12.305754f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 18.302192f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 25.304795f) < .00001f) piece = "santacon_elf";
                                 if (std::fabs(s.who - 22.302192f) < .00001f) piece = "santacon";
                                 if (std::fabs(s.who - 17.303836f) < .00001f) piece = "santacon";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});
