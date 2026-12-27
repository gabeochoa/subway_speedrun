#pragma once
// A film of the game with its sound. Every frame takes as long as it takes, and the sound is worked out to match.
#include "sound.h"
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <format>
#include <string>
#include <vector>

class Reel {
  std::string path;
  FILE *picture = nullptr;
  std::vector<float> heard;

public:
  Reel() = default;
  Reel(const std::string &to, int w, int h, int fps) : path(to) {
    if (const auto folder = std::filesystem::path(path).parent_path(); !folder.empty()) std::filesystem::create_directories(folder);
    picture = popen(std::format("ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {}x{} -r {} -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 17 -color_range tv '{}.silent.mp4'", w, h, fps, path).c_str(), "w");
  }
  Reel(Reel &&o) noexcept : path(std::move(o.path)), picture(std::exchange(o.picture, nullptr)), heard(std::move(o.heard)) {}
  Reel &operator=(Reel &&o) noexcept {
    finish();
    path = std::move(o.path), picture = std::exchange(o.picture, nullptr), heard = std::move(o.heard);
    return *this;
  }
  ~Reel() { finish(); }
  explicit operator bool() const { return picture; }

  void add(const std::vector<uint8_t> &px, const std::vector<float> &sound) {
    std::fwrite(px.data(), 1, px.size(), picture);
    heard.insert(heard.end(), sound.begin(), sound.end());
  }

  void finish() {
    if (!picture) return;
    pclose(std::exchange(picture, nullptr));
    if (FILE *f = popen(std::format("ffmpeg -v error -y -i '{0}.silent.mp4' -f f32le -ar {1} -ac 2 -i - -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart '{0}'", path, Sounds::RATE).c_str(), "w")) {
      std::fwrite(heard.data(), sizeof(float), heard.size(), f);
      pclose(f);
    }
    std::filesystem::remove(path + ".silent.mp4");
    std::printf("filmed %.1f seconds, %s\n", static_cast<double>(heard.size()) / 2 / Sounds::RATE, path.c_str());
    std::fflush(stdout);
  }
};
