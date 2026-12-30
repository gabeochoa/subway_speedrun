// Turns one baked person (tools/people.py) and its photos into the two files the game loads.
//   pack_people IN.bin PHOTO_DIR OUT_DIR [IN.sit]
// NAME.person: five levels of detail that share one set of points, and every frame of walking and standing.
// NAME.tex:    clothes, head and hair in one compressed picture.
// NAME.sitting: the same points, sitting on a chair (tools/people_sitting.py).
#include "tex_pack.h"
#include "meshoptimizer.h"
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <map>
#include <cmath>
#include <numeric>

struct Vec3 { float x, y, z; };
struct Lod { uint32_t first, solid, hair; };
static constexpr int LODS = 5;
static constexpr int TRIANGLES[LODS] = {9000, 2400, 760, 240, 84};  // nobody needs more close up, and the widest body sets the width of everybody's moving

static const char *reading = "";
template <typename T> static std::vector<T> take(std::ifstream &f, size_t n) {
  std::vector<T> v(n);
  if (!f.read(reinterpret_cast<char *>(v.data()), static_cast<std::streamsize>(n * sizeof(T))))
    std::fprintf(stderr, "%s ends early\n", reading), std::exit(1);
  return v;
}
static void expect_size(const char *path, uint64_t bytes) {
  std::error_code failed;
  const uint64_t there = std::filesystem::file_size(path, failed);
  if (failed || there != bytes) std::fprintf(stderr, "%s is %llu bytes, and its header says %llu\n", path, (unsigned long long)there, (unsigned long long)bytes), std::exit(1);
}
template <typename T> static void put(std::ofstream &f, const std::vector<T> &v) {
  f.write(reinterpret_cast<const char *>(v.data()), static_cast<std::streamsize>(v.size() * sizeof(T)));
}

static uint16_t octahedral(Vec3 n) {
  float s = std::abs(n.x) + std::abs(n.y) + std::abs(n.z) + 1e-9f, x = n.x / s, y = n.y / s;
  if (n.z < 0) {
    float ox = (1 - std::abs(y)) * (x >= 0 ? 1.f : -1.f), oy = (1 - std::abs(x)) * (y >= 0 ? 1.f : -1.f);
    x = ox, y = oy;
  }
  auto q = [](float v) { return static_cast<uint16_t>(std::clamp(std::lround((v * .5f + .5f) * 255), 0L, 255L)); };
  return static_cast<uint16_t>(q(x) | q(y) << 8);
}

int main(int argc, char **argv) {
  if (argc < 4) return 1;
  std::string name = std::filesystem::path(argv[1]).stem().string();
  reading = argv[1];
  std::ifstream f(argv[1], std::ios::binary);
  auto h = take<uint32_t>(f, 6);
  auto g = take<float>(f, 4);
  size_t nv = h[1], ni = h[2], frames = size_t(h[3]) + h[4];
  if (h[0] != 0x50454f50 || !nv || nv > 65535 || !ni || ni % 3 || ni > 3000000 || frames <= 6 || frames > 1000)
    return std::fprintf(stderr, "%s does not look like a baked person\n", argv[1]), 1;
  expect_size(argv[1], 40 + uint64_t(nv) * 8 + uint64_t(ni) * 4 + uint64_t(frames) * 12 + uint64_t(nv) * frames * 24 + uint64_t(nv) * 4);
  auto uv = take<float>(f, nv * 2);
  auto idx = take<uint32_t>(f, ni);
  auto heads = take<Vec3>(f, frames);
  auto pos = take<Vec3>(f, nv * frames), nrm = take<Vec3>(f, nv * frames);
  auto ao = take<float>(f, nv);
  for (uint32_t i : idx) if (i >= nv) return std::fprintf(stderr, "%s names point %u of %zu\n", argv[1], i, nv), 1;
  auto finite = [](const auto &v) { return std::ranges::all_of(v, [](auto x) { return std::isfinite(x); }); };
  auto finite3 = [](const std::vector<Vec3> &v) { return std::ranges::all_of(v, [](Vec3 x) { return std::isfinite(x.x) && std::isfinite(x.y) && std::isfinite(x.z); }); };
  if (!finite(g) || !finite(uv) || !finite(ao) || !finite3(heads) || !finite3(pos) || !finite3(nrm)) return std::fprintf(stderr, "%s has numbers that are not numbers\n", argv[1]), 1;
  std::vector<uint32_t> sh;
  std::vector<Vec3> top, sat, sat_n;
  if (argc > 4) {  // read and check the sitting body now, before any output exists
    reading = argv[4];
    std::ifstream in(argv[4], std::ios::binary);
    sh = take<uint32_t>(in, 3);
    if (sh[0] != 0x54495331 || sh[1] != nv || !sh[2] || sh[2] > 1000) return std::fprintf(stderr, "%s has other points than %s\n", argv[4], argv[1]), 1;
    expect_size(argv[4], 12 + uint64_t(sh[2]) * 12 + uint64_t(nv) * sh[2] * 24);
    top = take<Vec3>(in, sh[2]), sat = take<Vec3>(in, nv * sh[2]), sat_n = take<Vec3>(in, nv * sh[2]);
    if (!finite3(top) || !finite3(sat) || !finite3(sat_n)) return std::fprintf(stderr, "%s has numbers that are not numbers\n", argv[4]), 1;
  }

  // The photos the body itself names. Some folders hold somebody else's as well, and what is neither body,
  // head nor hair is worn: a helmet, a cap and a belt, a headscarf, or the one photo there is of somebody.
  if (!std::filesystem::is_directory(argv[2])) return std::fprintf(stderr, "%s is not a photo folder\n", argv[2]), 1;
  std::string body_file;
  std::vector<std::filesystem::path> files;
  for (auto &e : std::filesystem::directory_iterator(argv[2])) {
    files.push_back(e.path());
    if (e.path().extension() == ".fbx") { std::ifstream in(e.path(), std::ios::binary); body_file.assign(std::istreambuf_iterator<char>(in), {}); }
  }
  std::sort(files.begin(), files.end());
  std::map<std::string, Picture> photo;
  for (auto &path : files) {
    const std::string file = path.filename().string();
    if (!file.ends_with("_color.tga") || file.find("glasses") != std::string::npos || (!body_file.empty() && body_file.find(file) == std::string::npos)) continue;
    std::string kind = "worn";
    for (const char *k : {"body_color", "head_color", "opacity_color"})
      if (path.stem().string().ends_with(k)) kind = k;
    if (kind == "worn" && file.find("pistol") != std::string::npos) continue;  // in its holster, in the equipment photo's colours
    if (!photo.contains(kind)) {
      photo[kind] = load_picture(path.string());
      if (!photo[kind].w || !photo[kind].h) return 1;
    }
  }
  if (!photo.contains("body_color") && !photo.contains("worn")) return std::fprintf(stderr, "%s has no photo of the body\n", argv[2]), 1;

  // which photo each point uses: 0 clothes, 1 head, 2 hair
  std::vector<int> part(nv);
  for (size_t i = 0; i < nv; i++) part[i] = std::clamp(static_cast<int>(uv[i * 2] * 3), 0, 2);
  auto is_hair = [&](const uint32_t *t) { return part[t[0]] == 2; };
  std::vector<uint32_t> solid, hair;
  for (size_t i = 0; i < ni; i += 3) (is_hair(&idx[i]) ? hair : solid).insert((is_hair(&idx[i]) ? hair : solid).end(), &idx[i], &idx[i] + 3);

  const Vec3 *pose = &pos[nv * 6], *pose_n = &nrm[nv * 6];
  std::vector<float> attr(nv * 5);
  for (size_t i = 0; i < nv; i++) attr[i * 5] = pose_n[i].x, attr[i * 5 + 1] = pose_n[i].y, attr[i * 5 + 2] = pose_n[i].z, attr[i * 5 + 3] = uv[i * 2] * 3, attr[i * 5 + 4] = uv[i * 2 + 1];
  auto reduce = [&](const std::vector<uint32_t> &src, size_t triangles, bool rough) {
    if (triangles * 3 >= src.size()) return src;
    std::vector<uint32_t> out(src.size());
    float w[5] = {.25f, .25f, .25f, rough ? .2f : .8f, rough ? .2f : .8f}, err = 0;
    unsigned options = meshopt_SimplifyPrune | (rough ? meshopt_SimplifyPermissive : 0);
    size_t n = meshopt_simplifyWithAttributes(out.data(), src.data(), src.size(), &pose[0].x, nv, sizeof(Vec3), attr.data(), 20, w, 5, nullptr, triangles * 3, 1.f, options, &err);
    if (n > triangles * 3 * 5 / 4) n = meshopt_simplifySloppy(out.data(), src.data(), src.size(), &pose[0].x, nv, sizeof(Vec3), nullptr, triangles * 3, 1.f, &err);
    out.resize(n);
    return out;
  };

  std::vector<uint32_t> all;
  std::vector<Lod> lods;
  std::vector<uint32_t> level[LODS][2];
  for (int l = 0; l < LODS; l++) {
    float share = std::min(1.f, static_cast<float>(TRIANGLES[l]) / static_cast<float>(ni / 3));
    level[l][0] = reduce(solid, static_cast<size_t>(static_cast<float>(solid.size() / 3) * share) + 2, l > 1);
    level[l][1] = hair.empty() ? hair : reduce(hair, static_cast<size_t>(static_cast<float>(hair.size() / 3) * share) + 4, l > 1);
  }
  // points used by the simplest copy come first, so far people only touch a short run of memory
  std::vector<uint32_t> remap(nv, ~0u);
  uint32_t used = 0;
  for (int l = LODS - 1; l >= 0; l--)
    for (auto &half : level[l]) {
      if (half.empty()) continue;
      meshopt_optimizeVertexCache(half.data(), half.data(), half.size(), nv);
      for (uint32_t &i : half) i = remap[i] == ~0u ? remap[i] = used++ : remap[i];
    }
  for (auto &l : level) {
    lods.push_back({static_cast<uint32_t>(all.size()), static_cast<uint32_t>(l[0].size()), static_cast<uint32_t>(l[1].size())});
    for (auto &half : l) all.insert(all.end(), half.begin(), half.end());
  }

  // Every frame of moving, folded into whole numbers inside the smallest box that holds it all.
  struct Folded { Vec3 lo{1e9f, 1e9f, 1e9f}, size{}; std::vector<uint16_t> motion; };
  auto q = [](float v, float a, float s) { return static_cast<uint16_t>(std::clamp(std::lround((v - a) / s * 65535), 0L, 65535L)); };
  auto fold = [&](const std::vector<Vec3> &pos, const std::vector<Vec3> &nrm, size_t frames) {
    Folded f;
    Vec3 &lo = f.lo, hi{-1e9f, -1e9f, -1e9f};
    for (const Vec3 &p : pos) lo = {std::min(lo.x, p.x), std::min(lo.y, p.y), std::min(lo.z, p.z)}, hi = {std::max(hi.x, p.x), std::max(hi.y, p.y), std::max(hi.z, p.z)};
    f.size = {hi.x - lo.x, hi.y - lo.y, hi.z - lo.z}, f.motion.resize(static_cast<size_t>(used) * frames * 4);
    for (size_t i = 0; i < nv; i++)
      for (size_t k = 0; remap[i] != ~0u && k < frames; k++) {
        const Vec3 &p = pos[k * nv + i];
        uint16_t *m = &f.motion[(k * used + remap[i]) * 4];
        m[0] = q(p.x, lo.x, f.size.x), m[1] = q(p.y, lo.y, f.size.y), m[2] = q(p.z, lo.z, f.size.z), m[3] = octahedral(nrm[k * nv + i]);
      }
    return f;
  };
  const Folded walk = fold(pos, nrm, frames);
  std::vector<uint16_t> skin(static_cast<size_t>(used) * 4);
  for (size_t i = 0; i < nv; i++) {
    uint32_t to = remap[i];
    if (to == ~0u) continue;
    float u = uv[i * 2] * 3 - static_cast<float>(part[i]), v = uv[i * 2 + 1];
    if (part[i] == 0) u = u * 2 / 3;
    else u = 2 / 3.f + u / 3, v = v / 2 + (part[i] == 2 ? .5f : 0.f);
    skin[to * 4] = q(u, 0, 1), skin[to * 4 + 1] = q(v, 0, 1), skin[to * 4 + 2] = q(std::clamp(ao[i], 0.f, 1.f), 0, 1), skin[to * 4 + 3] = static_cast<uint16_t>(part[i] * 21845);
  }
  std::vector<uint16_t> idx16(all.begin(), all.end());
  const std::filesystem::path out_dir(argv[3]);
  std::ofstream o(out_dir / (name + ".person.part"), std::ios::binary);
  if (!o) return std::fprintf(stderr, "cannot write in %s\n", argv[3]), 1;
  uint32_t head[6] = {0x32525350, used, static_cast<uint32_t>(all.size()), h[3], h[4], LODS};
  o.write(reinterpret_cast<char *>(head), sizeof head);
  o.write(reinterpret_cast<char *>(g.data()), 12);
  o.write(reinterpret_cast<const char *>(&walk.lo), 24);
  put(o, lods), put(o, heads), put(o, skin), put(o, idx16), put(o, walk.motion);

  if (argc > 4) {  // the same points, sitting down
    std::ifstream s(argv[4], std::ios::binary);
    auto sh = take<uint32_t>(s, 3);
    if (sh[1] != nv) return std::fprintf(stderr, "%s has other points than %s\n", argv[4], argv[1]), 1;
    auto top = take<Vec3>(s, sh[2]), sat = take<Vec3>(s, nv * sh[2]), sat_n = take<Vec3>(s, nv * sh[2]);
    const Folded sit = fold(sat, sat_n, sh[2]);
    std::ofstream w(std::filesystem::path(argv[3]) / (name + ".sitting"), std::ios::binary);
    uint32_t begin[3] = {0x31544953, used, sh[2]};
    w.write(reinterpret_cast<char *>(begin), sizeof begin), w.write(reinterpret_cast<const char *>(&sit.lo), 24);
    put(w, top), put(w, sit.motion);
  }

  Picture sheet(1536, 1024);
  sheet.paste(photo[photo.contains("body_color") ? "body_color" : "worn"].resized(1024, 1024), 0, 0, true);
  if (photo.contains("head_color")) sheet.paste(photo["head_color"].resized(512, 512), 1024, 0, true);
  if (photo.contains("opacity_color")) sheet.paste(photo["opacity_color"].resized(512, 512), 1024, 512, false);
  else if (photo.contains("body_color") && photo.contains("worn")) sheet.paste(photo["worn"].resized(512, 512), 1024, 512, true);
  size_t bytes = write_tex(sheet, (out_dir / (name + ".tex.part")).string(), TexKind::Cutout);
  const size_t person_bytes = static_cast<size_t>(o.tellp());
  o.close();
  if (!o) return std::fprintf(stderr, "cannot finish the person\n"), 1;
  for (const char *kind : {".person", ".sitting", ".tex"}) {  // everything is finished before anything replaces the old files
    if (std::string(kind) == ".sitting" && argc <= 4) continue;
    std::error_code failed;
    std::filesystem::rename(out_dir / (name + kind + ".part"), out_dir / (name + kind), failed);
    if (failed) return std::fprintf(stderr, "cannot put %s%s in place\n", name.c_str(), kind), 1;
  }
  std::printf("%-20s points %5u  triangles", name.c_str(), used);
  for (auto &l : lods) std::printf(" %u+%u", l.solid / 3, l.hair / 3);
  std::printf("  %.1f MB + %.1f MB\n", static_cast<double>(person_bytes) / 1e6, static_cast<double>(bytes) / 1e6);
}
