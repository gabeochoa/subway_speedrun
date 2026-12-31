#pragma once
// Loading the game's own packed files straight onto the graphics card. raylib has no path for 3D textures, texture
// arrays or whole-number textures, which the crowd needs, so this talks to OpenGL directly.
#define GL_SILENCE_DEPRECATION
#ifdef _WIN32
#include "gl_windows.h"
#else
#include <OpenGL/gl3.h>
#endif

#include <cstdint>
#include <optional>
#include <cstdio>
#include <format>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "loading_times.h"
#include "ah.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"
#include "src/logging.h"

namespace gpu {

// A count from a header is only believed if the file really holds that many bytes. Anything
// else comes back empty with the stream failed, rather than allocating whatever a corrupt
// count asked for and reading past the end.
inline uint64_t left_in(std::ifstream &f) {
  if (!f) return 0;
  const std::streampos here = f.tellg();
  f.seekg(0, std::ios::end);
  const std::streampos end = f.tellg();
  f.seekg(here);
  return end > here ? static_cast<uint64_t>(end - here) : 0;
}
template <typename T> std::vector<T> take(std::ifstream &f, size_t n) {
  if (n > left_in(f) / sizeof(T)) return f.setstate(std::ios::failbit), std::vector<T>{};
  std::vector<T> v(n);
  f.read(reinterpret_cast<char *>(v.data()), static_cast<std::streamsize>(n * sizeof(T)));
  return f ? v : std::vector<T>{};
}

struct Picture {
  uint32_t kind = 0;
  int w = 0, h = 0, levels = 0;
  std::vector<std::vector<uint8_t>> data;
  GLenum format() const {
    static constexpr GLenum FORMAT[] = {0x8C4C, 0x8C4D, 0x8C4F, GL_COMPRESSED_RG_RGTC2};  // sRGB DXT1, with holes, DXT5, two-channel
    return FORMAT[kind];
  }
  int block() const { return kind < 2 ? 8 : 16; }
};

inline Picture read_picture(const std::string &path) {
  loading_times::Span timed("picture file " + path);
  std::ifstream f(path, std::ios::binary);
  Picture p;
  if (!f) return log_error("missing picture {}", path), p;
  auto h = take<uint32_t>(f, 5);
  if (h.size() < 5 || h[0] != 827868500u || h[1] >= 4 || !h[2] || !h[3] || h[2] > 16384 || h[3] > 16384 || !h[4] || h[4] > 16) return log_error("damaged picture {}", path), Picture{};
  p.kind = h[1], p.w = static_cast<int>(h[2]), p.h = static_cast<int>(h[3]), p.levels = static_cast<int>(h[4]);
  uint64_t wanted = 0;
  for (int l = 0; l < p.levels; l++) wanted += static_cast<uint64_t>((std::max(1, p.w >> l) + 3) / 4) * static_cast<uint64_t>((std::max(1, p.h >> l) + 3) / 4) * static_cast<uint64_t>(p.block());
  if (wanted > left_in(f)) return log_error("damaged picture {}, shorter than its header", path), Picture{};
  for (int l = 0; l < p.levels; l++) {
    int w = std::max(1, p.w >> l), ht = std::max(1, p.h >> l);
    p.data.push_back(take<uint8_t>(f, static_cast<size_t>((w + 3) / 4) * static_cast<size_t>((ht + 3) / 4) * static_cast<size_t>(p.block())));
  }
  return p;
}

inline void sampling(GLenum target, bool mips, GLint wrap) {
  glTexParameteri(target, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
  glTexParameteri(target, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
  glTexParameteri(target, GL_TEXTURE_WRAP_S, wrap), glTexParameteri(target, GL_TEXTURE_WRAP_T, wrap);
}

// A compressed picture going up in rows of blocks. One station texture can be several
// megabytes, and sending it between two pictures of a moving train is a visible hitch.
struct Upload {
  GLuint texture = 0;
  int level = 0, row = 0;  // row is in blocks, the way the compressed format counts
  bool some(const Picture &p, size_t bytes = 512 * 1024) {
    if (p.data.empty()) return true;
    if (!texture) {
      glGenTextures(1, &texture);
      glBindTexture(GL_TEXTURE_2D, texture);
      for (int l = 0; l < p.levels; l++)
        glCompressedTexImage2D(GL_TEXTURE_2D, l, p.format(), std::max(1, p.w >> l), std::max(1, p.h >> l), 0, static_cast<GLsizei>(p.data[static_cast<size_t>(l)].size()), nullptr);
      glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, p.levels - 1);
      sampling(GL_TEXTURE_2D, true, GL_REPEAT);
      glTexParameterf(GL_TEXTURE_2D, 0x84FE, 8.f);
    }
    glBindTexture(GL_TEXTURE_2D, texture);
    size_t sent = 0;
    while (level < p.levels && sent < bytes) {
      const int w = std::max(1, p.w >> level), h = std::max(1, p.h >> level), blocks = (w + 3) / 4, rows = (h + 3) / 4;
      const size_t a_row = static_cast<size_t>(blocks) * static_cast<size_t>(p.block());
      const int take = static_cast<int>(std::min<size_t>(static_cast<size_t>(rows - row), std::max<size_t>(1, (bytes - sent) / a_row)));
      const int y = row * 4, tall = std::min(h - y, take * 4);
      glCompressedTexSubImage2D(GL_TEXTURE_2D, level, 0, y, w, tall, p.format(), static_cast<GLsizei>(a_row * static_cast<size_t>(take)), p.data[static_cast<size_t>(level)].data() + a_row * static_cast<size_t>(row));
      sent += a_row * static_cast<size_t>(take), row += take;
      if (row >= rows) level++, row = 0;
    }
    return level >= p.levels;
  }
};

inline GLuint upload(const Picture &p, float sharp = 8) {
  loading_times::Span timed("picture upload");
  GLuint t = 0;
  if (p.data.empty()) return 0;
  glGenTextures(1, &t);
  glBindTexture(GL_TEXTURE_2D, t);
  for (int l = 0; l < p.levels; l++)
    glCompressedTexImage2D(GL_TEXTURE_2D, l, p.format(), std::max(1, p.w >> l), std::max(1, p.h >> l), 0, static_cast<GLsizei>(p.data[static_cast<size_t>(l)].size()), p.data[static_cast<size_t>(l)].data());
  glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, p.levels - 1);
  sampling(GL_TEXTURE_2D, true, GL_REPEAT);
  glTexParameterf(GL_TEXTURE_2D, 0x84FE, sharp);  // sharper at glancing angles
  return t;
}

// Six packed pictures as the faces of a cube, in OpenGL's order: east, west, up, down,
// south, north. A mirror can then be the place itself instead of a drawing of one.
inline GLuint upload_cube(const std::vector<Picture> &faces) {
  if (faces.size() != 6 || std::ranges::any_of(faces, [](const Picture &p) { return p.data.empty(); })) return 0;
  GLuint t = 0;
  glGenTextures(1, &t);
  glBindTexture(GL_TEXTURE_CUBE_MAP, t);
  for (int face = 0; face < 6; face++) {
    const Picture &p = faces[static_cast<size_t>(face)];
    for (int l = 0; l < p.levels; l++)
      glCompressedTexImage2D(GL_TEXTURE_CUBE_MAP_POSITIVE_X + static_cast<GLenum>(face), l, p.format(), std::max(1, p.w >> l), std::max(1, p.h >> l), 0, static_cast<GLsizei>(p.data[static_cast<size_t>(l)].size()), p.data[static_cast<size_t>(l)].data());
  }
  glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_MAX_LEVEL, faces[0].levels - 1);
  sampling(GL_TEXTURE_CUBE_MAP, true, GL_CLAMP_TO_EDGE);
  glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_R, GL_CLAMP_TO_EDGE);
  glEnable(GL_TEXTURE_CUBE_MAP_SEAMLESS);
  return t;
}

inline std::string text(const std::string &path) {
  std::ifstream f(path);
  std::stringstream s;
  s << f.rdbuf();
  return s.str();
}

struct Program {
  afterhours::graphics::ShaderType shader{};
  Program() = default;
  // with: a word the shader can look for, when there are two kinds of it.
  Program(const std::string &vs, const std::string &fs, const std::string &shared = "", const std::string &with = "") {
    loading_times::Span timed("shader " + vs + " " + fs + " " + with);
    std::string dir = "resources/shaders/", both = (with.empty() ? "" : "#define " + with + " 1\n") + (shared.empty() ? "" : text(dir + shared));
    shader = afterhours::graphics::load_shader_from_memory_named(fs, ("#version 330\n" + both + text(dir + vs)).c_str(), ("#version 330\n#define DOTS\n" + both + text(dir + fs)).c_str());
  }
  // A shader built out of pieces of other shaders, over the same full-picture corners.
  static Program over_the_picture(const std::string &name, const std::string &source) {
    loading_times::Span timed("shader over " + name);
    Program p;
    p.shader = afterhours::graphics::load_shader_from_memory_named(name, ("#version 330\n" + text("resources/shaders/screen.vs")).c_str(), ("#version 330\n" + source).c_str());
    return p;
  }
  void use() const { glUseProgram(shader.id); }
  GLint at(const char *n) const {  // asking the driver for a name takes longer than telling it the number, so it is asked once
    for (const auto &[name, where] : known)
      if (name == n) return where;
    return known.emplace_back(n, glGetUniformLocation(shader.id, n)).second;
  }
  void set(const char *n, int v) const { glUniform1i(at(n), v); }
  void set(const char *n, float v) const { glUniform1f(at(n), v); }
  void set(const char *n, float a, float b) const { glUniform2f(at(n), a, b); }
  void set(const char *n, float a, float b, float c) const { glUniform3f(at(n), a, b, c); }
  void set(const char *n, const raylib::Vector3 &v) const { glUniform3f(at(n), v.x, v.y, v.z); }
  void set(const char *n, const raylib::Matrix &m) const {
    float f[16] = {m.m0, m.m1, m.m2, m.m3, m.m4, m.m5, m.m6, m.m7, m.m8, m.m9, m.m10, m.m11, m.m12, m.m13, m.m14, m.m15};
    glUniformMatrix4fv(at(n), 1, GL_FALSE, f);
  }

private:
  mutable std::vector<std::pair<const char *, GLint>> known;
};

inline void bind(int unit, GLenum target, GLuint t) {
  glActiveTexture(GL_TEXTURE0 + static_cast<GLenum>(unit));
  glBindTexture(target, t);
}

// A picture we can draw into, with several samples per dot when asked for.
struct Target {
  int w = 0, h = 0;
  GLuint draw = 0, read = 0, color = 0, depth = 0, ms_color = 0, ms_depth = 0;
  Target() = default;
  Target(int width, int height, int samples, bool with_depth, GLenum format = GL_RGBA16F) : w(width), h(height) {
    glGenFramebuffers(1, &read);
    glBindFramebuffer(GL_FRAMEBUFFER, read);
    color = image(format, GL_RGBA, GL_COLOR_ATTACHMENT0, GL_LINEAR);
    if (with_depth) depth = image(GL_DEPTH_COMPONENT32F, GL_DEPTH_COMPONENT, GL_DEPTH_ATTACHMENT, GL_NEAREST);
    draw = read;
    if (samples > 1) {
      glGenFramebuffers(1, &draw);
      glBindFramebuffer(GL_FRAMEBUFFER, draw);
      ms_color = buffer(samples, format, GL_COLOR_ATTACHMENT0);
      if (with_depth) ms_depth = buffer(samples, GL_DEPTH_COMPONENT32F, GL_DEPTH_ATTACHMENT);
    }
    if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) log_error("render target {}x{} is incomplete", w, h);
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
  }
  void drop() {
    if (draw != read) glDeleteFramebuffers(1, &draw);
    glDeleteFramebuffers(1, &read), glDeleteTextures(1, &color), glDeleteTextures(1, &depth), glDeleteRenderbuffers(1, &ms_color), glDeleteRenderbuffers(1, &ms_depth);
    *this = {};
  }
  void begin() const {
    glBindFramebuffer(GL_FRAMEBUFFER, draw);
    glViewport(0, 0, w, h);
  }
  void resolve() const {
    if (draw == read) return;
    glBindFramebuffer(GL_READ_FRAMEBUFFER, draw), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, read);
    glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_NEAREST);
    if (depth) glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_DEPTH_BUFFER_BIT, GL_NEAREST);
  }

private:
  GLuint image(GLenum format, GLenum layout, GLenum slot, GLint filter) const {
    GLuint t;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    glTexImage2D(GL_TEXTURE_2D, 0, static_cast<GLint>(format), w, h, 0, layout, GL_FLOAT, nullptr);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, filter), glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, filter);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE), glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glFramebufferTexture2D(GL_FRAMEBUFFER, slot, GL_TEXTURE_2D, t, 0);
    return t;
  }
  GLuint buffer(int samples, GLenum format, GLenum slot) const {
    GLuint b;
    glGenRenderbuffers(1, &b);
    glBindRenderbuffer(GL_RENDERBUFFER, b);
    glRenderbufferStorageMultisample(GL_RENDERBUFFER, samples, format, w, h);
    glFramebufferRenderbuffer(GL_FRAMEBUFFER, slot, GL_RENDERBUFFER, b);
    return b;
  }
};

}  // namespace gpu

struct View {
  static constexpr float NEAR = .05f, FAR = 160;
  raylib::Camera3D cam{};
  raylib::Matrix vp{};
  float aspect = 16.f / 9.f;
  void aim() { vp = afterhours::matrix_multiply(afterhours::matrix_look_at(cam.position, cam.target, cam.up), afterhours::matrix_perspective(cam.fovy * DEG2RAD, aspect, NEAR, FAR)); }
};

// How far from the middle of the picture the lens puts something that would be this far out without it.
inline float lens_bent(float r, float bend1, float bend2, float zoom) {
  float s = r;
  for (int k = 0; k < 8; k++) s -= (s * (1 + bend1 * s * s + bend2 * s * s * s * s) * zoom - r) / ((1 + 3 * bend1 * s * s + 5 * bend2 * s * s * s * s) * zoom);
  return s;
}
// Where a place lands in the picture, lens and all, and nothing if it is behind the camera.
inline std::optional<raylib::Vector2> on_picture(const raylib::Matrix &m, float aspect, raylib::Vector3 q, float w, float h, float least, bool lens, float bend1 = .30f, float bend2 = .10f, float zoom = .74f, float *across_out = nullptr) {
  const float across = m.m3 * q.x + m.m7 * q.y + m.m11 * q.z + m.m15;
  if (across_out) *across_out = across;
  if (across < least) return {};
  float x = (m.m0 * q.x + m.m4 * q.y + m.m8 * q.z + m.m12) / across * .5f * aspect, y = (m.m1 * q.x + m.m5 * q.y + m.m9 * q.z + m.m13) / across * .5f;
  if (lens) {
    const float r = std::hypot(x, y), k = r > 1e-5f ? lens_bent(r, bend1, bend2, zoom) / r : 1 / zoom;
    x *= k, y *= k;
  }
  return raylib::Vector2{(x / aspect + .5f) * w, (.5f - y) * h};
}
