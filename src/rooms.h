#pragma once
// Rooms are a few pieces drawn many times. Each piece carries its own baked light.
#include "floor_plan.h"
#include "gpu.h"
#include "src/plugins/frustum.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <map>
#include <set>

struct Placed {
  float x, y, z, turn;
  float r = 1, g = 1, b = 1, pick = 0;
  float sx = 0, floor = 0, sz = 0, own = 0;  // for things lit like people: from the plan to here, the floor they stand on, and which zone that is in, counting from 1
  float lean_x = 0, lean_z = 0;  // how fast it climbs, for whatever stands on a slope
  float fade = 1, spare = 0;  // a carried thing takes its person's fade
};

struct Surface { float rough, shine, glow, bump, metal, dirt = 0, printed = 0; };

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
  enum Layer { SOLID, HOLES, DECALS, GLASS };  // in the order they are drawn
  struct Lump { size_t first; GLsizei count; raylib::Vector3 middle; float round; };  // some of a part, close together, and the ball it fits in
  struct Part {  // Fulton Center slate is the floor itself, not a stain on one. As a decal it wrote no depth, so people below drew through it
    GLsizei count; size_t first; Surface look; GLuint color, bumps; std::string name;
    // What the shader has to know about it, worked out once.
    Layer layer = name == "glass" ? GLASS : name.starts_with("decal_") || (name.starts_with("wet_") && name != "wet_fs_slate") ? DECALS : name.starts_with("frame_") ? HOLES : SOLID;
    bool lamp = name == "lamp", yellow = name == "tactile", water = name.starts_with("wet_"), wall = name.contains("wall"), ceil = name == "ceiling_mezz" || name == "pipe_paint" || name == "ts_ceiling" || name == "ts_ceiling_old" || name == "ts_ceiling_new" || name == "ts_40_ceiling" || name == "ts_white" || name == "ts_rivets_cream" || name == "ts_cream" || name == "ts_gray" || name == "ts_dark_ceiling" || name == "ts_shuttle_ceiling", chrome = name.starts_with("steel_pan_");
    int mezz = name == "ts_42_floor" ? 3 : name == "ts_bway_floor" ? 5 : name == "ts_40_floor" ? 4 : name == "ts_lower_floor" ? 2 : name == "floor_mezz" || name == "floor_edge" || name == "floor_tile" || name == "floor_bway" || name == "ts_passage_floor" || name == "ts_floor" || name == "ts_hall_floor" || name == "ts_shuttle_floor" || (name.starts_with("fs_") && name.ends_with("floor")) ? 1 : 0;  // 2 is a long tube row, whose lamp glow runs long and soft
    float tinted = name == "band" || name == "cloth" ? 1.f : name == "enamel" ? .22f : 0.f;
    float rows = name == "car_sign" || name == "car_led" ? 18.f : name == "screens" ? 32.f : 1.f, next = name == "signs" ? 1 / 16.f : name == "screens" ? -1 / rows : rows > 1 ? 1 / rows : 0.f;
    std::vector<Lump> lumps;  // a hall is one piece, and most of it is behind you
    GLuint signed_color = 0; float signed_glow = -1;  // what blanking the signs put away, kept on the part itself: a cache by address outlives the station and hands a new part a deleted picture
  };
  GLuint vao = 0, copies = 0, light = 0, hue = 0;  // light: how bright. hue: what color, for the ones that keep it apart
  float brightest = 0;
  std::vector<Part> parts;
  std::vector<Placed> placed, shown, sent;  // everywhere it stands, the ones in sight, and the ones the graphics card has in copies
  LightGrid grid;
  raylib::Vector3 middle{0, 0, 0};
  float round = 0, reach = 0;  // it fits in a ball this big, round its middle. reach: or this big, if somebody says so
  Zones zones = Zones{}.set();  // the parts of the station this piece belongs to
  int shine = 0;
  bool spins = false;  // a wheel, turned round its axle by lean.x
};

// What is in the picture: inside its four sides, and bigger than a dot.
struct Sight {
  static constexpr float DOT = .0012f;
  raylib::Vector3 eye;
  afterhours::Frustum frustum;  // only its four side planes: near and far would drop things drawn today
  explicit Sight(const View &v) : eye(v.cam.position), frustum(afterhours::make_frustum(v.vp)) {}
  bool has(const Piece &p, const Placed &q) const {
    raylib::Vector3 m = p.middle;
    float big = std::max(p.round, p.reach);
    if (p.spins) big += std::sqrt(m.x * m.x + m.y * m.y + m.z * m.z), m = {0, 0, 0};  // wherever it has turned to
    return has(q, m, big);
  }
  bool has(const Placed &q, raylib::Vector3 m, float big) const {
    if (m.x != 0 || m.z != 0) {
      const float s = std::sin(q.turn), c = std::cos(q.turn);
      m = {c * m.x + s * m.z, m.y, c * m.z - s * m.x}, m.y += q.lean_x * m.x + q.lean_z * m.z;
    }
    m = {m.x + q.x, m.y + q.y, m.z + q.z};
    for (int i = 0; i < 4; i++)
      if (frustum.planes[i].distance(m.x, m.y, m.z) < -big) return false;
    const float x = m.x - eye.x, y = m.y - eye.y, z = m.z - eye.z;
    return big * big > DOT * DOT * (x * x + y * y + z * z);
  }
};

struct Lamp { float x, d, half_w, half_l; };
struct Shine {  // what a glossy surface sees: one bay of lamps, repeated
  float bay_x = 1000, bay_d = 4.5f, ceiling = 2.66f, level = 0;
  float x0 = -3.36f, x1 = 3.6f, z0 = -1000, z1 = 1000;
  raylib::Vector3 floor{.085f, .08f, .075f}, wall{.42f, .40f, .34f}, roof{.34f, .32f, .27f}, lamp{14, 13.3f, 12};
  std::vector<Lamp> lamps;
  float turn = 0, lean_x = 0, lean_z = 0;  // which way the bays run, and how the floor under them climbs
  float inner = 0;  // for a subway car, seen in its own frame: half the width inside, where the lamps are closer
};

class Rooms {
  std::map<std::string, GLuint> pictures;
  GLuint blank = 0, cube = 0;
  std::array<GLuint, 8> bound{};  // which picture is where
  // A number in the shader. Looking one up and sending it again is most of the work of drawing something small, so it is only sent when it is another one.
  struct Dial {
    GLint at;
    std::array<float, 4> now{};
    bool fresh = true;
    bool turned(std::array<float, 4> to) { return (fresh || to != now) && (now = to, fresh = false, true); }
  };
  struct Brush {
    gpu::Program program;
    Dial look{program.at("look")}, metal{program.at("metal")}, dirt{program.at("dirt")}, yellow{program.at("yellow")}, sheet{program.at("sheet")}, tinted{program.at("tinted")}, is_lamp{program.at("is_lamp")}, see_through{program.at("see_through")}, water{program.at("water")}, chrome{program.at("chrome")}, mezz{program.at("mezz")}, wall{program.at("wall")}, ceil{program.at("ceil")}, printed{program.at("printed")}, spins{program.at("spins")}, use_grid{program.at("use_grid")}, brightest{program.at("brightest")};
    int shine = -1;  // whose lamps it knows
  };
  // Every station draws with the same four programs. They used to be compiled again for
  // each one, which was only twenty milliseconds and exactly where a switch could feel it.
  static std::array<Brush, 4> &brushes() {
    static std::array<Brush, 4> all{Brush{{"room.vs", "room.fs", "light.glsl"}}, Brush{{"room.vs", "room.fs", "light.glsl", "CAR"}}, Brush{{"room.vs", "room.fs", "light.glsl", "HOLES 1\n#define CAR"}}, Brush{{"room.vs", "room.fs", "light.glsl", "DOORS"}}};
    return all;
  }
  Brush &plain = brushes()[0], &cars = brushes()[1], &holes = brushes()[2], &cut = brushes()[3], *brush = &plain;

  GLuint picture(const std::string &n) {
    auto [it, fresh] = pictures.try_emplace(n, 0);
    if (!fresh) return it->second;
    const std::string here = "resources/tex/" + own + n + ".tex";
    return it->second = gpu::upload(gpu::read_picture(!own.empty() && std::filesystem::exists(here) ? here : "resources/tex/" + n + ".tex"));
  }

  // The Broadway platform from where the steel pans stand, a metre up, six ways at ninety
  // degrees with nobody in it. Chrome mirrors this; it is our own station, taken once.
  GLuint mirror() {
    if (!cube) {
      std::vector<gpu::Picture> faces;
      for (int i = 0; i < 6; i++) faces.push_back(gpu::read_picture(std::format("resources/tex/steel_pan_cube_{}.tex", i)));
      cube = gpu::upload_cube(faces);
    }
    return cube;
  }

  static Surface look(const std::string &m) {
    // What a thing with pictures of its own is made of is the first part of their names. decal_ and wet_ are for stains and stickers: they lie on something else.
    static const std::map<std::string, Surface> KINDS{{"flat_", {.4f, .04f, 0, 0, 0}},   {"glow_", {.18f, .05f, 1.1f, 0, 0}}, {"steel_", {.32f, .06f, 0, 0, .6f}}, {"wood_", {.5f, .03f, 0, 0, 0}},
                                                      {"soft_", {.8f, .015f, 0, 0, 0}}, {"cloth_", {1.25f, 0, 0, 0, 0}},   // cotton: rough enough that the grazing highlight in room.fs is nothing at all
                                                       {"decal_", {.6f, .025f, 0, 0, 0}},  {"wet_", {.04f, .10f, 0, 0, 0}},   {"shiny_", {.12f, .06f, 0, 0, 0}}};
    if (const auto kind = KINDS.find(m.substr(0, m.find('_') + 1)); kind != KINDS.end()) return kind->second;
    if (m.starts_with("ts_") || m.starts_with("fs_")) {  // Times Sq and Fulton St say it the other way round, hall_wall
      const std::string own = m.substr(3);
      if (m == "fs_dey_wall") return {.78f, .014f, 0, .3f, .25f};  // matte metal panels; the tile wall surface put a bright reflection band across them at one height
      if (m.ends_with("_wall")) return look("wall_l");
      if (m == "ts_cream") return {.42f, .035f, 0, .08f, 0, .12f};  // painted cream steel: the steel grime turned Broadway beams into spotty concrete
      if (m == "ts_42_floor" || m == "ts_bway_floor" || m == "ts_40_floor") return {.82f, .018f, 0, .20f, 0, 1};
      // Fulton's old floors are dark tile, however low you look along them. Metal was
      // already nothing here; roughness at the cloth end kills the grazing room
      // reflection that was lifting near-black paint over the walls beside it.
      if (m.starts_with("fs_") && m.ends_with("floor")) return {1.25f, .005f, 0, .45f, 0, 1};
      if (m == "fs_soft_dey") return {1.08f, .008f, 0, .45f, 0, 1};  // worn stone: the tubes lie on it softly in the middle distance, without turning it into a mirror
      if (m == "fs_underpass_ceiling") return {.18f, .05f, 0, .2f, .35f, .3f};  // glossy paint between the coves, nearly black where no lamp hits it
      if (m.ends_with("floor")) return look("floor_mezz");
      if (m.ends_with("ceiling")) return look("ceiling_l");
      if (own == "sign_faces") return {.95f, .006f, 0, 0, 0, 0, .5f};  // printed ink, not a screen: a board under a lamp does not outshine the tile beside it
      if (own == "glass" || own == "mural") return {.14f, .05f, own == "glass" ? .9f : .50f, 0, 0};
      if (own == "poem") return {.7f, .02f, .38f, 0, 0};
      return look(own == "mosaic" ? "hall_wall" : own == "poem" ? "notice" : own);
    }
    if (m == "wall_bway") return {.22f, .05f, 0, 0, 0, .7f};
    if (m.starts_with("wall_")) return {.28f, .045f, 0, .75f, 0, .7f};
    if (m == "floor_mezz" || m == "floor_edge") return {.66f, .03f, 0, .45f, 0, 1};
    if (m == "floor_tile" || m == "floor_bway") return {.82f, .018f, 0, .20f, 0, 1};
    if (m.starts_with("floor_")) return {.50f, .036f, 0, .45f, 0, 1};
    if (m == "hall_floor") return {.30f, .045f, 0, .5f, 0};
    if (m == "hall_wall") return {.16f, .05f, 0, .7f, 0};
    if (m == "enamel" || m == "band") return {.22f, .05f, 0, m == "band" ? 0.f : .6f, 0};
    if (m == "hall_ceiling") return {.55f, .04f, 0, .8f, .25f};
    if (m == "brushed" || m == "steel") return {.35f, .06f, 0, m == "steel" ? .5f : 0.f, .7f};
    if (m == "train") return {.24f, .06f, 1.5f, .8f, .85f};
    if (m == "lamp") return {1, 0, 9.f, 0, 0};
    if (m == "ads") return {.12f, .04f, 2.2f, 0, 0};
    if (m == "green" || m == "ochre" || m == "tan" || m == "grass" || m == "navy" || m == "red_steel" || m == "cream" || m == "rivets") return {.26f, .05f, 0, m == "rivets" ? 1.f : .6f, 0, .8f};
    if (m == "slate") return {.26f, .05f, 0, .6f, 0, .8f};
    if (m == "girder") return {.30f, .05f, 0, 1, 0, .8f};
    if (m == "speckle") return {.60f, .035f, 0, 1, 0, .6f};
    if (m == "bed" || m == "bed_bway") return {.50f, .035f, 0, 0, 0, 1};
    if (m == "frame_disc") return {.40f, .04f, 0, 0, 0};
    if (m.starts_with("frame_")) return {.30f, .06f, 0, 0, .80f};
    if (m == "spring") return {.35f, .06f, 0, 0, .55f};
    if (m == "iron") return {.45f, .04f, 0, .5f, 0};
    if (m == "gap") return {.45f, .05f, 0, 0, .3f};
    if (m == "screens") return {.3f, .03f, .35f, 0, 0};
    if (m.starts_with("ceiling_")) return {.6f, .025f, 0, .06f, 0, .4f};
    if (m == "glass") return {.02f, .07f, 0, 0, 0};
    if (m.starts_with("sign")) return {.95f, .006f, m == "signs" ? .55f : .22f, 0, 0};
    if (m.starts_with("poster")) return {.12f, .04f, 0, 0, 0};
    if (m == "notice") return {.7f, .02f, 0, 0, 0};
    static const std::set<std::string> FLAT{"taxi", "police", "old_exit", "info_totem", "tablet14", "lintel", "pier_face", "step_paint", "housing", "white_paint", "pipe_paint"};  // printed or painted
    if (m.starts_with("stand_clear") || FLAT.contains(m)) return {.4f, .04f, 0, 0, 0};
    if (m == "strip" || m == "tactile") return {.5f, .03f, 0, .8f, 0, .9f};
    if (m == "car_steel" || m.starts_with("car_steel_")) return {.28f, .06f, 0, .45f, .90f};
    if (m == "car_led") return {.20f, .04f, 1.1f, 0, 0};
    if (m == "car_white") return {.26f, .045f, 0, 0, 0};
    if (m == "car_bench") return {.16f, .06f, 0, 0, 0};
    if (m == "loop") return {.22f, .05f, 0, 0, 0};
    if (m == "headlight" || m == "taillight") return {1, 0, m == "headlight" ? 9.f : 4.f, 0, 0};
    if (m.starts_with("front_")) return {.28f, .05f, 0, 0, .35f};
    if (m == "car_door") return {.24f, .06f, 0, 0, .90f};
    if (m.starts_with("car_wall")) return {.34f, .042f, 0, .35f, 0};
    if (m == "car_floor") return {.24f, .05f, 0, 0, 0};
    if (m.starts_with("car_seat")) return {.14f, .06f, 0, 0, 0};
    if (m == "car_bay_r62") return {.30f, .04f, 0, 0, 0};
    if (m == "car_ads") return {.30f, .04f, .12f, 0, 0};
    if (m == "car_sign") return {.25f, .04f, 0, 0, 0};
    if (m.starts_with("car_ceiling")) return {.42f, .05f, 0, 0, .55f};
    if (m == "car_roof") return {.55f, .04f, 0, 0, 0};
    if (m == "car_dark") return {.55f, .03f, 0, 0, .25f};
    if (m == "tablets" || m == "map" || m == "plates") return {.3f, .04f, 0, 0, 0};
    if (m == "go") return {.4f, .03f, 1.6f, 0, 0};
    if (m == "sky" || m == "street_front") return {1, 0, m == "sky" ? 1.1f : .8f, 0, 0};
    if (m == "lawn") return {1, 0, 0, 0, 0, .8f};
    if (m == "sidewalk" || m == "road") return {.8f, .015f, 0, 0, 0, .8f};
    if (m == "gate") return {.24f, .07f, 0, 0, .80f};
    if (m == "gate_screen") return {.15f, .05f, 1.6f, 0, 0};
    if (m == "entrance") return {.30f, .05f, 0, 0, 0, .5f};
    if (m == "esc_steel") return {.34f, .06f, 0, 0, .46f};
    if (m == "esc_step") return {1.25f, .004f, 0, 0, 0};
    if (m == "prop_rubber") return {.26f, .055f, 0, 0, 0};
    if (m == "prop_paint") return {.42f, .04f, 0, 0, 0};
    if (m == "prop_metal") return {.32f, .06f, 0, 0, .48f};
    if (m == "prop_hardware") return {.36f, .05f, 0, 0, .10f};
    if (m == "cloth") return {.62f, .03f, 0, 0, 0};
    if (m == "phone") return {.12f, .05f, 1.5f, 0, 0};
    if (m == "carried") return {.40f, .045f, 0, 0, 0};
    if (m == "prop_art") return {.45f, .04f, 0, 0, 0};
    if (m == "prop_bags") return {.40f, .035f, 0, 0, 0};
    if (m == "prop_glow") return {.18f, .05f, 1.1f, 0, 0};
    if (m == "booth_glass") return {.10f, .08f, .10f, 0, 0};
    if (m == "plywood" || m == "rat") return {.72f, .018f, 0, 0, 0};
    if (m == "newsstand") return {.38f, .045f, .06f, 0, 0};
    if (m == "prop_screens") return {.16f, .05f, 1.05f, 0, 0};
    if (m == "tread" || m == "step_edge") return {1.25f, .003f, 0, .8f, 0};  // concrete does not mirror
    if (m == "bench_wood") return {.42f, .045f, 0, 0, 0};
    return {.75f, .02f, 0, .8f, 0};
  }

  static void point_attributes() {
    glEnableVertexAttribArray(0), glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 28, nullptr);
    glEnableVertexAttribArray(1), glVertexAttribPointer(1, 4, GL_BYTE, GL_TRUE, 28, reinterpret_cast<void *>(12));
    glEnableVertexAttribArray(2), glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 28, reinterpret_cast<void *>(16));
    glEnableVertexAttribArray(3), glVertexAttribPointer(3, 2, GL_UNSIGNED_SHORT, GL_TRUE, 28, reinterpret_cast<void *>(24));
  }

  Piece::Part part(const std::string &name, GLsizei count, size_t first) {
    const auto [made, wants] = prepared_part(name, count, first, nullptr);
    Piece::Part out = made;
    out.color = wants[0].empty() ? blank : picture(wants[0]), out.bumps = wants[1].empty() ? blank : picture(wants[1]);
    if (!wants[1].empty() && !out.bumps) out.look.bump = 0, out.bumps = blank;
    return out;
  }
  // The same part with its pictures still only names. When textures is given, the files are
  // read into it here, wherever this thread happens to be.
  std::pair<Piece::Part, std::array<std::string, 2>> prepared_part(const std::string &name, GLsizei count, size_t first, std::map<std::string, gpu::Picture> *textures) const {
    Surface s = look(name);
    std::string bumps;
    static const std::map<std::string, std::string> SAME{{"wall_l", "wall_plain"}, {"wall_bway", "wall_plain"}, {"wall_mezz", "wall_plain"}, {"wall_red", "wall_plain"}, {"floor_mezz", "floor_tile"}, {"floor_edge", "floor_tile"}, {"floor_bway", "floor_tile"}, {"ochre", "green"}, {"tan", "green"}, {"slate", "green"}, {"grass", "green"}, {"navy", "green"}, {"red_steel", "green"}, {"iron", "green"}, {"cream", "green"}, {"tie", "green"}, {"floor_lex", "floor_tile"}, {"tread", "stair"}, {"step_edge", "stair"}, {"ceiling_us", "ceiling"}, {"ceiling_flat", "ceiling"}, {"ceiling_mezz", "ceiling"}};
    if (s.bump > 0) bumps = (SAME.contains(name) ? SAME.at(name) : name) + "_n";
    const std::string color = name == "lamp" || name == "glass" ? "" : name == "car_led" ? "car_sign" : name;
    if (textures)
      for (const std::string &wanted : {color, bumps})
        if (!wanted.empty() && !textures->contains(wanted)) {
          const std::string here = "resources/tex/" + own + wanted + ".tex";
          (*textures)[wanted] = gpu::read_picture(!own.empty() && std::filesystem::exists(here) ? here : "resources/tex/" + wanted + ".tex");
        }
    if (textures && !bumps.empty() && (*textures)[bumps].data.empty()) s.bump = 0, bumps.clear();
    return {{count, first, s, 0, 0, name}, {color, bumps}};
  }

public:
  std::map<std::string, Piece, std::less<>> pieces;
  std::vector<Shine> shines{1};
  std::string own;  // how this station's own pictures start. They come before the ones every station has

  std::vector<std::array<float, 4>> doors; Zones door_zones;  // service doors, so the wall can leave a hole for each
  Rooms() {
    glGenTextures(1, &blank);
    uint8_t dot[4] = {128, 128, 255, 255};
    glBindTexture(GL_TEXTURE_2D, blank);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, dot);
    gpu::sampling(GL_TEXTURE_2D, false, GL_REPEAT);
  }

  // A piece read and worked out, with nothing on the graphics card yet. Preparing one can
  // happen on another thread; putting it up happens where the pictures are drawn, a little
  // at a time, because OpenGL belongs to that thread.
  struct Prepared {
    std::string name;
    bool bad = false;
    Piece piece;
    std::vector<std::array<std::string, 2>> wants;
    std::map<std::string, gpu::Picture> textures;
    std::vector<uint8_t> points;
    std::vector<uint32_t> order;
    int w = 0, ht = 0;
    bool packed = false;
    std::vector<uint8_t> lit, hue;
    std::vector<uint32_t> lit32;
    std::array<std::vector<uint32_t>, 3> grid;
    std::array<uint32_t, 3> grid_n{};
    size_t at = 0, sent = 0;  // which thing is going up, and how much of a buffer went
    gpu::Upload upload;
    GLuint buffers[2]{};
  };

  Prepared prepare(const std::string &name) const {
    loading_times::Span timed("piece prepare " + name);
    Prepared out;
    out.name = name;
    std::ifstream f("resources/rooms/" + name + ".room", std::ios::binary);
    if (!f) return log_error("missing room {}", name), out.bad = true, out;
    Piece &p = out.piece;
    p.spins = name.ends_with("_wheel");
    auto h = gpu::take<uint32_t>(f, 4);
    auto g = gpu::take<float>(f, 6);
    auto n = gpu::take<uint32_t>(f, 3);
    // A damaged room degrades to nothing drawn, the way a missing one does.
    if (h.size() < 4 || g.size() < 6 || n.size() < 3 || (h[0] != 843927378u && h[0] != 0x344d4f52u) || h[1] > 10000 || h[2] > 16384 || h[3] > 16384 || uint64_t{n[0]} * n[1] * n[2] > (1ull << 28))
      return log_error("damaged room {}", name), out.bad = true, out;
    const int w = out.w = static_cast<int>(h[2]), ht = out.ht = static_cast<int>(h[3]);
    const size_t texels = static_cast<size_t>(w) * static_cast<size_t>(ht);
    const bool packed = out.packed = h[0] == 0x344d4f52;
    if (packed) {
      const auto brightest = gpu::take<float>(f, 1);
      out.lit = gpu::take<uint8_t>(f, texels / 2), out.hue = gpu::take<uint8_t>(f, texels / 8);
      if (brightest.empty() || out.lit.size() != texels / 2 || out.hue.size() != texels / 8) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
      p.brightest = brightest[0];
    } else if (texels) out.lit32 = gpu::take<uint32_t>(f, texels);
    if (n[0]) {
      out.grid_n = {n[0], n[1], n[2]};
      for (int k = 0; k < 3; k++) {
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[0] = g[static_cast<size_t>(k * 2)];
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[1] = g[static_cast<size_t>(k * 2 + 1)];
        (k == 0 ? p.grid.x : k == 1 ? p.grid.z : p.grid.y)[2] = static_cast<float>(n[static_cast<size_t>(k)]);
      }
      p.grid.repeats = name.starts_with("hall");
      for (auto &v : out.grid) {
        v = gpu::take<uint32_t>(f, static_cast<size_t>(uint64_t{n[0]} * n[1] * n[2] * 2));
        if (v.size() != uint64_t{n[0]} * n[1] * n[2] * 2) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
      }
    }
    auto add_part = [&](const std::string &nm, GLsizei count, size_t first) {
      auto [made, wants] = prepared_part(nm, count, first, &out.textures);
      p.parts.push_back(made), out.wants.push_back(wants);
    };
    for (uint32_t i = 0; i < h[1]; i++) {
      char nm[33]{};
      if (!f.read(nm, 32) || !std::strlen(nm)) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
      if (packed) {
        const bool cut = nm[std::strlen(nm) - 1] == '*';  // these are triangles, half a rectangle each
        if (cut) nm[std::strlen(nm) - 1] = 0;
        const size_t first = out.order.size() * 4;
        const uint32_t count = unfold(f, out.points, out.order, cut);
        add_part(nm, static_cast<GLsizei>(count * (cut ? 3 : 6)), first);
        continue;
      }
      auto c = gpu::take<uint32_t>(f, 2);
      if (c.size() < 2) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
      auto v = gpu::take<uint8_t>(f, static_cast<size_t>(c[0]) * 28);
      auto t = gpu::take<uint32_t>(f, c[1]);
      if (v.size() != static_cast<size_t>(c[0]) * 28 || t.size() != c[1]) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
      uint32_t base = static_cast<uint32_t>(out.points.size() / 28);
      add_part(nm, static_cast<GLsizei>(c[1]), out.order.size() * 4);
      out.points.insert(out.points.end(), v.begin(), v.end());
      for (uint32_t k : t) out.order.push_back(k + base);
    }
    if (!f) return log_error("damaged room {}, shorter than its header", name), out.bad = true, out;
    { loading_times::Span timed_finish("piece lumps " + name); measure(p, out.points, out.order); }
    return out;
  }

  // Some of a prepared piece, or all of it when nobody says how much. True when it is in.
  // Textures shared with a piece already here cost nothing, and a buffer goes up in chunks.
  bool put_up(Prepared &out, double budget_ms = 1e9) {
    const double began = loading_times::now();
    auto time_left = [&] { return loading_times::now() - began < budget_ms; };
    if (out.bad) return pieces[out.name] = Piece{}, true;
    std::vector<std::string> names;
    for (const auto &[name, picture] : out.textures) names.push_back(name);
    while (out.at < names.size()) {
      const std::string &name = names[out.at];
      if (pictures.contains(name) || out.textures[name].data.empty()) {
        if (!pictures.contains(name)) pictures[name] = 0;
        out.at++, out.upload = {};
        continue;
      }
      while (!out.upload.some(out.textures[name]))
        if (!time_left()) return false;
      pictures[name] = out.upload.texture, out.at++, out.upload = {};
      if (!time_left()) return false;
    }
    Piece &p = out.piece;
    const size_t light_at = names.size();
    if (out.at == light_at) {
      out.at++;
      if (out.packed && !out.lit.empty()) {
        glGenTextures(1, &p.light), glGenTextures(1, &p.hue);
        glBindTexture(GL_TEXTURE_2D, p.light);
        glCompressedTexImage2D(GL_TEXTURE_2D, 0, GL_COMPRESSED_RED_RGTC1, out.w, out.ht, 0, static_cast<GLsizei>(out.lit.size()), out.lit.data());
        gpu::sampling(GL_TEXTURE_2D, false, GL_CLAMP_TO_EDGE);
        glBindTexture(GL_TEXTURE_2D, p.hue);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RG8, out.w / 4, out.ht / 4, 0, GL_RG, GL_UNSIGNED_BYTE, out.hue.data());
        gpu::sampling(GL_TEXTURE_2D, false, GL_CLAMP_TO_EDGE);
      } else if (!out.lit32.empty()) {
        glGenTextures(1, &p.light);
        glBindTexture(GL_TEXTURE_2D, p.light);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB9_E5, out.w, out.ht, 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, out.lit32.data());
        gpu::sampling(GL_TEXTURE_2D, false, GL_CLAMP_TO_EDGE);
      }
      if (!time_left()) return false;
    }
    while (out.at - light_at - 1 < 3 && out.grid_n[0]) {
      const size_t k = out.at++ - light_at - 1;
      if (!p.grid.axis[0]) glGenTextures(3, p.grid.axis);
      glBindTexture(GL_TEXTURE_3D, p.grid.axis[k]);
      glTexImage3D(GL_TEXTURE_3D, 0, GL_RGB9_E5, static_cast<int>(out.grid_n[0]), static_cast<int>(out.grid_n[2] * 2), static_cast<int>(out.grid_n[1]), 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, out.grid[k].data());
      gpu::sampling(GL_TEXTURE_3D, false, GL_CLAMP_TO_EDGE);
      GLint wrap = p.grid.repeats ? GL_REPEAT : GL_CLAMP_TO_EDGE;
      glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_S, wrap), glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_R, wrap);
      if (!time_left()) return false;
    }
    if (out.at < light_at + 4) out.at = light_at + 4;
    if (!p.vao) {
      glGenVertexArrays(1, &p.vao), glGenBuffers(2, out.buffers), glGenBuffers(1, &p.copies);
      glBindVertexArray(p.vao);
      glBindBuffer(GL_ARRAY_BUFFER, out.buffers[0]);
      glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(out.points.size()), nullptr, GL_STATIC_DRAW);
      point_attributes();
      glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, out.buffers[1]);
      glBufferData(GL_ELEMENT_ARRAY_BUFFER, static_cast<GLsizeiptr>(out.order.size() * 4), nullptr, GL_STATIC_DRAW);
      glBindBuffer(GL_ARRAY_BUFFER, p.copies);
      for (GLuint a : {4u, 5u, 6u, 7u}) glEnableVertexAttribArray(a), glVertexAttribPointer(a, 4, GL_FLOAT, GL_FALSE, sizeof(Placed), reinterpret_cast<void *>(static_cast<size_t>(a - 4) * 16)), glVertexAttribDivisor(a, 1);
      glBindVertexArray(0);
    }
    const size_t whole = out.points.size() + out.order.size() * 4;
    while (out.sent < whole) {
      const bool order = out.sent >= out.points.size();
      const size_t from = order ? out.sent - out.points.size() : out.sent, take = std::min<size_t>(512 * 1024, (order ? out.order.size() * 4 : out.points.size()) - from);
      if (take) {
        glBindBuffer(order ? GL_ELEMENT_ARRAY_BUFFER : GL_ARRAY_BUFFER, out.buffers[order]);
        glBufferSubData(order ? GL_ELEMENT_ARRAY_BUFFER : GL_ARRAY_BUFFER, static_cast<GLintptr>(from), static_cast<GLsizeiptr>(take), (order ? reinterpret_cast<const uint8_t *>(out.order.data()) : out.points.data()) + from);
      }
      out.sent += take;
      if (!time_left() && out.sent < whole) return false;
    }
    for (size_t i = 0; i < p.parts.size(); i++) {
      p.parts[i].color = out.wants[i][0].empty() ? blank : pictures[out.wants[i][0]];
      p.parts[i].bumps = out.wants[i][1].empty() ? blank : pictures[out.wants[i][1]];
      if (!p.parts[i].bumps) p.parts[i].look.bump = 0, p.parts[i].bumps = blank;
    }
    // Whatever was asked for while this loaded keeps its places: a prop standing somewhere,
    // the zones a station piece belongs to, and the lamps over it.
    if (const auto was = pieces.find(out.name); was != pieces.end()) p.placed = was->second.placed, p.zones = was->second.zones, p.shine = was->second.shine, p.reach = was->second.reach;
    pieces[out.name] = std::move(p);
    return true;
  }

  Piece &load(const std::string &name) {
    loading_times::Span timed("piece " + name);
    Prepared out = prepare(name);
    put_up(out);
    return pieces[name];
  }

  // While a station loads in the background, asking for a piece only writes its name down.
  // The empty piece that comes back can stand places and collect zones, and the real one
  // picks all of that up when it arrives.
  bool deferred = false;
  std::vector<std::string> waiting;
  Piece &piece(std::string_view name) {  // asked for by name hundreds of times a picture, so the name is never copied
    auto it = pieces.find(name);
    if (it != pieces.end()) return it->second;
    if (!deferred) return load(std::string(name));
    waiting.push_back(std::string(name));
    return pieces[std::string(name)];
  }
  bool have(const std::string &name) const { const auto it = pieces.find(name); return it != pieces.end() && it->second.vao; }
  void first_pictures() { (void)picture("dark_border"), (void)mirror(); }

  // Both faces of an arrival clock, showing one row of a picture that changes.
  static constexpr int SCREENS = 32;
  struct Countdown { float x, y, z, turn, wide, tall; int lines; std::string shows; size_t zone; };
  Piece &make_screens(GLuint live) {
    struct Point { float x, y, z; int8_t n[4]; float u, v; uint16_t l[2]; };
    std::vector<Point> pts;
    std::vector<uint32_t> order;
    for (float s : {1.f, -1.f}) {
      uint32_t b = static_cast<uint32_t>(pts.size());
      for (int i = 0; i < 4; i++) {
        float u = i == 1 || i == 2 ? 1.f : 0.f, v = i > 1 ? 1.f : 0.f;
        pts.push_back({(u - .5f) * 1.76f * s, 2.24f + v * .30f, .079f * s, {0, 0, static_cast<int8_t>(127 * s), 0}, u, SCREENS - 1 + v, {65535, 0}});
      }
      for (uint32_t k : {0u, 1u, 2u, 0u, 2u, 3u}) order.push_back(b + k);
    }
    pictures["screens"] = live;
    Piece p;
    p.parts.push_back(part("screens", static_cast<GLsizei>(order.size()), 0));
    std::vector<uint8_t> raw(pts.size() * sizeof(Point));
    std::memcpy(raw.data(), pts.data(), raw.size());
    finish(p, raw, order);
    return pieces["screens"] = std::move(p);
  }

  // Countdown cases the station tools placed, each at its own width. Their steel is in the room; these are
  // only the two lit faces, each pointed at the row of the clock picture for the lines that case knows.
  Piece &make_countdowns(GLuint live, const std::vector<Countdown> &cases, const std::vector<int> &rows) {
    struct Point { float x, y, z; int8_t n[4]; float u, v; uint16_t l[2]; };
    std::vector<Point> pts;
    std::vector<uint32_t> order;
    for (size_t k = 0; k < cases.size(); k++) {
      const Countdown &q = cases[k];
      float sn = std::sin(q.turn), cs = std::cos(q.turn);
      for (float side : {1.f, -1.f}) {
        uint32_t b = static_cast<uint32_t>(pts.size());
        for (int i = 0; i < 4; i++) {
          float u = i == 1 || i == 2 ? 1.f : 0.f, v = i > 1 ? 1.f : 0.f, x = (u - .5f) * q.wide * side, z = .062f * side;
          float nx = cs * 0 + sn * side, nz = cs * side;
          pts.push_back({q.x + cs * x + sn * z, q.y + v * q.tall, q.z - sn * x + cs * z,
              {static_cast<int8_t>(nx * 127), 0, static_cast<int8_t>(nz * 127), 0}, u, SCREENS - 1 - rows[k] + v, {65535, 0}});
        }
        for (uint32_t n : {0u, 1u, 2u, 0u, 2u, 3u}) order.push_back(b + n);
      }
    }
    pictures["screens"] = live;
    Piece p;
    p.parts.push_back(part("screens", static_cast<GLsizei>(order.size()), 0));
    std::vector<uint8_t> raw(pts.size() * sizeof(Point));
    std::memcpy(raw.data(), pts.data(), raw.size());
    finish(p, raw, order);
    p.placed = {{0, 0, 0, 0}}, p.reach = 1000;
    for (const Countdown &q : cases) p.zones.set(q.zone);
    return pieces["countdowns"] = std::move(p);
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
        pts.push_back({a.x + u.x * s + v.x * t, a.y + u.y * s + v.y * t, a.z + u.z * s + v.z * t, {static_cast<int8_t>(n.x * 127), static_cast<int8_t>(n.y * 127), static_cast<int8_t>(n.z * 127), 0}, print ? s : .5f, (print ? 1 - t : .015f) / 16, {65535, 0}});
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
    return pieces["boards"] = std::move(p);
  }

  const std::set<std::string> *only = nullptr;  // the car and what is in it, while the rest is still on its way
  void draw(const View &v, const LightGrid &grid, const Zones &seen) {
    bound = {};  // whatever drew last left its own pictures bound. The brushes here share theirs, so a picture already in place is not bound again
    begin(plain, v, grid);
    const Sight &sight = in_sight.emplace(v);
    shown_pieces.clear();
    for (auto &[name, p] : pieces) {
      p.shown.clear();
      if (!p.vao || (only && !only->contains(name))) continue;
      if ((p.zones & seen).none()) continue;
      for (const Placed &q : p.placed)
        if ((q.own <= 0 || seen[static_cast<size_t>(q.own) - 1]) && sight.has(p, q)) p.shown.push_back(q);
      if (p.shown.empty()) continue;
      shown_pieces.push_back({&p, (p.zones & door_zones).any()});  // the brushes after this one walk only what is in the picture, and ask the door question once
      if (shines[static_cast<size_t>(p.shine)].inner == 0) draw_piece(p, Piece::SOLID, shown_pieces.back().second ? -1 : 0);
    }
    begin(cars, v, grid);
    for (auto &[p, doored] : shown_pieces)
      if (shines[static_cast<size_t>(p->shine)].inner != 0) draw_piece(*p, Piece::SOLID, doored ? -1 : 0);
    begin(cut, v, grid);  // walls that really have a door near them, and nothing else, in the discard brush
    for (auto &[p, doored] : shown_pieces)
      if (doored) draw_piece(*p, Piece::SOLID, 1);
    begin(holes, v, grid), glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE), draw_layer(Piece::HOLES), glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE);
    begin(cars, v, grid);
    glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA), glDepthMask(GL_FALSE), glEnable(GL_POLYGON_OFFSET_FILL), glPolygonOffset(-1, -4);
    draw_layer(Piece::DECALS);
    glDisable(GL_BLEND), glDepthMask(GL_TRUE), glDisable(GL_POLYGON_OFFSET_FILL);
    glBindVertexArray(0);
  }

  // Windows go on last, over whatever is behind them.  Only pieces the last draw() showed have any.
  void draw_glass(const View &v, const LightGrid &grid) {
    bound = {};
    begin(cars, v, grid);
    cars.program.set("is_glass", 1);
    glEnable(GL_BLEND), glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA), glDepthMask(GL_FALSE);
    draw_layer(Piece::GLASS);
    glDisable(GL_BLEND), glDepthMask(GL_TRUE);
    cars.program.set("is_glass", 0);
    glBindVertexArray(0);
  }

private:
  void begin(Brush &b, const View &v, const LightGrid &grid) {
    brush = &b, b.shine = -1, b.program.use();
    b.program.set("vp", v.vp), b.program.set("cam", v.cam.position);
    b.program.set("color", 0), b.program.set("bumps", 1), b.program.set("baked", 2), b.program.set("hue", 6), b.program.set("border", 7), b.program.set("cubemap", 8); show(7, picture("dark_border"));
    gpu::bind(8, GL_TEXTURE_CUBE_MAP, mirror());
    grid.apply(b.program, 3);
    b.program.set("door_count", static_cast<int>(std::min<size_t>(doors.size(), 24)));
    if (!doors.empty()) glUniform4fv(b.program.at("doors"), static_cast<GLsizei>(std::min<size_t>(doors.size(), 24)), doors[0].data());
  }

  void show(int unit, GLuint t) {
    if (bound[static_cast<size_t>(unit)] != t) gpu::bind(unit, GL_TEXTURE_2D, bound[static_cast<size_t>(unit)] = t);
  }
  static void turn(Dial &d, float v) { if (d.turned({v})) glUniform1f(d.at, v); }
  static void turn(Dial &d, int v) { if (d.turned({static_cast<float>(v)})) glUniform1i(d.at, v); }
  static void turn(Dial &d, float a, float b) { if (d.turned({a, b})) glUniform2f(d.at, a, b); }

  void draw_layer(Piece::Layer which) {
    for (auto &[p, doored] : shown_pieces)
      if (std::ranges::any_of(p->parts, [&](const Piece::Part &q) { return q.layer == which; })) draw_piece(*p, which);
  }
  std::vector<std::pair<Piece *, bool>> shown_pieces;
  std::optional<Sight> in_sight;
  std::vector<GLsizei> counts;
  std::vector<const void *> starts;
  // What of this part is in the picture. Something that stands in many places at once is drawn whole.
  bool pick(const Piece &p, const Piece::Part &q) {
    counts.clear(), starts.clear();
    size_t end = 0;
    for (const Piece::Lump &l : q.lumps) {
      if (!in_sight->has(p.shown[0], l.middle, l.round)) continue;
      if (!counts.empty() && end == l.first) counts.back() += l.count;
      else counts.push_back(l.count), starts.push_back(reinterpret_cast<const void *>(l.first));
      end = l.first + static_cast<size_t>(l.count) * 4;
    }
    return !counts.empty();
  }
  void draw_piece(Piece &p, Piece::Layer which, int walls = 0) {
    Brush &b = *brush;
    if (p.shine != b.shine) set_shine(shines[static_cast<size_t>(b.shine = p.shine)]);
    glBindVertexArray(p.vao);
    if (p.shown.size() != p.sent.size() || std::memcmp(p.shown.data(), p.sent.data(), p.shown.size() * sizeof(Placed)) != 0) {
      p.sent = p.shown;
      glBindBuffer(GL_ARRAY_BUFFER, p.copies), glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(p.sent.size() * sizeof(Placed)), p.sent.data(), GL_DYNAMIC_DRAW);
    }
    show(2, p.light ? p.light : blank), show(6, p.hue ? p.hue : blank), turn(b.use_grid, p.light ? 0 : 1), turn(b.brightest, p.brightest), turn(b.spins, p.spins ? 1 : 0);
    for (const Piece::Part &q : p.parts) {
      if (q.layer != which || (walls < 0 && q.wall) || (walls > 0 && !q.wall)) continue;
      const bool some = p.shown.size() == 1 && !q.lumps.empty();
      if (some && !pick(p, q)) continue;
      show(0, q.color), show(1, q.bumps);
      if (b.look.turned({q.look.rough, q.look.shine, q.look.glow, q.look.bump})) glUniform4fv(b.look.at, 1, b.look.now.data());
      turn(b.metal, q.look.metal), turn(b.dirt, q.look.dirt), turn(b.yellow, q.yellow ? 1 : 0), turn(b.sheet, 1 / q.rows, q.next), turn(b.tinted, q.tinted), turn(b.is_lamp, q.lamp ? 1 : 0), turn(b.see_through, which == Piece::DECALS ? 1 : 0), turn(b.water, q.water ? 1 : 0), turn(b.mezz, q.mezz), turn(b.wall, q.wall ? 1 : 0), turn(b.ceil, q.ceil ? 1 : 0), turn(b.chrome, q.chrome ? 1 : 0), turn(b.printed, q.look.printed);
      if (some && counts.size() > 1) glMultiDrawElements(GL_TRIANGLES, counts.data(), GL_UNSIGNED_INT, starts.data(), static_cast<GLsizei>(counts.size()));
      else glDrawElementsInstanced(GL_TRIANGLES, some ? counts[0] : q.count, GL_UNSIGNED_INT, some ? starts[0] : reinterpret_cast<const void *>(q.first), static_cast<GLsizei>(p.shown.size()));
    }
  }

  // Rectangles are stored as one corner and two edges.
  static uint32_t unfold(std::ifstream &f, std::vector<uint8_t> &points, std::vector<uint32_t> &order, bool cut) {
    struct Slab { raylib::Vector3 p, u, w; float t[6]; uint16_t l[4]; };
    struct Point { raylib::Vector3 at; int8_t n[4]; float t[2]; uint16_t l[2]; };
    const auto header = gpu::take<uint32_t>(f, 1);
    if (header.empty()) return 0;
    const uint32_t count = header[0];
    const auto slabs = gpu::take<Slab>(f, count);
    if (slabs.size() != count) return f.setstate(std::ios::failbit), 0;
    uint32_t base = static_cast<uint32_t>(points.size() / sizeof(Point));
    points.resize(points.size() + count * 4 * sizeof(Point)), order.reserve(order.size() + count * 6);
    Point *out = reinterpret_cast<Point *>(points.data()) + base;
    for (const Slab &s : slabs) {
      const raylib::Vector3 n = afterhours::vector3_normalize({s.u.y * s.w.z - s.u.z * s.w.y, s.u.z * s.w.x - s.u.x * s.w.z, s.u.x * s.w.y - s.u.y * s.w.x});
      for (int i = 0; i < 4; i++) {
        const float a = i == 1 || i == 2 ? 1.f : 0.f, b = i > 1 ? 1.f : 0.f;
        *out++ = {{s.p.x + s.u.x * a + s.w.x * b, s.p.y + s.u.y * a + s.w.y * b, s.p.z + s.u.z * a + s.w.z * b}, {static_cast<int8_t>(std::lround(n.x * 127)), static_cast<int8_t>(std::lround(n.y * 127)), static_cast<int8_t>(std::lround(n.z * 127)), 0}, {s.t[0] + s.t[2] * a + s.t[4] * b, s.t[1] + s.t[3] * a + s.t[5] * b}, {s.l[a > 0 ? 2 : 0], s.l[b > 0 ? 3 : 1]}};
      }
      if (cut)
        for (uint32_t k : {0u, 1u, 3u}) order.push_back(base + k);
      else
        for (uint32_t k : {0u, 1u, 2u, 0u, 2u, 3u}) order.push_back(base + k);
      base += 4;
    }
    return count;
  }

  void set_shine(const Shine &s) const {
    const gpu::Program &program = brush->program;
    program.set("bay", s.bay_x, s.bay_d), program.set("ceiling", s.ceiling), program.set("level", s.level);
    glUniform4f(program.at("walls"), s.x0, s.x1, s.z0, s.z1);
    program.set("floor_c", s.floor), program.set("wall_c", s.wall), program.set("roof_c", s.roof), program.set("lamp_c", s.lamp);
    program.set("inner", s.inner);
    glUniform4f(program.at("lie"), std::cos(s.turn), std::sin(s.turn), s.lean_x, s.lean_z);
    program.set("lamp_count", static_cast<int>(s.lamps.size()));
    if (!s.lamps.empty()) glUniform4fv(program.at("lamps"), static_cast<GLsizei>(s.lamps.size()), &s.lamps[0].x);
  }

  // Puts what is close together next to each other, so that a hall can be drawn without what is behind you. Stains and glass lie
  // on top of each other, and those stay in the order they were made in.
  static void lump(Piece &p, const std::vector<uint8_t> &points, std::vector<uint32_t> &order) {
    static constexpr float ACROSS = 12;
    static constexpr size_t WORTH_IT = 600;
    if (p.spins || p.reach > 0) return;
    auto at = [&](uint32_t i) { raylib::Vector3 v; return std::memcpy(&v, &points[static_cast<size_t>(i) * 28], sizeof v), v; };
    for (Piece::Part &q : p.parts) {
      const size_t from = q.first / 4, n = static_cast<size_t>(q.count) / 3;
      const bool apart = n > WORTH_IT && (q.layer == Piece::SOLID || q.layer == Piece::HOLES);
      std::map<std::pair<int, int>, std::vector<uint32_t>> cells;
      for (size_t t = 0; t < n; t++) {
        const uint32_t *k = &order[from + t * 3];
        const raylib::Vector3 a = at(k[0]), b = at(k[1]), c = at(k[2]);
        auto cell = [&](float x, float y, float z) { return apart ? static_cast<int>(std::floor((x + y + z) / 3 / ACROSS)) : 0; };
        std::vector<uint32_t> &to = cells[{cell(a.x, b.x, c.x), cell(a.z, b.z, c.z)}];
        to.insert(to.end(), k, k + 3);
      }
      size_t next = from;
      for (const auto &[where, all] : cells) {
        raylib::Vector3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f};
        for (uint32_t i : all) { const raylib::Vector3 v = at(i); lo = {std::min(lo.x, v.x), std::min(lo.y, v.y), std::min(lo.z, v.z)}, hi = {std::max(hi.x, v.x), std::max(hi.y, v.y), std::max(hi.z, v.z)}; }
        const raylib::Vector3 m{(lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2};
        float r = 0;
        for (uint32_t i : all) { const raylib::Vector3 v = at(i); r = std::max(r, std::hypot(v.x - m.x, v.y - m.y, v.z - m.z)); }
        q.lumps.push_back({next * 4, static_cast<GLsizei>(all.size()), m, r * 1.02f + .01f});
        next = static_cast<size_t>(std::ranges::copy(all, order.begin() + static_cast<std::ptrdiff_t>(next)).out - order.begin());
      }
    }
  }
  void finish(Piece &p, const std::vector<uint8_t> &points, std::vector<uint32_t> &order) {
    measure(p, points, order);
    GLuint b[2];
    glGenVertexArrays(1, &p.vao), glGenBuffers(2, b), glGenBuffers(1, &p.copies);
    glBindVertexArray(p.vao);
    glBindBuffer(GL_ARRAY_BUFFER, b[0]);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(points.size()), points.data(), GL_STATIC_DRAW);
    point_attributes();
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]);
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, static_cast<GLsizeiptr>(order.size() * 4), order.data(), GL_STATIC_DRAW);
    glBindBuffer(GL_ARRAY_BUFFER, p.copies);
    for (GLuint a : {4u, 5u, 6u, 7u}) glEnableVertexAttribArray(a), glVertexAttribPointer(a, 4, GL_FLOAT, GL_FALSE, sizeof(Placed), reinterpret_cast<void *>(static_cast<size_t>(a - 4) * 16)), glVertexAttribDivisor(a, 1);
    glBindVertexArray(0);
  }
  static void measure(Piece &p, const std::vector<uint8_t> &points, std::vector<uint32_t> &order) {
    lump(p, points, order);
    // The ball it fits in. Most things stand on their own middle, and those need no turning to find it.
    auto at = [&](size_t i) { raylib::Vector3 v; return std::memcpy(&v, &points[i], sizeof v), v; };
    raylib::Vector3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f};
    for (size_t i = 0; i < points.size(); i += 28) { const raylib::Vector3 v = at(i); lo = {std::min(lo.x, v.x), std::min(lo.y, v.y), std::min(lo.z, v.z)}, hi = {std::max(hi.x, v.x), std::max(hi.y, v.y), std::max(hi.z, v.z)}; }
    auto round = [&](raylib::Vector3 m) { float r = 0; for (size_t i = 0; i < points.size(); i += 28) { const raylib::Vector3 v = at(i); r = std::max(r, std::hypot(v.x - m.x, v.y - m.y, v.z - m.z)); } return r; };
    const raylib::Vector3 tight{(lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2}, straight{0, tight.y, 0};
    const float small = round(tight), plain = round(straight);
    p.middle = plain < small * 1.4f ? straight : tight, p.round = (plain < small * 1.4f ? plain : small) * 1.05f;
  }
};
