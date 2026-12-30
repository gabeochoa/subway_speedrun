#pragma once
// Soft little things in the air, and marks on the floor: snow, steam, sparks, a line to follow. They are drawn once and forgotten.
#include "gpu.h"

class Sprites {
  struct Corner { raylib::Vector3 at; float u, v, r, g, b, a, shape; };
  gpu::Program program{"sprite.vs", "sprite.fs"};
  GLuint vao = 0, buffer = 0;
  std::vector<Corner> corners;
  raylib::Vector3 across{1, 0, 0}, up{0, 1, 0};

public:
  enum Shape { SOFT, DISC, PUFF, FLAKE, SQUARE, DROP, RING };
  struct Color { float r = 1, g = 1, b = 1, a = 1, glow = 0; };  // in the light of the station, where a lamp is about 9. glow: 0 covers what is behind it, 1 only adds to it

  Sprites() {
    glGenVertexArrays(1, &vao), glGenBuffers(1, &buffer);
    glBindVertexArray(vao);
    glBindBuffer(GL_ARRAY_BUFFER, buffer);
    for (auto [slot, n, from] : {std::array{0, 3, 0}, {1, 2, 12}, {2, 4, 20}, {3, 1, 36}}) glEnableVertexAttribArray(static_cast<GLuint>(slot)), glVertexAttribPointer(static_cast<GLuint>(slot), n, GL_FLOAT, GL_FALSE, sizeof(Corner), reinterpret_cast<void *>(static_cast<size_t>(from)));
    glBindVertexArray(0);
  }
  void clear() { corners.clear(); }
  void face(const View &v) {
    const raylib::Vector3 ahead = afterhours::vector3_normalize({v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y, v.cam.target.z - v.cam.position.z});
    across = afterhours::vector3_normalize({-ahead.z, 0, ahead.x});
    up = {across.y * ahead.z - across.z * ahead.y, across.z * ahead.x - across.x * ahead.z, across.x * ahead.y - across.y * ahead.x};
  }
  void quad(const std::array<raylib::Vector3, 4> &p, const Color &c, Shape shape = SQUARE) {
    for (int i : {0, 1, 2, 0, 2, 3}) corners.push_back({p[static_cast<size_t>(i)], i == 1 || i == 2 ? 1.f : -1.f, i > 1 ? 1.f : -1.f, c.r * c.a, c.g * c.a, c.b * c.a, c.a * (1 - c.glow), static_cast<float>(shape)});
  }
  // Always looks at you. tall is how much higher than wide it is.
  void add(raylib::Vector3 p, float half, const Color &c, Shape shape = SOFT, float tall = 1, float turn = 0) {
    const float co = std::cos(turn) * half, si = std::sin(turn) * half;
    auto corner = [&](float x, float y) {
      const float a = x * co - y * tall * si, b = x * si + y * tall * co;
      return raylib::Vector3{p.x + across.x * a + up.x * b, p.y + across.y * a + up.y * b, p.z + across.z * a + up.z * b};
    };
    quad({corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)}, c, shape);
  }
  void draw(const View &v) {
    if (corners.empty()) return;
    program.use(), program.set("vp", v.vp), program.set("cam", v.cam.position);
    glBindVertexArray(vao);
    glBindBuffer(GL_ARRAY_BUFFER, buffer);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(corners.size() * sizeof(Corner)), corners.data(), GL_STREAM_DRAW);
    glEnable(GL_BLEND), glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA), glDepthMask(GL_FALSE), glDisable(GL_CULL_FACE);
    glDrawArrays(GL_TRIANGLES, 0, static_cast<GLsizei>(corners.size()));
    glDisable(GL_BLEND), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE);
    glBindVertexArray(0);
    corners.clear();
  }
};
