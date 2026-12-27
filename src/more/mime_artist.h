#pragma once
// A mime in stripes explores an invisible box in the hall, slowly and with great seriousness, while the hat for money does most of the work.
static Idea mime_artist({.name = "mime_artist",
                    .about = "A mime and an invisible box",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      const float t=g.crowd.time(), pi=3.14159265f;
                      // The invisible box, explored slowly from inside.
                      CrowdView::Seat s=g.somebody(g.place("hall42",8.f+.45f*std::sin(pi*t/6),57.f+.35f*std::cos(pi*t/6)),180+55*std::sin(pi*t/6),20.302192f,CrowdView::BUSY+1);
                      s.idle=CrowdView::eyes_down(t/6); out.push_back(s);
                      out.push_back(g.somebody(g.place("hall42",6.5f,54.8f),35,13.56f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"mime_artist"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "mime_artist";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});
