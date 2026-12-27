#pragma once
// A dance crew has taken the main hall, mat and boom box and all, and a ring of people has stopped round them.
// You go round the ring, the way everybody else does. That is the most Times Square thing in the station.
static Idea dancers_ring(
    {.name = "dancers_ring",
     .about = "A dance crew holds a ring in the main hall",
     .people =
         [](Game &g, std::vector<CrowdView::Seat> &out) {
           if (!g.riding() || g.station->name != "times_sq") return;
           const float t = g.crowd.time(), beat = t * 112.f / 60.f, pi = 3.14159265f;
           auto dancer = [&](float x, float d, float faces, float who, float up, float steps) {
             CrowdView::Seat s = g.somebody(g.place("hall42", 22.f + x, 64.f + d), faces, who, 0, steps);
             s.y += up;
             out.push_back(s);
           };
           // Two of them work round each other, one crosses the mat and jumps, and one keeps time by the boom box.
           for (int i = 0; i < 2; i++) {
             const float a = 2 * pi * (beat / 9.f + i * .5f), r = .88f + .22f * std::sin(2 * pi * beat / 4.f + i * pi);
             const float leap = std::fmod(beat + i * 4.f, 8.f), up = leap < 1 ? .30f * std::sin(pi * leap) : 0;
             dancer(r * std::cos(a), r * .82f * std::sin(a), std::atan2(-std::sin(a), .82f * std::cos(a)) * 180 / pi + (leap < 1 ? leap * 300 : 0), i ? 15.304795f : 25.304795f, up, t * 3.73f + i);
           }
           const float cross = std::sin(2 * pi * beat / 8.f), leap = std::fmod(beat + 2.f, 8.f);
           dancer(1.15f * cross, -.55f + .35f * std::cos(2 * pi * beat / 8.f), std::cos(2 * pi * beat / 8.f) > 0 ? 90 : 270, 30.302192f,
                  leap < 1 ? .42f * std::sin(pi * leap) : 0, t * 3.73f + .5f);
           dancer(.75f + .18f * std::sin(pi * beat), 1.25f, 180 + 24 * std::sin(pi * beat / 2), 12.305754f, .025f * std::fabs(std::sin(pi * beat)), t * 3.73f);
           // The ring: close where the hall is wide, thinner where people still have to get past.
           const float who[] = {8.41f, 18.67f, 3.23f, 27.81f, 13.56f, 31.34f, 6.72f, 21.18f, 16.88f, 29.45f, 10.61f, 24.27f, 1.79f, 19.52f, 33.36f, 14.93f, 26.64f, 5.48f, 22.75f, 17.29f};
           for (int i = 0; i < 19; i++) {
             const float a = 2 * pi * (i + .18f * std::sin(i * 2.7f)) / 19.f, r = 3.05f + .28f * std::sin(i * 1.93f) + (i % 5 == 3 ? .45f : 0);
             const float x = r * std::cos(a), d = r * .86f * std::sin(a);
             out.push_back(g.somebody(g.place("hall42", 22.f + x, 64.f + d), std::atan2(-x, -d) * 180 / pi + 7 * std::sin(i * 3.1f), who[i]));
           }
         },
     .sound =
         [](Game &g, Sounds &s, float) {
           if (g.station->name != "times_sq") return;
           const Game::Place at = g.place("hall42", 22.f, 64.f);
           const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 8);
           if (ear.volume > .003f) s.loop("dance_crew", .38f * ear.volume, ear.pan);
         }});
