#pragma once
// Draws the crowd. Near people get every triangle, far ones a few dozen, and nobody behind the camera is sent at all.
#include "crowd.h"
#include "gpu.h"
#include "rooms.h"
#include <filesystem>
#include <cmath>
#include <map>
#include <optional>
#include <set>

struct Face { float x, y, half, z, fade = 1; };


// What is wrong with the people list, or nothing. An unknown kind used to index past the kinds,
// and more bodies than the shader holds was only a log line on the way to drawing them anyway.
inline std::string people_error(const std::string &path) {
  std::ifstream in(path);
  if (!in) return std::format("{}: there is no people list here", path);
  struct Listed { std::string name, stands_for; float share = 0; };
  std::vector<Listed> listed;
  std::set<std::string> names, kinds;
  for (std::string line; std::getline(in, line);) {
    std::istringstream words(line.substr(0, line.find('#')));
    Listed one;
    if (!(words >> one.name)) continue;
    std::string extra;
    const bool more = bool(words >> one.stands_for);
    if (more && one.stands_for != "nobody" && !(words >> one.share)) return std::format("{}: {} stands for {} but says no share", path, one.name, one.stands_for);
    if (words >> extra) return std::format("{}: {} has more on its line than a name, a kind and a share", path, one.name);
    if (!names.insert(one.name).second) return std::format("{}: {} is listed twice", path, one.name);
    if (one.stands_for.empty()) kinds.insert(one.name);
    if (!std::isfinite(one.share) || one.share < 0 || one.share > 1) return std::format("{}: {} has a share of {}, and a share is from 0 to 1", path, one.name, one.share);
    listed.push_back(one);
  }
  if (listed.empty() || kinds.empty()) return std::format("{}: the list has no kinds for a seed to draw", path);
  if (listed.size() > 56) return std::format("{}: {} bodies, and person.vs only has room for 56", path, listed.size());
  std::map<std::string, float> shares;
  for (const Listed &one : listed) {
    if (one.stands_for.empty() || one.stands_for == "nobody") continue;
    if (!kinds.contains(one.stands_for)) return std::format("{}: {} stands for {}, which is not a kind in the list", path, one.name, one.stands_for);
    if ((shares[one.stands_for] += one.share) > 1) return std::format("{}: the other bodies for {} add up to more than everybody", path, one.stands_for);
  }
  return {};
}

class CrowdView {
public:
  static constexpr int LODS = 5;
  static constexpr float SITTING = 2, SITTING_WITH_PHONE = 2.5f, BUSY = 3;  // for rest. BUSY and up: the legs walk or stand, the rest of them is on the phone
  // Playing an instrument (tools/people_playing.py). idle runs 0 to 2, there and back, so a piece puts the hands in time with its music.
  static constexpr float CARRYING = 20;  // a pizza box with both hands (tools/people_pizza.py)
  static constexpr float PUNCH = 22;  // annoyed, then one swing (tools/people_punch.py)
  static constexpr float COFFEE = 21;  // a cup at chest height (tools/people_coffee.py)
  static constexpr float PLAYING = 10, BOWING = 10, KEYS = 11, SQUEEZING = 12, STRUMMING = 13, FLUTE = 14, BOWING_SITTING = 15, DRUMMING = 16, STRUMMING_SITTING = 17, SAW = 18;
  static constexpr float FAR_EDGE[LODS] = {4.f, 9.f, 18.f, 34.f, 1e9f};
  std::vector<PersonKind> kinds;  // the kinds a seed draws, in people.txt order. There are more bodies than kinds
  // Which body somebody of this kind is seen in. Their own dice say, and say the same every frame, but
  // nothing in the crowd ever reads it back: the trip was already worked out in kinds.
  size_t body(size_t kind, uint32_t dice) const {
    float left = Crowd::share(dice ^ 0x6d2b79f5u, 17);
    for (const StandIn &other : stand_ins[kind])
      if ((left -= other.share) < 0) return other.body;
    return kind;
  }
  float idle_time(size_t at) const { return measures[at].idle_time; }  // a body, kind or not
  int bodies() const { return static_cast<int>(models.size()); }
  int named(std::string_view name) const {  // which body somebody is, for a piece that wants a police officer rather than a number
    const auto at = std::ranges::find(names, name);
    if (at == names.end()) log_error("nobody here is called {}", name);
    return at == names.end() ? 0 : static_cast<int>(at - names.begin());
  }
  int drawn = 0;
  struct Seat {
    float x, y, z, yaw, walk, idle, rest;  // rest: 0 walking, 1 standing
    float who;         // which model, plus luck after the point
    float sx, sz;      // from the plan to the real station, plus however far a train has carried them
    float slope = 0;   // how fast the floor rises the way they face
  };
  // Somebody a piece asked for by name, in a uniform, rather than somebody the crowd drew. What they
  // carry is the piece's business, so the bags and skateboards of the crowd leave them alone.
  bool by_name(const Seat &s) const { return asked_for[static_cast<size_t>(s.who)]; }
  // Exactly who carried a pizza before their arms knew how: no bag in that hand, and the same dice.
  static bool carries_pizza(float who) {
    const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(who));
    return !(Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) && Crowd::share(dice, 48) <= .06f;
  }
  static bool carries_pizza(const Seat &s) { return s.rest >= CARRYING && s.rest < CARRYING + 1; }
  static bool carries_coffee(float who) {
    const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(who));
    return !(Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) && Crowd::share(dice, 43) <= .20f && Crowd::share(dice, 48) > .06f;  // a pizza takes both hands first
  }
  static bool carries_coffee(const Seat &s) { return s.rest >= COFFEE && s.rest < COFFEE + 1; }
  struct Hold { raylib::Vector3 at; float twist; };  // where a bag goes on a body, and how far that part of it has turned
  std::vector<Seat> sitters;  // whoever has a seat. They stay in it, so they are not part of the crowd
  // Somebody who is not there: a run being walked again. Never in the crowd, so nobody sees them,
  // makes way for them or bumps into them, and no shade under their feet either.
  struct Ghost { Seat seat; raylib::Vector3 color; float alpha; };
  std::vector<Ghost> ghosts;
  Seat you{};       // your own body, seen from where the camera is held
  int you_kind = 0;
  float longer = 0;  // how much longer your steps are than the ones that were filmed
  bool whole = false;  // the camera is not in your hand, so you have a head as well
  long triangles = 0;
  raylib::Vector3 camera{};
  std::set<size_t> hidden;  // riders who are not in the picture yet, because they were in front of you when the crowd arrived

private:
  // Suits go to work. Shorts, bright shirts and white sneakers are here for the day.
  static uint8_t clothes(const std::string &name) {
    if (name.starts_with("Business")) return WORK;
    for (const char *out : {"Female_Adult_02", "Female_Adult_05", "Female_Adult_12", "Female_Adult_17", "Male_Adult_05", "Male_Adult_06", "Male_Adult_08", "Male_Adult_10"})
      if (name == out) return DAY_OUT;
    return EVERYDAY;
  }

  struct Lod { uint32_t first, solid, hair; };
  struct Model {
    int first_point = 0, first_index = 0;
    Lod lod[LODS]{};
    std::vector<raylib::Vector3> head;
    std::vector<Hold> back, hand;  // for every frame of walking and standing
    std::vector<Hold> phone;       // for every frame of standing, if they take one out
    float drop = 0;                // how much lower they are when they sit
  };
  std::vector<Model> models;
  std::vector<std::string> names;
  std::vector<PersonKind> measures;  // every body, where kinds is only the ones a seed can draw
  struct StandIn { size_t body; float share; };
  std::vector<std::vector<StandIn>> stand_ins;  // the other bodies a kind can be seen in
  std::vector<char> asked_for;
  std::vector<float> lows, sizes, sit_lows, sit_sizes, play_lows, play_sizes, pizza_lows, pizza_sizes, punch_lows, punch_sizes, coffee_lows, coffee_sizes, drops, tones, plain;
  int walk_frames = 24, idle_frames = 24, sit_frames = 8, play_frames = 18, pizza_frames = 9, punch_frames = 22, coffee_frames = 9;
  GLuint vao = 0, seats = 0, ghost_seats = 0, motion = 0, photos = 0, blob_vao = 0;
  gpu::Program solid, hair, blob, ghost_program;
  std::vector<uint16_t> bucket;
  std::vector<int> counts, starts;
  std::vector<Seat> near_seats, unmapped;  // where seats go when the driver will not map the buffer
  mutable std::vector<unsigned> dressed;  // programs that already know every body

public:
  CrowdView() : solid("person.vs", "person.fs", "light.glsl"), hair("person.vs", "hair.fs", "light.glsl"), blob("blob.vs", "blob.fs"), ghost_program("person.vs", "ghost.fs", "light.glsl") {
    loading_times::Span timed("people all");
    while (glGetError() != GL_NO_ERROR) {}
    if (const std::string wrong = people_error("resources/people/people.txt"); !wrong.empty()) std::fprintf(stderr, "%s\n", wrong.c_str()), std::exit(2);
    struct Listed { std::string name, stands_for; float share = 0; };
    std::vector<Listed> listed;
    for (std::ifstream in("resources/people/people.txt"); in;) {
      std::string line;
      std::getline(in, line);
      std::istringstream words(line.substr(0, line.find('#')));
      if (Listed one; words >> one.name) words >> one.stands_for >> one.share, listed.push_back(one);
    }
    std::vector<std::filesystem::path> files;
    for (const Listed &one : listed) files.push_back("resources/people/" + one.name + ".person"), names.push_back(one.name), asked_for.push_back(one.stands_for == "nobody");
    std::vector<uint16_t> skin, order;
    struct Moves { int points; std::vector<uint16_t> data; };
    std::vector<Moves> moves;
    int widest = 0;
    for (size_t at = 0; at < files.size(); at++) {
      auto &path = files[at];
      std::ifstream f(path, std::ios::binary);
      auto h = gpu::take<uint32_t>(f, 6);
      auto g = gpu::take<float>(f, 9);
      int points = static_cast<int>(h[1]), frames = static_cast<int>(h[3] + h[4]);
      if (path.stem() == "Delivery_Male_01") you_kind = static_cast<int>(at);
      measures.push_back({g[0], g[1], g[2], clothes(path.stem().string())});
      if (listed[at].stands_for.empty()) kinds.push_back(measures.back());
      lows.insert(lows.end(), &g[3], &g[3] + 3), sizes.insert(sizes.end(), &g[6], &g[6] + 3);
      Model m;
      auto lods = gpu::take<Lod>(f, h[5]);
      std::copy(lods.begin(), lods.end(), m.lod);
      m.head = gpu::take<raylib::Vector3>(f, static_cast<size_t>(frames));
      m.first_point = static_cast<int>(skin.size() / 4), m.first_index = static_cast<int>(order.size());
      auto s = gpu::take<uint16_t>(f, static_cast<size_t>(points) * 4), o = gpu::take<uint16_t>(f, h[2]);
      std::ifstream worn(std::filesystem::path(path).replace_extension(".clothes"), std::ios::binary);
      gpu::take<uint32_t>(worn, 2);
      auto colors = gpu::take<float>(worn, 7);
      tones.insert(tones.end(), colors.begin(), colors.begin() + 3), plain.insert(plain.end(), colors.begin() + 3, colors.end());
      auto wears = gpu::take<uint8_t>(worn, static_cast<size_t>(points));
      for (size_t i = 0; i < wears.size(); i++) s[i * 4 + 3] = static_cast<uint16_t>(wears[i] * 512);
      skin.insert(skin.end(), s.begin(), s.end()), order.insert(order.end(), o.begin(), o.end());
      moves.push_back({points, gpu::take<uint16_t>(f, static_cast<size_t>(points) * static_cast<size_t>(frames) * 4)});
      std::ifstream sat(std::filesystem::path(path).replace_extension(".sitting"), std::ios::binary);
      gpu::take<uint32_t>(sat, 3);
      auto box = gpu::take<float>(sat, 6);
      sit_lows.insert(sit_lows.end(), &box[0], &box[0] + 3), sit_sizes.insert(sit_sizes.end(), &box[3], &box[3] + 3);
      auto heads = gpu::take<raylib::Vector3>(sat, static_cast<size_t>(sit_frames));
      auto more = gpu::take<uint16_t>(sat, static_cast<size_t>(points) * static_cast<size_t>(sit_frames) * 4);
      find_holds(m, moves.back().data, points, static_cast<int>(h[3]), frames, &g[3], &g[6]);
      if (!m.phone.empty()) {
        measures.back().clothes |= HAS_PHONE;
        if (listed[at].stands_for.empty()) kinds.back().clothes |= HAS_PHONE;
      }
      m.drop = m.head[static_cast<size_t>(walk_frames)].y - heads[0].y, drops.push_back(m.drop);
      m.head.insert(m.head.end(), heads.begin(), heads.end()), moves.back().data.insert(moves.back().data.end(), more.begin(), more.end());
      std::ifstream played(std::filesystem::path(path).replace_extension(".playing"), std::ios::binary);
      gpu::take<uint32_t>(played, 3);
      auto play_box = gpu::take<float>(played, 6);
      play_lows.insert(play_lows.end(), &play_box[0], &play_box[0] + 3), play_sizes.insert(play_sizes.end(), &play_box[3], &play_box[3] + 3);
      auto play_heads = gpu::take<raylib::Vector3>(played, static_cast<size_t>(play_frames));
      auto play_more = gpu::take<uint16_t>(played, static_cast<size_t>(points) * static_cast<size_t>(play_frames) * 4);
      m.head.insert(m.head.end(), play_heads.begin(), play_heads.end()), moves.back().data.insert(moves.back().data.end(), play_more.begin(), play_more.end());
      std::ifstream carried(std::filesystem::path(path).replace_extension(".pizza"), std::ios::binary);
      const auto pizza_head = gpu::take<uint32_t>(carried, 3);
      pizza_lows.insert(pizza_lows.end(), &g[3], &g[3] + 3), pizza_sizes.insert(pizza_sizes.end(), &g[6], &g[6] + 3);
      auto pizza_heads = gpu::take<raylib::Vector3>(carried, static_cast<size_t>(pizza_frames));
      // Arms only on disk. Here they go over eight walk frames and standing, which the game already has.
      const auto arm_points = gpu::take<uint16_t>(carried, pizza_head[1]);
      const auto arms = gpu::take<uint16_t>(carried, static_cast<size_t>(pizza_head[1]) * static_cast<size_t>(pizza_frames) * 4);
      m.head.insert(m.head.end(), pizza_heads.begin(), pizza_heads.end());
      for (int f = 0; f < pizza_frames; f++) {
        const size_t source = static_cast<size_t>(f < 8 ? f * 3 : walk_frames) * static_cast<size_t>(points) * 4;
        auto frame = std::vector<uint16_t>(moves.back().data.begin() + static_cast<long>(source), moves.back().data.begin() + static_cast<long>(source + static_cast<size_t>(points) * 4));
        for (size_t k = 0; k < arm_points.size(); k++)
          std::copy_n(arms.begin() + static_cast<long>((static_cast<size_t>(f) * arm_points.size() + k) * 4), 4, frame.begin() + arm_points[k] * 4);
        moves.back().data.insert(moves.back().data.end(), frame.begin(), frame.end());
      }
      std::ifstream swung(std::filesystem::path(path).replace_extension(".punch"), std::ios::binary);
      gpu::take<uint32_t>(swung, 3);
      auto punch_box = gpu::take<float>(swung, 6);
      punch_lows.insert(punch_lows.end(), &punch_box[0], &punch_box[0] + 3), punch_sizes.insert(punch_sizes.end(), &punch_box[3], &punch_box[3] + 3);
      auto punch_heads = gpu::take<raylib::Vector3>(swung, static_cast<size_t>(punch_frames));
      auto punch_more = gpu::take<uint16_t>(swung, static_cast<size_t>(points) * static_cast<size_t>(punch_frames) * 4);
      m.head.insert(m.head.end(), punch_heads.begin(), punch_heads.end()), moves.back().data.insert(moves.back().data.end(), punch_more.begin(), punch_more.end());
      std::ifstream carried_cup(std::filesystem::path(path).replace_extension(".coffee"), std::ios::binary);
      const auto coffee_head = gpu::take<uint32_t>(carried_cup, 3);
      coffee_lows.insert(coffee_lows.end(), &g[3], &g[3] + 3), coffee_sizes.insert(coffee_sizes.end(), &g[6], &g[6] + 3);
      auto coffee_heads = gpu::take<raylib::Vector3>(carried_cup, static_cast<size_t>(coffee_frames));
      const auto cup_points = gpu::take<uint16_t>(carried_cup, coffee_head[1]);
      const auto cup_arm = gpu::take<uint16_t>(carried_cup, static_cast<size_t>(coffee_head[1]) * static_cast<size_t>(coffee_frames) * 4);
      m.head.insert(m.head.end(), coffee_heads.begin(), coffee_heads.end());
      for (int f = 0; f < coffee_frames; f++) {
        const size_t source = static_cast<size_t>(f < 8 ? f * 3 : walk_frames) * static_cast<size_t>(points) * 4;
        auto frame = std::vector<uint16_t>(moves.back().data.begin() + static_cast<long>(source), moves.back().data.begin() + static_cast<long>(source + static_cast<size_t>(points) * 4));
        for (size_t k = 0; k < cup_points.size(); k++) std::copy_n(cup_arm.begin() + static_cast<long>((static_cast<size_t>(f) * cup_points.size() + k) * 4), 4, frame.begin() + cup_points[k] * 4);
        moves.back().data.insert(moves.back().data.end(), frame.begin(), frame.end());
      }
      widest = std::max(widest, points);
      models.push_back(std::move(m));
    }
    loading_times::mark("people files read");
    stand_ins.assign(kinds.size(), {});
    for (size_t at = 0; at < listed.size(); at++) {
      if (listed[at].stands_for.empty() || listed[at].stands_for == "nobody") continue;
      // A kind's place among the kinds, not among all the bodies: the two only agree while
      // every kind happens to be listed before every stand-in.
      size_t kind = 0;
      for (const Listed &one : listed) {
        if (one.name == listed[at].stands_for) break;
        kind += one.stands_for.empty();
      }
      const PersonKind &mine = measures[at], &theirs = kinds[kind];
      if (mine.walk_time != theirs.walk_time || mine.idle_time != theirs.idle_time || mine.stride != theirs.stride || mine.clothes != theirs.clothes) log_error("{} does not move like {}", listed[at].name, listed[at].stands_for);
      stand_ins[kind].push_back({at, listed[at].share});
    }
    int layers = static_cast<int>(models.size()), frames = walk_frames + idle_frames + sit_frames + play_frames + pizza_frames + punch_frames + coffee_frames;
    glGenTextures(1, &motion);
    glBindTexture(GL_TEXTURE_2D_ARRAY, motion);
    glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_RGBA16UI, widest, frames, layers, 0, GL_RGBA_INTEGER, GL_UNSIGNED_SHORT, nullptr);
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_NEAREST), glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    for (int i = 0; i < layers; i++) glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, 0, i, moves[static_cast<size_t>(i)].points, frames, 1, GL_RGBA_INTEGER, GL_UNSIGNED_SHORT, moves[static_cast<size_t>(i)].data.data());
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
    loading_times::mark("people motion uploaded");
    glGenTextures(1, &photos);
    glBindTexture(GL_TEXTURE_2D_ARRAY, photos);
    for (int i = 0; i < layers; i++) {
      gpu::Picture p = gpu::read_picture(files[static_cast<size_t>(i)].replace_extension(".tex").string());
      for (int l = 0; l < p.levels; l++) {
        GLsizei size = static_cast<GLsizei>(p.data[static_cast<size_t>(l)].size());
        int w = std::max(1, p.w >> l), ht = std::max(1, p.h >> l);
        if (i == 0) glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, l, p.format(), w, ht, layers, 0, size * layers, nullptr);
        glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, i, w, ht, 1, p.format(), size, p.data[static_cast<size_t>(l)].data());
      }
      if (i == 0) glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, p.levels - 1);
    }
    gpu::sampling(GL_TEXTURE_2D_ARRAY, true, GL_CLAMP_TO_EDGE);
    glTexParameterf(GL_TEXTURE_2D_ARRAY, 0x84FE, 4.f);

    loading_times::mark("people photos uploaded");
    GLuint b[2];
    glGenVertexArrays(1, &vao), glGenVertexArrays(1, &blob_vao), glGenBuffers(2, b), glGenBuffers(1, &seats), glGenBuffers(1, &ghost_seats);
    glBindVertexArray(vao);
    glBindBuffer(GL_ARRAY_BUFFER, b[0]);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(skin.size() * 2), skin.data(), GL_STATIC_DRAW);
    glEnableVertexAttribArray(0), glVertexAttribPointer(0, 4, GL_UNSIGNED_SHORT, GL_TRUE, 8, nullptr);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]);
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, static_cast<GLsizeiptr>(order.size() * 2), order.data(), GL_STATIC_DRAW);
    for (GLuint a : {1u, 2u, 3u}) glEnableVertexAttribArray(a), glVertexAttribDivisor(a, 1);
    glBindVertexArray(blob_vao);
    for (GLuint a : {1u, 2u, 3u}) glEnableVertexAttribArray(a), glVertexAttribDivisor(a, 1);
    glBindVertexArray(0);
    if (GLenum e = glGetError()) log_error("the crowd did not load cleanly: {:#x}", e);
  }

  // Works out who is on screen and how detailed they need to be, then writes one seat per person, grouped by draw.
  // gone is how far each train is from its stop, seen is one bit for each part of the station in sight.
  void prepare(const Crowd &c, const View &v, float between, float detail, Workers &cores, const std::array<float, 16> &gone, const Zones &seen) {
    const FloorPlan &f = *c.plan;
    struct Really { float x, z, up, turn; };  // from the plan to where somebody really is
    auto really = [&](size_t cell, float x, float z) {
      Really s{f.shift[f.zone[cell]].x, f.shift[f.zone[cell]].z, 0, 0};
      if (int t = f.car[f.zone[cell]]; t >= 0) {
        const Berth::Moved m = f.trains[static_cast<size_t>(t)].carry({x, z}, gone[static_cast<size_t>(t)]);
        s.x += m.at.x - x, s.z += m.at.z - z, s.up = m.up, s.turn = m.turn;
      }
      return s;
    };
    size_t n = static_cast<size_t>(c.count()), groups = static_cast<size_t>(LODS) * models.size();
    int chunk = 1024, chunks = (static_cast<int>(n) + chunk - 1) / chunk + 1;  // the last one is everybody sitting down
    bucket.resize(n + sitters.size());
    counts.assign(groups * static_cast<size_t>(chunks), 0);
    raylib::Vector3 e = v.cam.position; camera = e;
    float fx = v.cam.target.x - e.x, fz = v.cam.target.z - e.z, fl = std::hypot(fx, fz);
    fx /= fl, fz /= fl;
    float wide = std::tan(v.cam.fovy * DEG2RAD * .5f) * v.aspect * 1.06f, close_by = .9f + std::max(0.f, e.y - v.cam.target.y) * 1.6f;
    // Which model and how detailed, or nowhere for out of sight.
    static constexpr uint16_t NOWHERE = 65535;
    auto pick = [&](float x, float z, float luck, size_t at) {
      const float dx = x - e.x, dz = z - e.z, ahead = dx * fx + dz * fz, side = std::fabs(dx * fz - dz * fx);
      if (ahead < -.45f || side > std::max(ahead, 0.f) * wide + close_by) return NOWHERE;
      const float d = std::sqrt(dx * dx + dz * dz) * (.92f + .16f * luck) * detail;
      size_t l = 0;
      while (d > FAR_EDGE[l]) l++;
      return static_cast<uint16_t>(l * models.size() + at);
    };
    cores.each(static_cast<int>(n), chunk, [&](int a, int b) {
      int *mine = &counts[static_cast<size_t>(a / chunk) * groups];
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) {
        size_t cell = static_cast<size_t>(f.cell(c.x[i], c.z[i]));
        if (hidden.contains(i) || !seen[f.zone[cell]]) {
          bucket[i] = NOWHERE;
          continue;
        }
        const Really to = really(cell, c.x[i], c.z[i]);
        bucket[i] = pick(c.x[i] + to.x, c.z[i] + to.z, c.luck[i], body(c.kind[i], Crowd::scramble(c.dice[i] + 977 * (c.place[i] + 1u))));  // friends share dice, so their place among them goes in too
        if (bucket[i] != NOWHERE) mine[bucket[i]]++;
      }
    });
    int *last = &counts[static_cast<size_t>(chunks - 1) * groups];
    for (size_t i = 0; i < sitters.size(); i++) {
      const Seat &s = sitters[i];
      bucket[n + i] = pick(s.x + s.sx, s.z + s.sz, s.who - std::floor(s.who), static_cast<size_t>(s.who));
      if (bucket[n + i] != NOWHERE) last[bucket[n + i]]++;
    }
    starts.assign(groups + 1, 0);
    int run = 0;
    for (size_t g = 0; g < groups; g++) {
      starts[g] = run;
      for (int k = 0; k < chunks; k++) {
        int &m = counts[static_cast<size_t>(k) * groups + g];
        int here = m;
        m = run, run += here;
      }
    }
    starts[groups] = drawn = run;
    glBindBuffer(GL_ARRAY_BUFFER, seats);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(drawn + 1) * static_cast<GLsizeiptr>(sizeof(Seat)), nullptr, GL_STREAM_DRAW);
    Seat *out = static_cast<Seat *>(glMapBufferRange(GL_ARRAY_BUFFER, 0, static_cast<GLsizeiptr>(drawn + 1) * static_cast<GLsizeiptr>(sizeof(Seat)), GL_MAP_WRITE_BIT | GL_MAP_INVALIDATE_BUFFER_BIT | GL_MAP_UNSYNCHRONIZED_BIT));
    const bool mapped = out != nullptr;
    if (!mapped) {  // a driver failure is a slower upload, not a null pointer while drawing people
      static bool said = false;
      if (!said) log_error("the graphics driver would not map the crowd buffer, so seats go up the ordinary way"), said = true;
      unmapped.resize(static_cast<size_t>(drawn) + 1), out = unmapped.data();
    }
    int near_end = starts[4 * models.size()];
    near_seats.resize(static_cast<size_t>(near_end));
    cores.each(static_cast<int>(n), chunk, [&](int a, int b) {
      int *at = &counts[static_cast<size_t>(a / chunk) * groups];
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) {
        if (bucket[i] == NOWHERE) continue;
        float ph = c.phase[i], was = c.last_phase[i];
        if (ph < was - .5f) ph += 1;
        float p = was + (ph - was) * between;
        float turn = std::remainder(c.yaw[i] - c.last_yaw[i], 2 * PI_F), idle = (c.time() + between * Crowd::TICK) / kinds[c.kind[i]].idle_time + c.luck[i] * 7;
        float px = c.last_x[i] + (c.x[i] - c.last_x[i]) * between, pz = c.last_z[i] + (c.z[i] - c.last_z[i]) * between;
        const Really real = really(static_cast<size_t>(f.cell(c.x[i], c.z[i])), px, pz);
        const bool busy = c.who[i] == PHONE && kinds[c.kind[i]].clothes & HAS_PHONE;
        const Footing on = footing(f, px, pz, c.last_yaw[i] + turn * between);
        const float who = static_cast<float>(bucket[i] % models.size()) + c.luck[i] * .99f;
        const bool pizza = carries_pizza(who) && !asked_for[static_cast<size_t>(who)];
        const bool coffee = !pizza && carries_coffee(who) && !asked_for[static_cast<size_t>(who)] && !busy;
        float punch_frame = -1;
        if (c.annoyed[i] > 0) punch_frame = 0;
        else if (c.swing[i] > 0) {
          const float t = c.swing[i] + between * Crowd::TICK;
          const float when[] = {0, Crowd::WINDUP, .40f, Crowd::CONTACT, .53f, .85f, Crowd::SWING_END};  // contact holds for a few pictures, then the arm drops
          int k = 0;
          while (k < 5 && t > when[k + 1]) k++;
          punch_frame = 1 + k + std::clamp((t - when[k]) / (when[k + 1] - when[k]), 0.f, 1.f);
          if (k == 1) punch_frame = 2 + (punch_frame - 2) * (punch_frame - 2);
          if (c.temper[i] == 1) punch_frame = 8 + std::clamp(punch_frame - 1, 0.f, 5.f);
        }
        if (c.anger[i] > 0 && c.swing[i] == 0) punch_frame = 14 + std::fmod(c.phase[i] * 8, 8.f);
        Seat s{px, on.y + real.up, pz, c.last_yaw[i] + turn * between + real.turn,
               punch_frame >= 0 ? (c.swing[i] > 0 ? std::clamp((std::hypot(c.player.x + std::sin(c.player.yaw) * .33f - px, c.player.z + std::cos(c.player.yaw) * .33f - pz) - .20f) / .72f, .35f, 1.25f) : 1.f) : (p - std::floor(p)) * static_cast<float>(walk_frames), punch_frame >= 0 ? punch_frame : pizza || coffee ? c.rest[i] : busy ? eyes_down(idle) : (idle - std::floor(idle)) * static_cast<float>(idle_frames), punch_frame >= 0 ? PUNCH : pizza ? CARRYING : coffee ? COFFEE : busy ? BUSY + c.rest[i] : c.rest[i], static_cast<float>(bucket[i] % models.size()) + c.luck[i] * .99f, real.x, real.z, on.slope};  // the body pick() settled on, where the timing above is still the kind's
        int to = at[bucket[i]]++;
        out[to] = s;
        if (to < near_end) near_seats[static_cast<size_t>(to)] = s;
      }
    });
    for (size_t i = 0; i < sitters.size(); i++) {
      if (bucket[n + i] == NOWHERE) continue;
      const int to = last[bucket[n + i]]++;
      out[to] = sitters[i];
      if (to < near_end) near_seats[static_cast<size_t>(to)] = sitters[i];
    }
    out[drawn] = you;
    if (mapped) glUnmapBuffer(GL_ARRAY_BUFFER);
    else glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(drawn + 1) * static_cast<GLsizeiptr>(sizeof(Seat)), out, GL_STREAM_DRAW);
  }

  void draw(const View &v, const LightGrid &grid) {
    size_t kinds_n = models.size();
    glBindVertexArray(blob_vao);
    seat_attributes(0, false);
    blob.use();
    blob.set("vp", v.vp), blob.set("cam", v.cam.position);
    glEnable(GL_BLEND), glBlendFunc(GL_ZERO, GL_SRC_COLOR), glDepthMask(GL_FALSE);
    glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, starts[4 * kinds_n]);
    seat_attributes(drawn, false);
    glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, 1);
    glDisable(GL_BLEND), glDepthMask(GL_TRUE);

    glBindVertexArray(vao);
    glDisable(GL_CULL_FACE);
    triangles = 0;
    for (const gpu::Program *p : {&solid, &hair}) {
      dress(*p, v, grid);
      p->set("dyed", 1.f);
      GLint smooth = p->at("smooth_moves"), first = p->at("first_point");
      p->set("cut", 0.f), p->set("longer", 0.f);
      for (size_t l = 0; l < LODS; l++) {
        glUniform1i(smooth, l < 2 ? 1 : 0);
        // The lining of a skirt comes through the front of it when they sit, so leave out the inside of clothes. Hair has no inside.
        if (p == &solid && l < 3) glEnable(GL_CULL_FACE);
        else glDisable(GL_CULL_FACE);
        for (size_t k = 0; k < kinds_n; k++) {
          int a = starts[l * kinds_n + k], count = starts[l * kinds_n + k + 1] - a;
          const Lod &d = models[k].lod[l];
          bool far_hair = l > 2;  // too small to see through: draw it with the body
          uint32_t from = d.first, how_many = d.solid + (far_hair ? d.hair : 0);
          if (p == &hair) from = d.first + d.solid, how_many = far_hair ? 0 : d.hair;
          if (count <= 0 || how_many == 0) continue;
          seat_attributes(a, true);
          glUniform1i(first, models[k].first_point);
          glDrawElementsInstancedBaseVertex(GL_TRIANGLES, static_cast<GLsizei>(how_many), GL_UNSIGNED_SHORT, reinterpret_cast<void *>((static_cast<size_t>(models[k].first_index) + from) * 2), count, models[k].first_point);
          triangles += static_cast<long>(how_many / 3) * count;
        }
      }
      if (p == &solid) {  // you, without your head
        p->set("dyed", 2.f);  // your own clothes, the same from your chest and from a station camera
        const Model &m = models[static_cast<size_t>(you_kind)];
        p->set("cut", whole ? 0.f : .06f), p->set("longer", std::max(0.f, longer)), glUniform1i(smooth, 1), glUniform1i(first, m.first_point);
        seat_attributes(drawn, true);
        glDrawElementsInstancedBaseVertex(GL_TRIANGLES, static_cast<GLsizei>(m.lod[0].solid), GL_UNSIGNED_SHORT, reinterpret_cast<void *>((static_cast<size_t>(m.first_index) + m.lod[0].first) * 2), 1, m.first_point);
      }
    }
    glEnable(GL_CULL_FACE);
    glBindVertexArray(0);
  }

  // The runs being walked again, after the station and everybody in it: see-through, so the furthest
  // first, and nothing of theirs is written into how far away things are. depth is the picture of how
  // far the real station is, when there is one to read, so a ghost can melt where it meets a wall.
  void draw_ghosts(const View &v, const LightGrid &grid, GLuint depth, int wide, int tall) {
    if (ghosts.empty()) return;
    auto far = [&](const Ghost &g) { return std::hypot(g.seat.x + g.seat.sx - v.cam.position.x, g.seat.z + g.seat.sz - v.cam.position.z); };
    std::ranges::sort(ghosts, [&](const Ghost &a, const Ghost &b) { return far(a) > far(b); });
    std::vector<Seat> all;
    for (const Ghost &g : ghosts) all.push_back(g.seat);
    glBindVertexArray(vao);
    glBindBuffer(GL_ARRAY_BUFFER, ghost_seats);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(all.size() * sizeof(Seat)), all.data(), GL_STREAM_DRAW);
    dress(ghost_program, v, grid);
    ghost_program.set("dyed", 0.f), ghost_program.set("longer", 0.f);
    gpu::bind(5, GL_TEXTURE_2D, depth);
    ghost_program.set("scene_depth", 5), ghost_program.set("has_depth", depth ? 1 : 0);
    ghost_program.set("picture_size", static_cast<float>(wide), static_cast<float>(tall)), ghost_program.set("near_far", View::NEAR, View::FAR);
    glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA), glDepthMask(GL_FALSE);
    for (size_t i = 0; i < ghosts.size(); i++) {
      const Ghost &g = ghosts[i];
      const Model &m = models[static_cast<size_t>(g.seat.who)];
      const Lod &d = m.lod[far(g) < 10 ? 0 : far(g) < 22 ? 1 : 2];
      glUniform1i(ghost_program.at("smooth_moves"), far(g) < 22 ? 1 : 0), glUniform1i(ghost_program.at("first_point"), m.first_point);
      ghost_program.set("ghost_color", g.color), ghost_program.set("ghost_alpha", g.alpha);
      seat_attributes(static_cast<int>(i), true, ghost_seats);
      glEnable(GL_CULL_FACE);  // the inside of a coat showing through the front of it reads as a mistake, not a ghost
      glDrawElementsInstancedBaseVertex(GL_TRIANGLES, static_cast<GLsizei>(d.solid), GL_UNSIGNED_SHORT, reinterpret_cast<void *>((static_cast<size_t>(m.first_index) + d.first) * 2), 1, m.first_point);
      glDisable(GL_CULL_FACE);
      if (d.hair) glDrawElementsInstancedBaseVertex(GL_TRIANGLES, static_cast<GLsizei>(d.hair), GL_UNSIGNED_SHORT, reinterpret_cast<void *>((static_cast<size_t>(m.first_index) + d.first + d.solid) * 2), 1, m.first_point);
    }
    glDisable(GL_BLEND), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE);
    glBindVertexArray(0);
  }

  // Where somebody's feet are. The plan's stairs are a ramp along the front edges of the steps, so on average a foot is half a step above it.
  struct Footing { float y, slope; };
  static Footing footing(const FloorPlan &f, float x, float z, float yaw) {
    const float dx = std::sin(yaw) * .3f, dz = std::cos(yaw) * .3f;
    auto stepped = [&](float px, float pz) { const size_t c = static_cast<size_t>(f.cell(px, pz)); return f.open[c] && f.steep[c] && !f.belt[c] ? 1.f : 0.f; };
    const float steps = (stepped(x + dx, z + dz) + stepped(x - dx, z - dz)) / 2;
    return {f.height(x, z) + .0875f * steps, steps > 0 ? std::clamp((f.height(x + dx, z + dz) - f.height(x - dx, z - dz)) / .6f, -.6f, .6f) : 0.f};
  }

  // Everybody near enough to see what they are carrying.
  const std::vector<Seat> &close_up() const { return near_seats; }
  float fade_of(const Seat &s) const { if (s.rest >= PUNCH) return 1.f; const float n = std::hypot(s.x + s.sx - camera.x, s.y + 1.2f - camera.y, s.z + s.sz - camera.z); return n < .9f ? std::clamp(.12f + .88f * (n - .45f) / .45f, .12f, 1.f) : 1.f; }
  // Where a bag goes on this body right now, before it is turned to face the way they do: on the back, or in one hand.
  Hold hold(const Seat &s, bool in_hand) const {
    const Model &m = models[static_cast<size_t>(s.who)];
    const std::vector<Hold> &all = in_hand ? m.hand : m.back;
    const float r = s.rest < BUSY ? s.rest : in_hand ? s.rest - BUSY : 1.f;
    auto at = [&](int first, int n, float frame) {
      const int a = static_cast<int>(frame) % n, b = (a + 1) % n;
      return mix(all[static_cast<size_t>(first + a)], all[static_cast<size_t>(first + b)], frame - std::floor(frame));
    };
    const Hold h = mix(at(0, walk_frames, s.walk), at(walk_frames, idle_frames, s.idle), r * r * (3 - 2 * r));
    const float k = .95f + .1f * (s.who - std::floor(s.who));
    return {{h.at.x * k, h.at.y * k + s.slope * h.at.z * std::clamp((1 - h.at.y) / .8f, 0.f, 1.f), h.at.z * k}, h.twist};
  }

  static constexpr float PHONE_UP = 1.1f;  // how high the hand is when there is a phone in it
  // The part of standing with a phone where it is out, back and forth.
  static float eyes_down(float t) { return 6 + 14 * (1 - std::fabs(1 - 2 * (t - std::floor(t)))); }

  // Where their phone is, while they are looking at it.
  std::optional<Hold> phone(const Seat &s) const {
    const std::vector<Hold> &all = models[static_cast<size_t>(s.who)].phone;
    if (all.empty() || s.rest == SITTING || s.rest < .7f || s.rest >= PLAYING) return {};
    const float down = s.rest == SITTING_WITH_PHONE ? models[static_cast<size_t>(s.who)].drop : 0.f;
    const size_t a = static_cast<size_t>(s.idle) % all.size();
    Hold h = mix(all[a], all[(a + 1) % all.size()], s.idle - std::floor(s.idle));
    const float k = .95f + .1f * (s.who - std::floor(s.who));
    const bool out = h.at.y > PHONE_UP;
    h.at = {h.at.x * k, (h.at.y - down) * k, h.at.z * k};
    return out ? std::optional(h) : std::nullopt;
  }

  // Heads that need blurring, nearest first.
  template <typename Fn> void heads(const View &v, float limit, Fn &&found) const {
    raylib::Vector3 e = v.cam.position;
    auto one = [&](const Seat &s) {
      float dx = s.x + s.sx - e.x, dz = s.z + s.sz - e.z, d = std::hypot(dx, dz);
      if (d > limit) return;
      if ((std::sin(s.yaw) * -dx + std::cos(s.yaw) * -dz) < -.66f * d) return;  // the back of a head has no face
      float luck = s.who - std::floor(s.who);
      const float frame = s.rest >= PUNCH ? static_cast<float>(walk_frames + idle_frames + sit_frames + play_frames + pizza_frames) + s.idle : s.rest >= COFFEE ? static_cast<float>(walk_frames + idle_frames + sit_frames + play_frames + pizza_frames + punch_frames) + (s.idle > .5f ? coffee_frames - 1 : s.walk / 3) : s.rest >= CARRYING ? static_cast<float>(walk_frames + idle_frames + sit_frames + play_frames) + (s.idle > .5f ? 8 : s.walk / 3) : s.rest >= PLAYING ? static_cast<float>(walk_frames + idle_frames + sit_frames) + (s.rest - PLAYING) * 2 + s.idle
                          : s.rest == SITTING ? static_cast<float>(walk_frames + idle_frames) + s.idle : s.rest > .5f ? static_cast<float>(walk_frames) + s.idle : s.walk;
      const auto &heads = models[static_cast<size_t>(s.who)].head;
      const auto &h = heads[static_cast<size_t>(frame) % heads.size()];
      float y = h.y + .066f - (s.rest == SITTING_WITH_PHONE ? models[static_cast<size_t>(s.who)].drop : 0.f), f = h.z + .035f, si = std::sin(s.yaw), co = std::cos(s.yaw), k = .95f + .1f * luck;
      found(raylib::Vector3{s.x + s.sx + (h.x * co + f * si) * k, s.y + y * k, s.z + s.sz + (f * co - h.x * si) * k}, fade_of(s));
    };
    for (const Seat &s : near_seats) one(s);
    for (const Ghost &g : ghosts) one(g.seat);  // a ghost has no face either
  }

private:
  static Hold mix(const Hold &a, const Hold &b, float t) { return {{a.at.x + (b.at.x - a.at.x) * t, a.at.y + (b.at.y - a.at.y) * t, a.at.z + (b.at.z - a.at.z) * t}, a.twist + (b.twist - a.twist) * t}; }

  // Follows a few points of the body through every frame, so that a bag moves with whoever has it.
  static void find_holds(Model &m, const std::vector<uint16_t> &moves, int points, int walking, int frames, const float *low, const float *size) {
    auto at = [&](int frame, int i) {
      const uint16_t *q = &moves[static_cast<size_t>(frame * points + i) * 4];
      return raylib::Vector3{low[0] + static_cast<float>(q[0]) / 65535 * size[0], low[1] + static_cast<float>(q[1]) / 65535 * size[1], low[2] + static_cast<float>(q[2]) / 65535 * size[2]};
    };
    auto best = [&](auto &&cost) {
      int pick = 0;
      float least = 1e9f;
      for (int i = 0; i < points; i++)
        if (const float c = cost(at(0, i)); c < least) least = c, pick = i;
      return pick;
    };
    auto back = [&](float x) { return best([=](raylib::Vector3 p) { return p.y > 1.14f && p.y < 1.30f ? p.z + 3 * std::fabs(p.x - x) : 1e9f; }); };
    const int l = back(.10f), r = back(-.10f), hands[] = {best([](raylib::Vector3 p) { return p.y > .62f && p.y < .92f ? -p.x : 1e9f; }), best([](raylib::Vector3 p) { return p.y > .62f && p.y < .92f ? p.x : 1e9f; })};
    // the hand that stays down when they stop to look at a phone
    float highest[2]{};
    for (int f = 0; f < frames; f++)
      for (int k = 0; k < 2; k++) highest[k] = std::max(highest[k], at(f, hands[k]).y);
    const int k = highest[0] <= highest[1] ? 0 : 1;
    for (int f = 0; f < frames; f++) {
      const raylib::Vector3 a = at(f, l), b = at(f, r), h = at(f, hands[k]);
      m.back.push_back({{(a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2}, std::atan2(b.z - a.z, a.x - b.x)});
      m.hand.push_back({{h.x + (k ? .03f : -.03f), h.y, h.z}, 0});
    }
    // The other hand may come up and stay up, with a phone in it. A hand is whatever stays close to the same knuckle all the way through a step.
    auto close = [&](int f, int i, int j) { const raylib::Vector3 a = at(f, i), b = at(f, j); return std::hypot(a.x - b.x, a.y - b.y, a.z - b.z) < .09f; };
    std::vector<int> palm;
    for (int i = 0; i < points; i++)
      if (close(0, i, hands[1 - k]) && close(walking / 2, i, hands[1 - k])) palm.push_back(i);
    float lowest = 9;
    for (int f = walking; f < frames; f++) {
      raylib::Vector3 c{0, 0, 0};
      for (int i : palm) { const raylib::Vector3 p = at(f, i); c = {c.x + p.x, c.y + p.y, c.z + p.z}; }
      const float n = static_cast<float>(palm.size());
      m.phone.push_back({{c.x / n, c.y / n, c.z / n}, 0});
      if (f - walking >= 6 && f - walking <= 20) lowest = std::min(lowest, c.y / n);  // while eyes_down() has them looking at it
    }
    if (lowest < PHONE_UP) m.phone.clear();
  }

  // Everything a body needs to be drawn, whoever is drawing it.
  void dress(const gpu::Program &p, const View &v, const LightGrid &grid) const {
    const size_t kinds_n = models.size();
    p.use();
    p.set("vp", v.vp), p.set("cam", v.cam.position);
    gpu::bind(0, GL_TEXTURE_2D_ARRAY, photos), gpu::bind(1, GL_TEXTURE_2D_ARRAY, motion);
    p.set("photos", 0), p.set("motion", 1);
    grid.apply(p, 2);
    if (std::ranges::find(dressed, p.shader.id) != dressed.end()) return;  // the bodies never change, and eight lists of them a picture was real work for the driver
    dressed.push_back(p.shader.id);
    glUniform3fv(p.at("low"), static_cast<GLsizei>(kinds_n), lows.data()), glUniform3fv(p.at("size"), static_cast<GLsizei>(kinds_n), sizes.data());
    glUniform3fv(p.at("sit_low"), static_cast<GLsizei>(kinds_n), sit_lows.data()), glUniform3fv(p.at("sit_size"), static_cast<GLsizei>(kinds_n), sit_sizes.data());
    glUniform3fv(p.at("pizza_low"), static_cast<GLsizei>(kinds_n), pizza_lows.data()), glUniform3fv(p.at("pizza_size"), static_cast<GLsizei>(kinds_n), pizza_sizes.data());
    glUniform3fv(p.at("punch_low"), static_cast<GLsizei>(kinds_n), punch_lows.data()), glUniform3fv(p.at("punch_size"), static_cast<GLsizei>(kinds_n), punch_sizes.data());
    glUniform3fv(p.at("coffee_low"), static_cast<GLsizei>(kinds_n), coffee_lows.data()), glUniform3fv(p.at("coffee_size"), static_cast<GLsizei>(kinds_n), coffee_sizes.data());
    glUniform3fv(p.at("play_low"), static_cast<GLsizei>(kinds_n), play_lows.data()), glUniform3fv(p.at("play_size"), static_cast<GLsizei>(kinds_n), play_sizes.data());
    glUniform3fv(p.at("tones"), static_cast<GLsizei>(kinds_n), tones.data()), glUniform1fv(p.at("drop"), static_cast<GLsizei>(kinds_n), drops.data()), glUniform4fv(p.at("plain"), static_cast<GLsizei>(kinds_n), plain.data());
    p.set("clips", static_cast<float>(walk_frames), static_cast<float>(idle_frames), static_cast<float>(sit_frames));
    glUniform4f(p.at("more_clips"), static_cast<float>(play_frames), static_cast<float>(pizza_frames), static_cast<float>(punch_frames), static_cast<float>(coffee_frames));
  }

  void seat_attributes(int from, bool both, GLuint buffer = 0) const {
    glBindBuffer(GL_ARRAY_BUFFER, buffer ? buffer : seats);
    size_t o = static_cast<size_t>(from) * sizeof(Seat);
    glVertexAttribPointer(1, 4, GL_FLOAT, GL_FALSE, sizeof(Seat), reinterpret_cast<void *>(o));
    if (both) glVertexAttribPointer(2, 4, GL_FLOAT, GL_FALSE, sizeof(Seat), reinterpret_cast<void *>(o + 16));
    glVertexAttribPointer(3, 3, GL_FLOAT, GL_FALSE, sizeof(Seat), reinterpret_cast<void *>(o + 32));
  }
};
