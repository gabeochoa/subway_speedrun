#pragma once
// Turns the drawn station into video from a camera on your chest.
#include "crowd_view.h"
#include "gpu.h"

// A train on the move: its track, how much of the track it covers, and how far it went since the last picture.
struct Rolling { float x, z, turn, bend, from, to, floor, went, half; };

class Footage {
  static constexpr int MAX_FACES = 1024;
  gpu::Program blur{"screen.vs", "blur.fs"}, film{"screen.vs", "footage.fs", "lens.glsl"}, face{"face.vs", "face.fs", "lens.glsl"}, plain{"screen.vs", "plain.fs", "lens.glsl"};
  gpu::Target soft[2];
  GLuint nothing = 0, face_vao = 0, face_buffer = 0;
  std::vector<Face> faces;
  std::map<std::string, gpu::Program> more;
  std::map<std::string, std::string> sources;  // what each look says, read once
  gpu::Target spare, meter[2]{gpu::Target(1, 1, 1, false, GL_RGBA16F), gpu::Target(1, 1, 1, false, GL_RGBA16F)};
  gpu::Program measure{"screen.vs", "meter.fs"};
  float measured = 0;
  bool as_phone = false;

public:
  gpu::Target scene, out;
  bool on = true;
  float exposure = 1;  // for eyes that need a moment
  std::vector<Rolling> rolling;
  struct Look {
    std::string name;
    float amount = 0, more = 0;  // what the shader is told, beyond the picture itself
    Look(const char *called) : name(called) {}
    Look(std::string called, float a = 0, float b = 0) : name(std::move(called)), amount(a), more(b) {}
  };
  std::vector<Look> looks;  // shaders the finished picture goes through before anything is written on it, for this one picture
  CrowdView::Seat you_before{};
  float bend1 = .30f, bend2 = .10f, zoom = .74f, shutter = .55f;
  bool phone = false;  // for this one picture: as a phone films it, and not a camera with a wide round lens
  bool cut = true;     // nothing in this picture carries on from the last one

  Footage(int w, int h, float scale, int samples)
      : soft{gpu::Target(w / 4, h / 4, 1, false, GL_R11F_G11F_B10F), gpu::Target(w / 4, h / 4, 1, false, GL_R11F_G11F_B10F)},
        scene(static_cast<int>(static_cast<float>(w) * scale), static_cast<int>(static_cast<float>(h) * scale), samples, true, GL_R11F_G11F_B10F), out(w, h, 1, false, GL_RGBA8) {
    glGenVertexArrays(1, &nothing), glGenVertexArrays(1, &face_vao), glGenBuffers(1, &face_buffer);
    glBindVertexArray(face_vao);
    glBindBuffer(GL_ARRAY_BUFFER, face_buffer);
    glEnableVertexAttribArray(0), glVertexAttribPointer(0, 4, GL_FLOAT, GL_FALSE, sizeof(Face), nullptr), glVertexAttribDivisor(0, 1), glEnableVertexAttribArray(1), glVertexAttribPointer(1, 1, GL_FLOAT, GL_FALSE, sizeof(Face), reinterpret_cast<void *>(16)), glVertexAttribDivisor(1, 1);
    glBindVertexArray(0);
  }

  // How fine the station is drawn before it becomes the picture, changed while you play.
  void sharp(float scale, int samples) {
    const int w = static_cast<int>(static_cast<float>(out.w) * scale), h = static_cast<int>(static_cast<float>(out.h) * scale);
    if (w == scene.w && h == scene.h) return;
    scene.drop(), scene = gpu::Target(w, h, samples, true, GL_R11F_G11F_B10F), cut = true;
  }

  void warm() { if (!more.contains("phone")) more["phone"] = gpu::Program("screen.vs", "phone.fs"); }
  // The driver compiles the blur and film pipelines the first time they draw, which can take
  // most of a second on a busy machine. A throwaway picture while the plan is being read
  // keeps that out of the first picture anybody sees.
  void warm_picture(const CrowdView &crowd) {
    View v;
    v.aspect = static_cast<float>(out.w) / static_cast<float>(out.h);
    v.cam.position = {0, 1.6f, 0}, v.cam.target = {0, 1.6f, -1}, v.cam.up = {0, 1, 0}, v.cam.fovy = 72, v.aim();
    // The chains either station can ask for, warm hall or cold platform, so a hand-over
    // or the other station never meets a program for the first time.
    for (auto chain : {std::vector<Look>{{"dark_ceilings"}, {"hall_white_balance_warm"}}, {{"dark_ceilings"}, {"hall_white_balance_cold"}},
                       {{"dark_ceilings"}, {"hall_white_balance_warm"}, {"ts_corridor_haze"}, {"ts_dark_floors"}},
                       {{"dark_ceilings"}, {"hall_white_balance_cold"}, {"ts_corridor_haze"}, {"ts_dark_floors"}}})
      looks = chain, make_looks(v);
    scene.begin();
    glClearColor(0, 0, 0, 1), glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    develop(v, v.vp, crowd, 0);
    glFinish();
    looks.clear(), cut = true;
  }
  bool only_make = false;
  // Make the programs for the looks this scene will use, without drawing them. The driver
  // compiles a program when it is first drawn with, and on a busy machine that was most of
  // a second inside the first picture; asking early lets it work while the station loads.
  void make_looks(const View &v) {
    only_make = true;
    const std::vector<Look> chain = std::exchange(looks, {});
    for (size_t i = 0; i < chain.size();) {
      size_t j = i;
      while (j < chain.size() && one_dot(chain[j].name)) j++;
      if (j - i > 1) together(chain, i, j, v, 0), i = j;
      else look(chain[i++], v, 0);
    }
    only_make = false;
  }
  void develop(const View &v, const raylib::Matrix &before, const CrowdView &crowd, float time) {
    const bool was_phone = std::exchange(as_phone, std::exchange(phone, false) && on);
    if (as_phone) bend1 = .02f, bend2 = 0, zoom = .83f;  // a phone straightens its lines, and stretches whoever stands at the edge
    else if (was_phone) bend1 = .30f, bend2 = .10f, zoom = .74f;
    { loading_times::Span timed("film resolve"); scene.resolve(); }
    glDisable(GL_DEPTH_TEST), glDepthMask(GL_FALSE), glDisable(GL_CULL_FACE);
    glBindVertexArray(nothing);
    if (on) { loading_times::Span timed("film blur");
      blur.use(), blur.set("picture", 0);
      const float w = static_cast<float>(soft[0].w), h = static_cast<float>(soft[0].h);
      auto pass = [&](gpu::Target &to, GLuint from, float x, float y, float cut) {
        to.begin();
        gpu::bind(0, GL_TEXTURE_2D, from);
        blur.set("dir", x, y), blur.set("cut", cut);
        glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
      };
      pass(soft[1], scene.color, .25f / w, .25f / h, 1.1f), pass(soft[0], soft[1].color, 1.36f / w, 0, 0), pass(soft[1], soft[0].color, 0, 1.36f / h, 0);
    }
    if (as_phone) read_the_light(time);
    auto main_timed = std::make_optional<loading_times::Span>("film main");
    out.begin();
    const gpu::Program &p = on ? film : plain;
    p.use(), common(p, v, time);
    p.set("back", afterhours::matrix_invert(v.vp)), p.set("before", before), p.set("shutter", shutter);
    if (on) things_that_move(p, crowd.you);
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
    you_before = crowd.you;
    main_timed.reset();
    { loading_times::Span timed("film faces"); if (on) blur_faces(v, crowd, time); }
    auto looks_timed = std::make_optional<loading_times::Span>("film looks");
    const std::vector<Look> chain = std::exchange(looks, {});
    for (size_t i = 0; i < chain.size();) {  // neighbours that each read only the dot they write share one go over the picture
      size_t j = i;
      while (j < chain.size() && one_dot(chain[j].name)) j++;
      if (j - i > 1) together(chain, i, j, v, time), i = j;
      else look(chain[i++], v, time);
    }
    if (as_phone) look("phone", v, time);
    looks_timed.reset();
    cut = false;
    glBindVertexArray(0);
    glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE);
    glActiveTexture(GL_TEXTURE0);
  }

private:
  // A phone sets its exposure by what it sees, and takes a moment over it: darker at once, brighter slowly.
  void read_the_light(float time) {
    const float took = cut ? 9.f : std::clamp(time - measured, 0.f, .1f);
    measured = time;
    if (took <= 0) return;
    meter[1].begin(), measure.use();
    gpu::bind(0, GL_TEXTURE_2D, scene.color), gpu::bind(1, GL_TEXTURE_2D, meter[0].color);
    measure.set("picture", 0), measure.set("last", 1), measure.set("took", took), measure.set("lens", bend1, bend2, zoom);
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
    std::swap(meter[0], meter[1]);
  }

  const std::string &source(const std::string &name) {
    auto [it, fresh] = sources.try_emplace(name);
    if (fresh) it->second = gpu::text("resources/shaders/" + name + ".fs");
    return it->second;
  }
  bool one_dot(const std::string &name) { return source(name).contains("// one dot:"); }

  // Several looks in one pass. Each still says exactly what its own file says: the pass hands one look's dot to the next,
  // rounded the way the picture between them used to round it, so the finished picture does not change. A look that looks
  // at its neighbours never joins in, because it needs the whole picture before it to be finished first.
  void together(const std::vector<Look> &chain, size_t from, size_t to, const View &v, float time) {
    std::string key;
    for (size_t i = from; i < to; i++) key += chain[i].name + "+";
    auto [it, fresh] = more.try_emplace(key);
    if (fresh) {
      std::string body = "in vec2 uv; uniform sampler2D picture, depth; uniform vec3 lens, eye; uniform mat4 back; uniform float aspect, time; uniform vec2 size; uniform vec2 amounts[16]; out vec4 result; vec4 stage_result; vec2 amount;\n";
      for (size_t i = from; i < to; i++) {
        std::string one = source(chain[i].name);
        one = one.substr(one.find('\n') + 1);  // its own declarations, which the shared pass already made
        const std::string n = std::to_string(i - from);
        auto swap = [&](const std::string &a, const std::string &b) { for (size_t at = 0; (at = one.find(a, at)) != std::string::npos; at += b.size()) one.replace(at, a.size(), b); };
        swap("texture(picture, uv).rgb", "dot_in"), swap("at(uv)", "dot_in"), swap("void main()", "void stage_" + n + "(vec3 dot_in)");
        for (const char *helper : {"dice", "smooth_noise", "cloud", "world", "at", "bend"}) body += "#define " + std::string(helper) + " " + helper + "_" + n + "\n";
        body += "#define result stage_result\n" + one + "#undef result\n";
        for (const char *helper : {"dice", "smooth_noise", "cloud", "world", "at", "bend"}) body += "#undef " + std::string(helper) + "\n";
      }
      body += "void main() { vec3 c = texture(picture, uv).rgb;\n";
      for (size_t i = from; i < to; i++) body += "amount = amounts[" + std::to_string(i - from) + "]; stage_" + std::to_string(i - from) + "(c); c = floor(clamp(stage_result.rgb, 0.0, 1.0) * 255.0 + .5) / 255.0;\n";
      it->second = gpu::Program::over_the_picture(key, body + "result = vec4(c, 1); }\n");
    }
    if (only_make) return;
    if (!spare.w) spare = gpu::Target(out.w, out.h, 1, false, GL_RGBA8);
    spare.begin();
    glBindVertexArray(nothing);
    const gpu::Program &p = it->second;
    p.use(), gpu::bind(0, GL_TEXTURE_2D, out.color), gpu::bind(2, GL_TEXTURE_2D, scene.depth);
    p.set("picture", 0), p.set("depth", 2), on ? p.set("lens", bend1, bend2, zoom) : p.set("lens", 0.f, 0.f, 1.f), p.set("back", afterhours::matrix_invert(v.vp)), p.set("eye", v.cam.position), p.set("aspect", v.aspect), p.set("time", time), p.set("size", static_cast<float>(out.w), static_cast<float>(out.h));
    std::vector<float> amounts;
    for (size_t i = from; i < to; i++) amounts.push_back(chain[i].amount), amounts.push_back(chain[i].more);
    glUniform2fv(p.at("amounts"), static_cast<GLsizei>(to - from), amounts.data());
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
    std::swap(out, spare), out.begin();
  }

  // One more go over the picture. The shader is resources/shaders/NAME.fs. It gets uv, picture, aspect, time and size, and says what each dot is.
  void look(const Look &one, const View &v, float time) {
    const std::string &name = one.name;
    auto [it, fresh] = more.try_emplace(name);
    if (fresh) it->second = gpu::Program("screen.vs", name + ".fs");
    if (only_make) return;
    if (!spare.w) spare = gpu::Target(out.w, out.h, 1, false, GL_RGBA8);
    spare.begin();
    glBindVertexArray(nothing);
    const gpu::Program &p = it->second;
    p.use(), gpu::bind(0, GL_TEXTURE_2D, out.color), gpu::bind(2, GL_TEXTURE_2D, scene.depth);
    p.set("picture", 0), p.set("depth", 2), on ? p.set("lens", bend1, bend2, zoom) : p.set("lens", 0.f, 0.f, 1.f), p.set("back", afterhours::matrix_invert(v.vp)), p.set("eye", v.cam.position), p.set("aspect", v.aspect), p.set("time", time), p.set("size", static_cast<float>(out.w), static_cast<float>(out.h)), p.set("amount", one.amount, one.more);
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
    std::swap(out, spare), out.begin();
  }

  // Whatever goes along with a train, or with you, was somewhere else in the last picture.
  void things_that_move(const gpu::Program &p, const CrowdView::Seat &you) const {
    std::vector<float> track, body, half;
    const size_t n = std::min<size_t>(rolling.size(), 4);
    for (size_t i = 0; i < n; i++) {
      const Rolling &r = rolling[i];
      track.insert(track.end(), {r.x, r.z, r.turn, r.bend}), body.insert(body.end(), {r.from, r.to, r.floor, r.went}), half.push_back(r.half);
    }
    p.set("trains", static_cast<int>(n));
    if (n) glUniform4fv(p.at("track"), static_cast<GLsizei>(n), track.data()), glUniform4fv(p.at("body"), static_cast<GLsizei>(n), body.data()), glUniform1fv(p.at("wide"), static_cast<GLsizei>(n), half.data());
    const float turned = you_before.yaw - you.yaw;
    glUniform4f(p.at("me"), you.x + you.sx, you.z + you.sz, you.y, 0), glUniform4f(p.at("me_before"), you_before.x + you_before.sx, you_before.z + you_before.sz, std::sin(turned), std::cos(turned));
  }

  void common(const gpu::Program &p, const View &v, float time) const {
    p.set("exposure", exposure), p.set("phone", as_phone), p.set("light", 3), gpu::bind(3, GL_TEXTURE_2D, meter[0].color);
    gpu::bind(0, GL_TEXTURE_2D, scene.color), gpu::bind(1, GL_TEXTURE_2D, soft[1].color), gpu::bind(2, GL_TEXTURE_2D, scene.depth);
    p.set("picture", 0), p.set("glare", 1), p.set("depth", 2), p.set("aspect", v.aspect), p.set("time", time), p.set("lens", bend1, bend2, zoom);
  }

  float bent(float r) const { return lens_bent(r, bend1, bend2, zoom); }

  // Finds where each head lands on the bent picture and covers it with one small square, so a thousand faces cost
  // no more than the dots they cover.
  void blur_faces(const View &v, const CrowdView &crowd, float time) {
    faces.clear();
    const raylib::Matrix &m = v.vp;
    float tall = std::tan(v.cam.fovy * DEG2RAD * .5f);
    crowd.heads(v, 24.f, [&](raylib::Vector3 q, float fade) {
      float w = m.m3 * q.x + m.m7 * q.y + m.m11 * q.z + m.m15;
      if (w < .03f || faces.size() >= MAX_FACES) return;
      const float x = (m.m0 * q.x + m.m4 * q.y + m.m8 * q.z + m.m12) / w * .5f * v.aspect, y = (m.m1 * q.x + m.m5 * q.y + m.m9 * q.z + m.m13) / w * .5f, r = std::hypot(x, y), k = r > 1e-5f ? bent(r) / r : 1 / zoom;
      // From one side of the head to the other, as an angle, so that somebody right beside you is covered too.
      const float angle = std::atan(r * 2 * tall), wide = std::asin(std::min(.9f, .118f / (w / std::cos(angle)))), half = (bent(std::tan(std::min(angle + wide, 1.45f)) / tall / 2) - bent(std::tan(angle - wide) / tall / 2)) / 2;
      faces.push_back({x * k / v.aspect + .5f, y * k + .5f, std::max(half, .0065f), w, fade});
    });
    if (faces.empty()) return;
    std::sort(faces.begin(), faces.end(), [](const Face &a, const Face &b) { return a.z > b.z; });
    face.use(), common(face, v, time), face.set("near_far", View::NEAR, View::FAR);
    glBindVertexArray(face_vao);
    glBindBuffer(GL_ARRAY_BUFFER, face_buffer);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(faces.size() * sizeof(Face)), faces.data(), GL_STREAM_DRAW);
    glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, static_cast<GLsizei>(faces.size()));
  }
};
