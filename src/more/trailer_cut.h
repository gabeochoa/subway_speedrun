#pragma once
// Your run the way the competitive walking videos are made. Six of them were watched for this:
// vertical, one phone held low, one take in real time, somebody saying what they saw as it
// happened, a hit shown again slowly with a circle drawn round the person, and the time at the
// end. No outside camera, no beat, no letterbox.
//
// So the run is played through once before filming, to find what really happened in it: the
// hits, the gaps split, the slow one you were stuck behind, the fast one you followed, the
// stairs, the tap, the breath going. The captions are written from that and nothing else, plain
// and dry. There is no voice, only the station. clip.h makes the file, this is only the look.

namespace trailer_cut {

struct Beat {
  float clock = 0;
  std::string say;
  int person = -1;
  bool hit = false, near = false, there = true;
  int rank = 0;  // higher is more worth saying
};
struct Edit {
  std::vector<Beat> beats;    // the captions, in order
  std::vector<Beat> again;    // shown again slowly: the hits, or the nearest thing to one
  float time = 0, ends = 0;   // the run, and the trip clock when it ended
  int hits = 0;
  bool made = false, missed = false, out = false;
};
constexpr float LEAD = 5.5f, SLOW = .33f, BACK = .8f, ON = .4f, HOLD = 3.2f;
float seconds(const Edit &e) { return e.ends + 1 + HOLD + static_cast<float>(e.again.size()) * (BACK + ON) / SLOW; }

std::string person_said(const Crowd &c, int i) {
  if (i < 0) return "";
  return PERSONAS[c.who[static_cast<size_t>(i)]].name;
}

// Plays a run through with nobody watching and writes down what happened. tape may be empty, and
// then the run is the one the computer walks, which is how a film of it can be asked for at all.
Edit analyse(Run run, const Tape &tape, const std::vector<uint8_t> &moves) {
  Edit e;
  Workers none(0);
  run.you.alone = tape.steps.empty(), run.you.moves = moves;
  const FloorPlan &f = *run.floor;
  std::vector<Beat> found;
  auto say = [&](std::string words, int person = -1, int rank = 1, bool hit = false, bool near = false, bool there = true) { found.push_back({run.trip.clock, std::move(words), person, hit, near, there, rank}); };
  struct Was { float x, z; std::vector<float> crowd_x, crowd_z; };
  std::deque<Was> was;
  int hits = 0, steep_for = 0, stuck_for = 0, follow_for = 0;
  bool missed = false, winded = false, paid = false, was_steep = false;
  float last_gap = -99, last_near = -99, last_clear = -99, last_stuck = -99, last_follow = -99, last_phone = -99;
  int gaps = 0;

  for (int guard = 0; guard < 120 * 600 && run.trip.state < Trip::MADE_IT; guard++) {
    if (!tape.steps.empty()) tape.press(run.you, run.beat);
    run.step(none);
    if (run.trip.state != Trip::WALKING || guard % 12) continue;  // ten times a second is plenty to see it
    was.push_back({run.you.x, run.you.z, run.crowd.x, run.crowd.z});
    if (was.size() > 10) was.pop_front();
    const float now = run.trip.clock, speed = std::hypot(run.you.vx, run.you.vz);
    const float fx = std::sin(run.you.yaw), fz = std::cos(run.you.yaw);
    int nearest = -1, ahead = -1, left = -1, right = -1, front = -1;
    float near_d = 99, ahead_d = 99, left_d = 99, right_d = 99, front_d = 99;
    for (int i = 0; i < run.crowd.count(); i++) {
      const float dx = run.crowd.x[static_cast<size_t>(i)] - run.you.x, dz = run.crowd.z[static_cast<size_t>(i)] - run.you.z, d = std::hypot(dx, dz);
      if (d > 7 || f.zone[static_cast<size_t>(f.cell(run.crowd.x[static_cast<size_t>(i)], run.crowd.z[static_cast<size_t>(i)]))] != f.zone[run.here()]) continue;
      const float on = dx * fx + dz * fz, aside = dx * fz - dz * fx;
      if (d < near_d) near_d = d, nearest = i;
      if (on > -.3f && d < front_d) front_d = d, front = i;  // who a hit was with, not somebody behind the phone
      if (on > .3f && std::fabs(aside) < 1.1f && d < ahead_d) ahead_d = d, ahead = i;
      if (std::fabs(on) < .7f && aside < -.2f && d < left_d) left_d = d, left = i;
      if (std::fabs(on) < .7f && aside > .2f && d < right_d) right_d = d, right = i;
    }
    auto oncoming = [&](int i) { return i >= 0 && run.crowd.vx[static_cast<size_t>(i)] * fx + run.crowd.vz[static_cast<size_t>(i)] * fz < -.4f; };
    auto still = [&](int i) { return i >= 0 && std::hypot(run.crowd.vx[static_cast<size_t>(i)], run.crowd.vz[static_cast<size_t>(i)]) < .25f; };

    if (run.you.hits > hits) {
      hits = run.you.hits;
      nearest = front >= 0 ? front : nearest;
      const std::string who = person_said(run.crowd, nearest);
      const bool there = nearest >= 0 && std::hypot(was.front().crowd_x[static_cast<size_t>(nearest)] - was.front().x, was.front().crowd_z[static_cast<size_t>(nearest)] - was.front().z) < 9;  // not somebody a train has just put there
      say(who == "on their phone" ? "Collision. The phone never came up." : who == "tourist" ? "Collision. Tourists." : still(nearest) ? "Collision. Stopped dead." : oncoming(nearest) ? "Collision. Coming straight at me." : "Collision. That one is on me.", nearest, 9, true, false, there);
    }
    if (run.trip.missed && !missed) missed = true, say(run.trip.boards < 0 ? "That was the time I had." : "That was the 7:05.", -1, 8);
    if (run.you.winded && !winded) winded = true, say("Out of breath.", -1, 4);
    if (run.you.paid && !paid) say(speed > 2 ? "Clean tap." : "Through the turnstile.", -1, 5);
    paid = run.you.paid;
    const bool steep = f.steep[run.here()];
    steep_for = steep ? steep_for + 1 : 0;
    if (steep && !was_steep && steep_for == 1) say("Stairs.", -1, 3);
    was_steep = steep;

    if (left >= 0 && right >= 0 && left_d < 1.05f && right_d < 1.05f && speed > 2.2f && now - last_gap > 3.5f) {
      gaps = now - last_gap < 9 ? gaps + 1 : 1, last_gap = now;
      say(gaps >= 3 ? "Three gaps in a row." : gaps == 2 ? "Another gap." : "Split that gap.", nearest, 6);
    } else if (front >= 0 && front_d < .85f && speed > 2 && run.you.since_hit > 1.2f && now - last_near > 6) {
      last_near = now;
      say(oncoming(front) ? "Nearly. No contact." : "Close. Still clean.", front, 5, false, true, std::hypot(was.front().crowd_x[static_cast<size_t>(front)] - was.front().x, was.front().crowd_z[static_cast<size_t>(front)] - was.front().z) < 9);
    }
    stuck_for = ahead >= 0 && ahead_d < 1.7f && speed < 1.5f && !oncoming(ahead) ? stuck_for + 1 : 0;
    if (stuck_for == 10 && now - last_stuck > 9) {
      last_stuck = now;
      const int group = run.crowd.group[static_cast<size_t>(ahead)];
      int wide = 0;
      for (int i = 0; i < run.crowd.count(); i++) wide += group && run.crowd.group[static_cast<size_t>(i)] == group;
      const std::string who = person_said(run.crowd, ahead);
      say(wide >= 3 ? "Three wide. No way through." : wide == 2 ? "Two wide, and not moving over." : who == "on their phone" ? "Stuck behind a phone." : who == "tourist" ? "Tourists. Not looking where they are going." : "Stuck behind this one.", ahead, 6);
    }
    follow_for = ahead >= 0 && ahead_d > 1 && ahead_d < 2.8f && run.crowd.who[static_cast<size_t>(ahead)] == HURRIED && speed > 2.2f ? follow_for + 1 : 0;
    if (follow_for == 15 && now - last_follow > 14) last_follow = now, say("This one knows where they are going.", ahead, 5);
    if (ahead >= 0 && ahead_d < 1.4f && oncoming(ahead) && person_said(run.crowd, ahead) == "on their phone" && now - last_phone > 12) last_phone = now, say("Phone. Look up.", ahead, 4);
    if (speed > 3.1f && ahead_d > 5.5f && now - last_clear > 13 && now > 4) last_clear = now, say("In the clear.", -1, 2);
  }

  e.time = run.trip.time, e.ends = run.trip.clock, e.hits = run.you.hits;
  e.made = run.trip.state == Trip::MADE_IT, e.missed = run.trip.missed, e.out = run.trip.boards < 0;
  // The hits again, three at most, and if there were none the nearest thing to one. A run with
  // no collision in it is worth saying out loud, and the replay is where you see it was clean.
  for (const Beat &b : found)
    if (b.hit && b.there && e.again.size() < 3) e.again.push_back(b);
  if (e.again.empty())
    for (const Beat &b : found)
      if (b.near && b.there) { e.again.push_back(b); break; }
  // Captions with room to breathe. What mattered wins the space, and the rest is left out.
  std::ranges::sort(found, [](const Beat &a, const Beat &b) { return a.rank != b.rank ? a.rank > b.rank : a.clock < b.clock; });
  for (const Beat &b : found)
    if (std::ranges::none_of(e.beats, [&](const Beat &o) { return std::fabs(o.clock - b.clock) < 3.4f; })) e.beats.push_back(b);
  std::ranges::sort(e.beats, {}, &Beat::clock);
  return e;
}

Edit edit;
bool have = false, replaying = false;
size_t next = 0;
std::optional<Run> held;
float circle_x = -999, circle_y = -999;

void prepare(Game &g) {
  if (have) return;
  have = true, replaying = false, next = 0, held.reset();
  edit = analyse(g.opening, g.script, g.you.moves);
  std::printf("trailer: %.2f seconds of run, %d hits, %zu shown again, %zu captions, %.2f seconds of film\n", edit.time, edit.hits, edit.again.size(), edit.beats.size(), seconds(edit));
}
void source(Game &g, Run &run) { run.you.alone = g.script.steps.empty(), run.you.moves = g.you.moves; }

std::string caption(Game &g) {
  if (replaying) return edit.again[next].hit ? "Again, slower." : "Again, slower. No contact.";
  if (g.trip.clock < 2.2f) {
    const std::string off = g.trip.came < 0 ? "In from the street." : std::format("Off the {}.", g.floor->trains[static_cast<size_t>(g.trip.came)].services[static_cast<size_t>(g.trip.rode)].letter);
    return g.trip.boards < 0 ? off + " Out by 7:05." : std::format("{} My {} leaves at 7:05.", off, g.floor->trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)].letter);
  }
  for (const Beat &b : edit.beats)
    if (g.trip.clock >= b.clock - .3f && g.trip.clock < b.clock + (b.hit || b.near ? .6f : 2.6f)) return b.say;  // a hit is shown again next, not captioned twice
  return "";
}

void said(Hud &h, const std::string &words, float w, float y, float size) {
  if (words.empty()) return;
  while (size > 30 && h.wide(h.bold, words, size) > w - 90) size -= 2;
  const float x = (w - h.wide(h.bold, words, size)) / 2;
  for (const auto &[dx, dy] : {std::pair{-3.f, 0.f}, {3.f, 0.f}, {0.f, -3.f}, {0.f, 3.f}, {-2.f, -2.f}, {2.f, 2.f}, {-2.f, 2.f}, {2.f, -2.f}}) h.write(h.bold, words, x + dx, y + dy, size, {5, 5, 6, 235});
  h.write(h.bold, words, x, y, size, Hud::CHALK);
}

// Where somebody lands on the bent picture, the way the face squares work it out.
std::optional<raylib::Vector3> on_screen(Game &g, int person, float w, float high, float up = .95f) {
  if (person < 0 || person >= g.crowd.count()) return {};
  const size_t i = static_cast<size_t>(person);
  const Spot to = g.floor->shift[g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))]];
  const raylib::Vector3 q{g.crowd.x[i] + to.x, g.floor->height(g.crowd.x[i], g.crowd.z[i]) + up, g.crowd.z[i] + to.z};
  const View &v = g.menu.view;
  const raylib::Matrix &m = v.vp;
  const float depth = m.m3 * q.x + m.m7 * q.y + m.m11 * q.z + m.m15;
  if (depth < .1f) return {};
  const float x = (m.m0 * q.x + m.m4 * q.y + m.m8 * q.z + m.m12) / depth * .5f * v.aspect, y = (m.m1 * q.x + m.m5 * q.y + m.m9 * q.z + m.m13) / depth * .5f, r = std::hypot(x, y);
  float s = r;
  for (int k = 0; k < 8; k++) s -= (s * (1 + g.film.bend1 * s * s + g.film.bend2 * s * s * s * s) * g.film.zoom - r) / ((1 + 3 * g.film.bend1 * s * s + 5 * g.film.bend2 * s * s * s * s) * g.film.zoom);
  const float k = r > 1e-5f ? s / r : 1 / g.film.zoom;
  return raylib::Vector3{(x * k / v.aspect + .5f) * w, (1 - (y * k + .5f)) * high, depth};
}

inline Idea idea{{
    .name = "trailer_cut",
    .about = "F6 makes the competitive walking film of your run",
    .start = [](Game &g) { have = false, replaying = false, next = 0, held.reset(); if (clip::filming(g, "trailer")) prepare(g); },
    .step =
        [](Game &g) {
          if (!clip::filming(g, "trailer")) return;
          prepare(g);
          if (replaying) {
            if (g.trip.clock < edit.again[next].clock + ON) return;
            static_cast<Run &>(g) = *held;
            held.reset(), replaying = false, next++, g.speed = 1, g.fresh = true;
            return;
          }
          if (next >= edit.again.size() || g.trip.clock < edit.again[next].clock + .6f) return;
          held = static_cast<const Run &>(g);
          static_cast<Run &>(g) = g.opening;
          source(g, g);
          Workers none(0);
          while (g.trip.clock < edit.again[next].clock - BACK) {
            if (!g.script.steps.empty()) g.script.press(g.you, g.beat);
            g.step(none);
          }
          replaying = true, g.speed = SLOW, g.fresh = true, circle_x = -999;
        },
    .keys =
        [](Game &g) {
          if (clip::filming(g) || !graphics::is_key_pressed(raylib::KEY_F6) || g.trip.state < Trip::MADE_IT) return;
          const Tape &tape = clip::mine_time > 0 ? clip::mine : g.best;
          if (tape.steps.empty()) return void(clip::make(g, "trailer"));
          const Edit e = analyse(g.opening, tape, {});
          clip::make(g, "trailer", seconds(e), LEAD);
        },
    .things = [](Game &g, const View &, const Zones &) { if (clip::filming(g, "trailer")) g.options.words = false; },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (clip::filming(g) || g.trip.state < Trip::MADE_IT || !clip::line().empty()) return;
          const auto at = h.board(72);
          if (at) h.write(h.plain, "F6  the competitive walking film", at->x + 22, at->y + 23, 27, Hud::CHALK);
        },
    .heard =
        [](Game &g, Sounds &s, Sounds::Moment &m) {
          if (!clip::filming(g, "trailer")) return;
          prepare(g);
          s.all = replaying ? .5f : 1.f;
          m.count = m.go = false;
          clip::over(g, [&](Hud &h, float w, float high) {
            if (g.trip.clock < 3) {  // the title the way those apps put it, small and in the way of nothing
              const std::string where = g.floor->trains.empty() ? "" : g.floor->trains[0].stop;
              for (const auto &[dx, dy] : {std::pair{-2.f, 0.f}, {2.f, 0.f}, {0.f, 2.f}}) h.write(h.plain, "Competitive walking", 36 + dx, 196 + dy, 42, {5, 5, 6, 220}), h.write(h.plain, where, 36 + dx, 246 + dy, 36, {5, 5, 6, 220});
              h.write(h.plain, "Competitive walking", 36, 196, 42, Hud::CHALK), h.write(h.plain, where, 36, 246, 36, Hud::CHALK);
            }
            if (replaying) {
              if (const auto at = on_screen(g, edit.again[next].person, w, high); at && at->z < 12) {
                circle_x = circle_x < -900 ? at->x : circle_x + (at->x - circle_x) * .55f, circle_y = circle_y < -900 ? at->y : circle_y + (at->y - circle_y) * .55f;
                // Drawn with a finger, so it is not a circle and it does not close neatly.
                const float tall = std::clamp(1700.f / std::max(.6f, at->z), 240.f, high * .68f), rx = tall * .34f, ry = tall * .58f;
                raylib::Vector2 was{};
                for (int i = 0; i <= 44; i++) {
                  const float a = static_cast<float>(i) / 44 * 2.18f * PI_F - .4f, wobble = 1 + .045f * std::sin(a * 3 + 1.7f) + .03f * std::sin(a * 7);
                  const raylib::Vector2 p{(circle_x + std::cos(a) * rx * wobble) * h.u, (circle_y + std::sin(a) * ry * wobble) * h.u};
                  if (i) raylib::DrawLineEx(was, p, 8 * h.u, {232, 30, 82, 255});
                  was = p;
                }
              }
            }
            if (g.trip.state >= Trip::MADE_IT && !replaying) {
              const bool best = g.best.time > 0 && std::fabs(g.best.time - edit.time) < .05f, beaten = g.best.time > 0 && g.best.time < edit.time - .05f;
              said(h, std::format("{}. {}", Hud::timer(edit.time), !edit.made ? "Wrong train." : beaten ? "Not my best." : best ? "My best on this one." : edit.hits == 0 ? "No collisions." : "We keep it pushing."), w, high * .74f, 68);
            } else
              said(h, caption(g), w, high * .74f, 68);
            clip::sign(g, h);
          });
        },
}};

}  // namespace trailer_cut
