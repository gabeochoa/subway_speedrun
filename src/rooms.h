#pragma once
// Rooms are a few pieces drawn many times. Each piece carries its own baked light.
#include "gpu.h"
#include <cmath>
#include <map>

struct Placed {
  float x, y, z, turn;
  float r = 1, g = 1, b = 1, pick = 0;
};

struct Surface { float rough, shine, glow, bump, metal; };

// Where walking people get their light: a small grid of points, repeated with the room.
struct LightGrid {
  GLuint axis[3] = {};
  float x[3], y[3], z[3];
  bool repeats = false;
  void apply(const gpu::Program &p, int unit) const {
    p.set("grid_x", x[0], x[1], x[2]), p.set("grid_y", y[0], y[1], y[2]), p.set("grid_z", z[0], z[1], z[2]);
    const char *NAME[] = {"light_x", "light_y", "light_z"};
    for (int i = 0; i < 3; i++) gpu::bind(unit + i, GL_TEXTURE_3D, axis[i]), p.set(NAME[i], unit + i);
  }
};

struct Piece {
  struct Part { GLsizei count; size_t first; Surface look; GLuint color, bumps; std::string name; };
  GLuint vao = 0, light = 0;
  std::vector<Part> parts;
  std::vector<Placed> placed, shown;
  LightGrid grid;
  float reach = 6;  // rough radius, for skipping pieces behind us
  uint32_t zones = ~0u;  // the parts of the station this piece belongs to
  int shine = 0;
};

struct Lamp { float x, d, half_w, half_l; };
struct Shine {  // what a glossy surface sees: one bay of lamps, repeated
  float bay_x = 1000, bay_d = 4.5f, ceiling = 2.66f, level = 0;
  float x0 = -3.36f, x1 = 3.6f, z0 = -1000, z1 = 1000;
  raylib::Vector3 floor{.085f, .08f, .075f}, wall{.42f, .40f, .34f}, roof{.34f, .32f, .27f}, lamp{14, 13.3f, 12};
  std::vector<Lamp> lamps;
};

class Rooms {
  std::map<std::string, GLuint> pictures;
  gpu::Program program;
  GLuint instances = 0, blank = 0;

  GLuint picture(const std::string &n) {
    auto [it, fresh] = pictures.try_emplace(n, 0);
    if (fresh) it->second = gpu::upload(gpu::read_picture("resources/tex/" + n + ".tex"));
    return it->second;
  }

  static Surface look(const std::string &m) {
    if (m.starts_with("wall_")) return {.28f, .045f, 0, .75f, 0};
    if (m == "floor") return {.42f, .040f, 0, .9f, 0};
    if (m == "hall_floor") return {.30f, .045f, 0, .5f, 0};
    if (m == "hall_wall") return {.16f, .05f, 0, .7f, 0};
    if (m == "enamel" || m == "band") return {.22f, .05f, 0, m == "band" ? 0.f : .6f, 0};
    if (m == "hall_ceiling") return {.55f, .04f, 0, .8f, .25f};
    if (m == "brushed" || m == "steel") return {.35f, .06f, 0, m == "steel" ? .5f : 0.f, .7f};
    if (m == "train") return {.24f, .06f, 1.5f, .8f, .85f};
    if (m == "lamp") return {1, 0, 9.f, 0, 0};
    if (m == "ads") return {.12f, .04f, 2.2f, 0, 0};
    if (m == "green") return {.38f, .045f, 0, .6f, 0};
    if (m.starts_with("sign")) return {.95f, .006f, m == "signs" ? .55f : .22f, 0, 0};
    if (m.starts_with("poster")) return {.12f, .04f, 0, 0, 0};
    if (m == "strip") return {.5f, .03f, 0, .8f, 0};
    if (m == "car_steel") return {.30f, .06f, 0, .65f, .52f};
    if (m == "car_door") return {.24f, .06f, 0, 0, .55f};
    if (m == "car_wall") return {.34f, .042f, 0, .35f, 0};
    if (m == "car_floor") return {.36f, .042f, 0, 0, 0};
    if (m == "car_seat") return {.22f, .05f, 0, 0, 0};
    if (m == "car_ads") return {.30f, .04f, .06f, 0, 0};
    if (m == "car_sign") return {.25f, .04f, .30f, 0, 0};
    if (m == "car_ceiling") return {.50f, .035f, 0, 0, 0};
    if (m == "car_roof") return {.60f, .04f, 0, 0, .20f};
    if (m == "car_dark") return {.55f, .03f, 0, 0, .25f};
    if (m == "names" || m == "map") return {.3f, .04f, 0, 0, 0};
    if (m == "go" || m == "night") return {.4f, .03f, m == "go" ? 1.6f : .5f, 0, 0};
    return {.75f, .02f, 0, .8f, 0};
  }

  static void point_attributes() {
    glEnableVertexAttribArray(0), glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 28, nullptr);
    glEnableVertexAttribArray(1), glVertexAttribPointer(1, 4, GL_BYTE, GL_TRUE, 28, reinterpret_cast<void *>(12));
    glEnableVertexAttribArray(2), glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 28, reinterpret_cast<void *>(16));
    glEnableVertexAttribArray(3), glVertexAttribPointer(3, 2, GL_UNSIGNED_SHORT, GL_TRUE, 28, reinterpret_cast<void *>(24));
  }

  Piece::Part part(const std::string &name, GLsizei count, size_t first) {
    Surface s = look(name);
    GLuint bumps = 0;
    if (s.bump > 0) bumps = picture(name == "wall_flatiron" || name == "wall_slope" ? "wall_band_n" : name == "wall_old" ? "wall_tile_n" : name + "_n");
    if (!bumps) s.bump = 0, bumps = blank;
    return {count, first, s, name == "lamp" ? blank : picture(name), bumps, name};
  }

public:
  std::map<std::string, Piece> pieces;
  std::vector<Shine> shines{1};

  Rooms() : program("room.vs", "room.fs", "light.glsl") {
    glGenBuffers(1, &instances), glGenTextures(1, &blank);
    uint8_t dot[4] = {128, 128, 255, 255};
    glBindTexture(GL_TEXTURE_2D, blank);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, dot);
    gpu::sampling(GL_TEXTURE_2D, false, GL_REPEAT);
  }

  Piece &load(const std::string &name) {
    std::ifstream f("resources/rooms/" + name + ".room", std::ios::binary);
    if (!f) log_error("missing room {}", name);
    Piece p;
    auto h = gpu::take<uint32_t>(f, 4);
    auto g = gpu::take<float>(f, 6);
    auto n = gpu::take<uint32_t>(f, 3);
    int w = static_cast<int>(h[2]), ht = static_cast<int>(h[3]);
    auto lit = gpu::take<uint32_t>(f, static_cast<size_t>(w) * static_cast<size_t>(ht));
    glGenTextures(1, &p.light);
    glBindTexture(GL_TEXTURE_2D, p.light);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB9_E5, w, ht, 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, lit.data());
    gpu::sampling(GL_TEXTURE_2D, false, GL_CLAMP_TO_EDGE);
    if (n[0]) {
      for (int k = 0; k < 3; k++) {
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[0] = g[static_cast<size_t>(k * 2)];
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[1] = g[static_cast<size_t>(k * 2 + 1)];
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[2] = static_cast<float>(n[static_cast<size_t>(k)]);
      }
      p.grid.repeats = name.starts_with("hall");
      glGenTextures(3, p.grid.axis);
      for (GLuint t : p.grid.axis) {
        auto v = gpu::take<uint32_t>(f, static_cast<size_t>(n[0] * n[1] * n[2] * 2));
        glBindTexture(GL_TEXTURE_3D, t);
        glTexImage3D(GL_TEXTURE_3D, 0, GL_RGB9_E5, static_cast<int>(n[0]), static_cast<int>(n[2] * 2), static_cast<int>(n[1]), 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, v.data());
        gpu::sampling(GL_TEXTURE_3D, false, GL_CLAMP_TO_EDGE);
        GLint wrap = p.grid.repeats ? GL_REPEAT : GL_CLAMP_TO_EDGE;
        glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_S, wrap), glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_R, wrap);
      }
    }
    std::vector<uint8_t> points;
    std::vector<uint32_t> order;
    for (uint32_t i = 0; i < h[1]; i++) {
      char nm[33]{};
      f.read(nm, 32);
      auto c = gpu::take<uint32_t>(f, 2);
      auto v = gpu::take<uint8_t>(f, static_cast<size_t>(c[0]) * 28);
      auto t = gpu::take<uint32_t>(f, c[1]);
      uint32_t base = static_cast<uint32_t>(points.size() / 28);
      p.parts.push_back(part(nm, static_cast<GLsizei>(c[1]), order.size() * 4));
      points.insert(points.end(), v.begin(), v.end());
      for (uint32_t k : t) order.push_back(k + base);
    }
    finish(p, points, order);
    return pieces[name] = std::move(p);
  }

  // Hanging sign boards. They use the light grid, like people do, because they can hang anywhere.
  Piece &make_boards() {
    struct Point { float x, y, z; int8_t n[4]; float u, v; uint16_t l[2]; };
    std::vector<Point> pts;
    std::vector<uint32_t> order;
    auto face = [&](raylib::Vector3 a, raylib::Vector3 u, raylib::Vector3 v, raylib::Vector3 n, bool print) {
      uint32_t b = static_cast<uint32_t>(pts.size());
      for (int i = 0; i < 4; i++) {
        float s = i == 1 || i == 2 ? 1.f : 0.f, t = i > 1 ? 1.f : 0.f;
        pts.push_back({a.x + u.x * s + v.x * t, a.y + u.y * s + v.y * t, a.z + u.z * s + v.z * t, {static_cast<int8_t>(n.x * 127), static_cast<int8_t>(n.y * 127), static_cast<int8_t>(n.z * 127), 0}, print ? s : .5f, (print ? 1 - t : .015f) / 16, {0, 0}});
      }
      for (uint32_t k : {0u, 1u, 2u, 0u, 2u, 3u}) order.push_back(b + k);
    };
    float w = 2.46f, h = .5f, d = .10f;
    face({-w / 2, 0, d / 2}, {w, 0, 0}, {0, h, 0}, {0, 0, 1}, true);
    face({w / 2, 0, -d / 2}, {-w, 0, 0}, {0, h, 0}, {0, 0, -1}, true);
    face({-w / 2, 0, -d / 2}, {w, 0, 0}, {0, 0, d}, {0, -1, 0}, false);
    face({w / 2, 0, d / 2}, {0, 0, -d}, {0, h, 0}, {1, 0, 0}, false);
    face({-w / 2, 0, -d / 2}, {0, 0, d}, {0, h, 0}, {-1, 0, 0}, false);
    for (float x : {-.85f, .85f})
      for (float s : {1.f, -1.f}) face({x - .012f * s, h, .012f * s}, {.024f * s, 0, 0}, {0, .9f, 0}, {0, 0, s}, false), face({x + .012f * s, h, .012f * s}, {0, 0, -.024f * s}, {0, .9f, 0}, {s, 0, 0}, false);
    Piece p;
    p.parts.push_back(part("signs", static_cast<GLsizei>(order.size()), 0));
    std::vector<uint8_t> raw(pts.size() * sizeof(Point));
    std::memcpy(raw.data(), pts.data(), raw.size());
    finish(p, raw, order);
    p.reach = 1.5f;
    return pieces["boards"] = std::move(p);
  }

  void draw(const View &v, const LightGrid &grid, uint32_t seen) {
    program.use();
    program.set("vp", v.vp), program.set("cam", v.cam.position);
    program.set("color", 0), program.set("bumps", 1), program.set("baked", 2);
    grid.apply(program, 3);
    raylib::Vector3 f = {v.cam.target.x - v.cam.position.x, 0, v.cam.target.z - v.cam.position.z};
    float fl = std::hypot(f.x, f.z);
    int polish = -1;
    for (auto &[name, p] : pieces) {
      p.shown.clear();
      if (!(p.zones & seen)) continue;
      for (const Placed &q : p.placed) {
        float dx = q.x - v.cam.position.x, dz = q.z - v.cam.position.z, ahead = (dx * f.x + dz * f.z) / fl, side = std::fabs(dx * f.z - dz * f.x) / fl;
        if (p.placed.size() == 1 || (ahead > -p.reach && side < std::max(ahead, 0.f) * 1.6f + p.reach * 1.9f)) p.shown.push_back(q);
      }
      if (p.shown.empty()) continue;
      if (p.shine != polish) set_shine(shines[static_cast<size_t>(polish = p.shine)]);
      glBindVertexArray(p.vao);
      glBindBuffer(GL_ARRAY_BUFFER, instances);
      glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(p.shown.size() * sizeof(Placed)), p.shown.data(), GL_STREAM_DRAW);
      for (GLuint a : {4u, 5u}) glEnableVertexAttribArray(a), glVertexAttribPointer(a, 4, GL_FLOAT, GL_FALSE, sizeof(Placed), reinterpret_cast<void *>(static_cast<size_t>(a - 4) * 16)), glVertexAttribDivisor(a, 1);
      gpu::bind(2, GL_TEXTURE_2D, p.light ? p.light : blank);
      program.set("use_grid", p.light ? 0 : 1);
      for (const auto &q : p.parts) {
        gpu::bind(0, GL_TEXTURE_2D, q.color), gpu::bind(1, GL_TEXTURE_2D, q.bumps);
        glUniform4f(program.at("look"), q.look.rough, q.look.shine, q.look.glow, q.look.bump);
        program.set("metal", q.look.metal);
        program.set("sheet", q.name == "car_sign" ? .25f : 1.f, q.name == "car_sign" ? .25f : q.name == "signs" ? 1 / 16.f : 0.f);
        program.set("tinted", q.name == "band" ? 1.f : q.name == "enamel" ? .22f : 0.f);
        program.set("is_lamp", q.name == "lamp" ? 1 : 0);
        glDrawElementsInstanced(GL_TRIANGLES, q.count, GL_UNSIGNED_INT, reinterpret_cast<void *>(q.first), static_cast<GLsizei>(p.shown.size()));
      }
    }
    glBindVertexArray(0);
  }

private:
  void set_shine(const Shine &s) const {
    program.set("bay", s.bay_x, s.bay_d), program.set("ceiling", s.ceiling), program.set("level", s.level);
    glUniform4f(program.at("walls"), s.x0, s.x1, s.z0, s.z1);
    program.set("floor_c", s.floor), program.set("wall_c", s.wall), program.set("roof_c", s.roof), program.set("lamp_c", s.lamp);
    program.set("lamp_count", static_cast<int>(s.lamps.size()));
    if (!s.lamps.empty()) glUniform4fv(program.at("lamps"), static_cast<GLsizei>(s.lamps.size()), &s.lamps[0].x);
  }

  void finish(Piece &p, const std::vector<uint8_t> &points, const std::vector<uint32_t> &order) {
    GLuint b[2];
    glGenVertexArrays(1, &p.vao), glGenBuffers(2, b);
    glBindVertexArray(p.vao);
    glBindBuffer(GL_ARRAY_BUFFER, b[0]);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(points.size()), points.data(), GL_STATIC_DRAW);
    point_attributes();
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]);
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, static_cast<GLsizeiptr>(order.size() * 4), order.data(), GL_STATIC_DRAW);
    glBindVertexArray(0);
  }
};
