#pragma once
// Dogs ride in bags here, and everybody pretends not to look. A few people have a small dog in a tote now, head out and paws on the edge.
static Idea dog_in_bag({.name = "dog_in_bag",
                    .about = "A small dog is riding in a bag", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"dog_in_bag"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (s.rest > 1 && s.rest < CrowdView::BUSY) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 59) > .01f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 71) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

static Idea dog_row({.name="dog_row",.about="A dog close", .terminal = true,.people=[](Game &g,std::vector<CrowdView::Seat> &out){if(g.riding()) out.push_back(g.somebody(g.place("main",64.6f,8.5f),255,static_cast<float>(g.view.named("Male_Adult_02")) + 0.469367f));},.usual=0});

// For the first picture: level with the dog's face, ninety centimetres from the bag. Off unless asked.
static Idea dog_camera({.name = "dog_camera", .about = "Level with the terrier", .terminal = true, .camera = [](Game &g, View &v, Zones &seen) {
  const auto bag = g.place("main", 64.55f, 8.12f), at = g.place("main", 63.70f, 7.85f);
  seen = g.floor->sees[bag.zone];
  v.cam.position = {at.at.x, at.at.y + .75f, at.at.z};
  v.cam.target = {bag.at.x, bag.at.y + .72f, bag.at.z};
  v.cam.up = {0, 1, 0}, v.cam.fovy = 40;
  v.aim();
}, .usual = 0});
