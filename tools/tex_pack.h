#pragma once
// Pictures to GPU-compressed textures with mipmaps. File: magic, kind, width, height, levels, then the blocks.
#define STB_IMAGE_IMPLEMENTATION
#define STBI_NO_GIF
#include "stb_image.h"
#define STB_DXT_IMPLEMENTATION
#include "stb_dxt.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

enum class TexKind : uint32_t { Color = 0, Cutout = 1, ColorAlpha = 2, Normal = 3 };

struct Picture {
  int w = 0, h = 0;
  std::vector<uint8_t> px;
  Picture() = default;
  Picture(int width, int height) : w(width), h(height), px(static_cast<size_t>(width) * static_cast<size_t>(height) * 4) {}
  uint8_t *at(int x, int y) { return &px[(static_cast<size_t>(y) * static_cast<size_t>(w) + static_cast<size_t>(x)) * 4]; }
  const uint8_t *at(int x, int y) const { return &px[(static_cast<size_t>(y) * static_cast<size_t>(w) + static_cast<size_t>(x)) * 4]; }

  void paste(const Picture &p, int x0, int y0, bool solid) {
    for (int y = 0; y < p.h; y++)
      for (int x = 0; x < p.w; x++) {
        std::memcpy(at(x0 + x, y0 + y), p.at(x, y), 4);
        if (solid) at(x0 + x, y0 + y)[3] = 255;
      }
  }

  // Box filter in linear light, with see-through pixels left out of the colour.
  Picture resized(int nw, int nh, bool data = false) const {
    static const std::vector<float> LIN = [] { std::vector<float> t(256); for (int i = 0; i < 256; i++) t[static_cast<size_t>(i)] = std::pow(static_cast<float>(i) / 255.f, 2.2f); return t; }();
    Picture o(nw, nh);
    for (int y = 0; y < nh; y++)
      for (int x = 0; x < nw; x++) {
        int x0 = x * w / nw, x1 = std::max(x0 + 1, (x + 1) * w / nw), y0 = y * h / nh, y1 = std::max(y0 + 1, (y + 1) * h / nh);
        float c[3] = {}, a = 0, weight = 0;
        for (int v = y0; v < y1; v++)
          for (int u = x0; u < x1; u++) {
            const uint8_t *s = at(std::min(u, w - 1), std::min(v, h - 1));
            float k = data ? 1.f : static_cast<float>(s[3]) / 255.f + 1e-3f;
            for (int i = 0; i < 3; i++) c[i] += k * (data ? static_cast<float>(s[i]) / 255.f : LIN[s[i]]);
            a += static_cast<float>(s[3]), weight += k;
          }
        uint8_t *d = o.at(x, y);
        for (int i = 0; i < 3; i++) d[i] = static_cast<uint8_t>(std::lround(255 * (data ? c[i] / weight : std::pow(c[i] / weight, 1 / 2.2f))));
        d[3] = static_cast<uint8_t>(a / static_cast<float>((x1 - x0) * (y1 - y0)));
      }
    return o;
  }
};

inline Picture load_picture(const std::string &path) {
  int w, h, n;
  uint8_t *d = stbi_load(path.c_str(), &w, &h, &n, 4);
  if (!d) return std::fprintf(stderr, "cannot read %s\n", path.c_str()), Picture();
  Picture p(w, h);
  std::memcpy(p.px.data(), d, p.px.size());
  stbi_image_free(d);
  return p;
}

// Four by four pixels where some are fully see-through: three colours plus "nothing".
inline void cutout_block(uint8_t *out, const uint8_t *px) {
  int lo[3] = {255, 255, 255}, hi[3] = {}, seen = 0;
  for (int i = 0; i < 16; i++)
    if (px[i * 4 + 3] >= 96) {
      seen++;
      for (int c = 0; c < 3; c++) lo[c] = std::min(lo[c], static_cast<int>(px[i * 4 + c])), hi[c] = std::max(hi[c], static_cast<int>(px[i * 4 + c]));
    }
  auto pack = [](const int *c) { return static_cast<uint16_t>((c[0] >> 3) << 11 | (c[1] >> 2) << 5 | c[2] >> 3); };
  uint16_t a = seen ? pack(lo) : 0, b = seen ? pack(hi) : 0;
  if (a > b) std::swap(a, b);
  auto open = [](uint16_t v, int *c) { c[0] = (v >> 11) * 255 / 31, c[1] = (v >> 5 & 63) * 255 / 63, c[2] = (v & 31) * 255 / 31; };
  int p[3][3];
  open(a, p[0]), open(b, p[1]);
  for (int c = 0; c < 3; c++) p[2][c] = (p[0][c] + p[1][c]) / 2;
  uint32_t bits = 0;
  for (int i = 0; i < 16; i++) {
    uint32_t best = 3;
    if (px[i * 4 + 3] >= 96) {
      int e = 1 << 30;
      for (uint32_t k = 0; k < 3; k++) {
        int d = 0;
        for (int c = 0; c < 3; c++) d += (p[k][c] - px[i * 4 + c]) * (p[k][c] - px[i * 4 + c]);
        if (d < e) e = d, best = k;
      }
    }
    bits |= best << (i * 2);
  }
  std::memcpy(out, &a, 2), std::memcpy(out + 2, &b, 2), std::memcpy(out + 4, &bits, 4);
}

inline size_t write_tex(const Picture &src, const std::string &path, TexKind kind) {
  int levels = 1;
  while (std::max(src.w, src.h) >> levels > 3) levels++;
  const std::string part = path + ".part";
  std::ofstream f(part, std::ios::binary);
  if (!f) std::fprintf(stderr, "cannot write %s\n", part.c_str()), std::exit(1);
  uint32_t head[5] = {0x31584554, static_cast<uint32_t>(kind), static_cast<uint32_t>(src.w), static_cast<uint32_t>(src.h), static_cast<uint32_t>(levels)};
  f.write(reinterpret_cast<char *>(head), sizeof head);
  Picture mip = src;
  size_t bytes_per_block = kind == TexKind::Color || kind == TexKind::Cutout ? 8 : 16;
  for (int l = 0; l < levels; l++) {
    int w = std::max(1, src.w >> l), h = std::max(1, src.h >> l);
    if (l) mip = mip.resized(w, h, kind == TexKind::Normal);
    std::vector<uint8_t> out(static_cast<size_t>((w + 3) / 4) * static_cast<size_t>((h + 3) / 4) * bytes_per_block);
    uint8_t *o = out.data();
    for (int y = 0; y < h; y += 4)
      for (int x = 0; x < w; x += 4, o += bytes_per_block) {
        uint8_t b[64];
        bool holes = false;
        for (int i = 0; i < 16; i++) {
          const uint8_t *s = mip.at(std::min(x + i % 4, w - 1), std::min(y + i / 4, h - 1));
          std::memcpy(b + i * 4, s, 4);
          holes |= s[3] < 96;
        }
        if (kind == TexKind::Normal) {
          uint8_t rg[32];
          for (int i = 0; i < 16; i++) rg[i * 2] = b[i * 4], rg[i * 2 + 1] = b[i * 4 + 1];
          stb_compress_bc5_block(o, rg);
        } else if (kind == TexKind::Cutout && holes) cutout_block(o, b);
        else {
          if (kind != TexKind::ColorAlpha) for (int i = 0; i < 16; i++) b[i * 4 + 3] = 255;
          stb_compress_dxt_block(o, b, kind == TexKind::ColorAlpha, STB_DXT_HIGHQUAL);
        }
      }
    f.write(reinterpret_cast<char *>(out.data()), static_cast<std::streamsize>(out.size()));
  }
  const size_t bytes = static_cast<size_t>(f.tellp());
  f.close();
  if (!f) std::fprintf(stderr, "cannot finish %s\n", part.c_str()), std::exit(1);
  std::error_code failed;
  std::filesystem::rename(part, path, failed);
  if (failed) std::fprintf(stderr, "cannot put %s in place\n", path.c_str()), std::exit(1);
  return bytes;
}
