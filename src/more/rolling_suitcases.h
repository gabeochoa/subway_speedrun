#pragma once
// Carry-ons that roll like carry-ons. A case is a trailer: its axle keeps exactly the handle's length from the hand and
// can only move along the way its wheels point, so it follows round corners, cuts them a little, and never slides sideways.
// Pulled cases tip back on two wheels, spinners stay upright on four, standing people stand theirs up, and on stairs the
// case is carried by its top handle. The floor under the axle is the floor the wheels are on, slopes included.
namespace rolling_suitcases_state {
struct Case { float x, z, yaw, at; bool upright; };
inline std::unordered_map<uint32_t, Case> cases;
inline float last = -1;
}  // namespace rolling_suitcases_state
static Idea rolling_suitcases(
    {.name = "rolling_suitcases",
     .about = "Suitcases roll behind people who are here for the day", .part = true,
     .start = [](Game &) { rolling_suitcases_state::cases.clear(), rolling_suitcases_state::last = -1; },
     .things =
         [](Game &g, const View &, const Zones &) {
           using namespace rolling_suitcases_state;
           static constexpr const char *PULLED[] = {"rolling_suitcases", "suitcase_navy", "suitcase_red", "suitcase_grey"};
           static constexpr const char *UP[] = {"suitcase_up_black", "suitcase_up_navy", "suitcase_up_red", "suitcase_up_grey"};
           static constexpr const char *CARRY[] = {"suitcase_carry_black", "suitcase_carry_navy", "suitcase_carry_red", "suitcase_carry_grey"};
           for (const char *c : PULLED) g.station->rooms.piece(c).placed.clear();
           for (const char *c : UP) g.station->rooms.piece(c).placed.clear();
           for (const char *c : CARRY) g.station->rooms.piece(c).placed.clear();
           if (!g.riding()) return;
           const float now = g.crowd.time(), dt = last < 0 ? 0.f : std::clamp(now - last, 0.f, .1f);
           last = now;
           for (const CrowdView::Seat &s : g.view.close_up()) {
             if ((s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;  // carrying is past this too, so full hands stay full of pizza
             const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
             if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 41) > .07f || s.rest >= CrowdView::BUSY || Crowd::share(dice, 43) <= .20f || Crowd::share(dice, 45) <= .16f || Crowd::share(dice, 48) <= .06f || Crowd::share(dice, 44) <= .42f || Crowd::share(dice, 57) <= .06f || Crowd::share(dice, 46) <= .22f || Crowd::share(dice, 58) <= .18f) continue;  // one thing per person: no bag, phone, cup, guitar, pizza, shopping, board, umbrella or mat
             const size_t colour = Crowd::scramble(dice + 7) % 4;
             const CrowdView::Hold h = g.view.hold(s, true);
             const float si = std::sin(s.yaw), co = std::cos(s.yaw);
             // The hand, in the plan. A pulling hand does not swing, so only a little of the filmed swing survives.
             const float hx = s.x + h.at.x * co + h.at.z * .55f * si, hz = s.z - h.at.x * si + h.at.z * .55f * co;
             if (std::fabs(s.slope) > .08f) {  // stairs: carried by the top handle, hanging at the side
               cases.erase(dice);
               Placed p{hx + s.sx, s.y + h.at.y + .04f, hz + s.sz, s.yaw};
               p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
               g.station->rooms.piece(CARRY[colour]).placed.push_back(p);
               continue;
             }
             const bool spinner = Crowd::share(dice, 43) < .38f;
             const float reach = spinner ? .12f : .56f;  // axle to grip, on the floor: the tilted handle, or an upright case beside the hand
             auto [it, fresh] = cases.try_emplace(dice, Case{hx - si * reach, hz - co * reach, s.yaw, now, spinner});
             Case &c = it->second;
             if (now - c.at > 2 || std::hypot(hx - c.x, hz - c.z) > 4) c = {hx - si * reach, hz - co * reach, s.yaw, now, spinner};  // out of sight a while, or a new sheet
             c.at = now;
             // The trailer step, in small pieces so a corner is a corner: pull the hitch, then the axle follows at exactly
             // the handle's length, moving only along its own wheels.
             for (int k = 0; k < 4 && dt > 0; k++) {
               const float dx = hx - c.x, dz = hz - c.z, d = std::hypot(dx, dz) + 1e-6f;
               c.x += dx / d * (d - reach), c.z += dz / d * (d - reach);  // grip stays in the hand
               const float want = std::atan2(hx - c.x, hz - c.z);
               c.yaw += std::remainder(want - c.yaw, 2 * PI_F) * (spinner ? .06f : 1.f);  // spinners swivel late, pulled cases point at the hand
             }
             const size_t cell = static_cast<size_t>(g.floor->cell(c.x, c.z));
             if (!g.floor->open[cell]) c.x = hx - si * reach, c.z = hz - co * reach, c.yaw = s.yaw;
             const float y = g.floor->height(c.x, c.z);
             const bool still = s.rest > .65f;
             Placed p{c.x + s.sx, y, c.z + s.sz, c.yaw};
             p.sx = s.sx, p.floor = y, p.sz = s.sz;
             g.station->rooms.piece(still || spinner ? UP[colour] : PULLED[colour]).placed.push_back(p);
           }
           if (cases.size() > 400) cases.clear();
         }});
// For looking at the wheels: a low camera that stays beside one case. Off unless somebody asks.
namespace rolling_suitcases_state {
inline uint32_t watched = 0;
inline float camera_yaw = 0, camera_x = 0, camera_z = 0;
}  // namespace rolling_suitcases_state
static Idea suitcase_camera(
    {.name = "suitcase_camera",
     .about = "A low camera beside one suitcase", .terminal = true,
     .start = [](Game &) { rolling_suitcases_state::watched = 0; },
     .camera =
         [](Game &g, View &v, Zones &seen) {
           using namespace rolling_suitcases_state;
           if (!g.riding()) return;
           size_t me = SIZE_MAX;
           for (size_t i = 0; i < g.crowd.x.size(); i++)
             if (watched && std::bit_cast<uint32_t>(g.crowd.luck[i]) == watched) me = i;
           if (me == SIZE_MAX) {
             float best = 1e9f;
             for (size_t i = 0; i < g.crowd.x.size(); i++) {
               const float who = static_cast<float>(g.view.body(g.crowd.kind[i], Crowd::scramble(g.crowd.dice[i] + 977 * (g.crowd.place[i] + 1u)))) + g.crowd.luck[i] * .99f;
               const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(who));
               const size_t cell = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
               if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 41) > .07f || Crowd::share(dice, 43) < .38f || Crowd::share(dice, 45) <= .16f || Crowd::share(dice, 48) <= .06f || Crowd::share(dice, 44) <= .42f || Crowd::share(dice, 57) <= .06f || Crowd::share(dice, 46) <= .22f || Crowd::share(dice, 58) <= .18f || g.crowd.who[i] == PHONE || g.floor->steep[cell] || g.floor->car[g.floor->zone[cell]] >= 0 || g.crowd.rest[i] > .4f) continue;
               const float d = std::hypot(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z);
               if (d < best) best = d, me = i;
             }
             if (me == SIZE_MAX) return;
             watched = std::bit_cast<uint32_t>(g.crowd.luck[me]), camera_yaw = g.crowd.yaw[me], camera_x = camera_z = 0;
           }
           const size_t cell = static_cast<size_t>(g.floor->cell(g.crowd.x[me], g.crowd.z[me]));
           const Spot shift = g.floor->shift[g.floor->zone[cell]];
           seen = g.floor->sees[g.floor->zone[cell]];
           camera_yaw += std::remainder(g.crowd.yaw[me] - camera_yaw, 2 * PI_F) * .06f;
           const float hx = std::sin(camera_yaw), hz = std::cos(camera_yaw), y = g.floor->height(g.crowd.x[me], g.crowd.z[me]);
           float cx = g.crowd.x[me] - hx * 2.0f + hz * .9f, cz = g.crowd.z[me] - hz * 2.0f - hx * .9f;
           if (!g.floor->walkable(cx, cz)) cx = g.crowd.x[me] - hx * 2.0f - hz * .9f, cz = g.crowd.z[me] - hz * 2.0f + hx * .9f;
           if (!g.floor->walkable(cx, cz)) cx = g.crowd.x[me] - hx * 1.9f, cz = g.crowd.z[me] - hz * 1.9f;
           if (std::getenv("SUITCASE_DEBUG") && int(g.crowd.time() * 2) != int((g.crowd.time() - .02f) * 2))
             std::fprintf(stderr, "CASE %.1f %s %.1f %.1f yaw %.2f steep %d\n", g.crowd.time(), g.floor->zones[g.floor->zone[cell]].c_str(), g.crowd.x[me] + shift.x, -(g.crowd.z[me] + shift.z), g.crowd.yaw[me], (int)g.floor->steep[cell]);
           if (!camera_x && !camera_z) camera_x = cx + shift.x, camera_z = cz + shift.z;
           camera_x += (cx + shift.x - camera_x) * .35f, camera_z += (cz + shift.z - camera_z) * .35f;
           v.cam.position = {camera_x, std::max(y + 1.0f, g.floor->height(cx, cz) + .85f), camera_z};
           v.cam.target = {g.crowd.x[me] + shift.x - hx * .35f, y + .38f, g.crowd.z[me] + shift.z - hz * .35f};
           v.cam.up = {0, 1, 0};
           v.aim();
         },
     .usual = 0});

// For the picture: one person walking across the hall pulling one case, holding nothing else. Off unless asked.
static Idea suitcase_close({.name = "suitcase_close", .about = "One pulled case from the side", .terminal = true, .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
  if (g.riding()) out.push_back(g.somebody(g.place("main", 64.6f, 8.5f), 180, static_cast<float>(g.view.named("Male_Adult_11")) + 0.236703f, 0, 1.4f));
}, .usual = 0});
