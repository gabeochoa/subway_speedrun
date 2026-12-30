#pragma once
// A film of the game with its sound. Every frame takes as long as it takes, and the sound is worked out to match.
#include "sound.h"
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <format>
#include <string>
#include <vector>
#ifndef _WIN32
#include <csignal>
#include <sys/wait.h>
#endif

class Reel {
  std::string path;
  FILE *picture = nullptr;
  std::vector<float> heard;
  bool failed = false;

  // The output path goes through a shell, so an apostrophe in a filename is ordinary text and not the end of the command.
  static std::string quoted(const std::string &what) {
#ifdef _WIN32
    std::string out = "\"";
    for (char c : what) out += c == '"' ? "\\\"" : std::string(1, c);
    return out + "\"";
#else
    std::string out = "'";
    for (char c : what) out += c == '\'' ? "'\\''" : std::string(1, c);
    return out + "'";
#endif
  }
  static bool worked(int status) {
#ifdef _WIN32
    return status == 0;
#else
    return status >= 0 && WIFEXITED(status) && WEXITSTATUS(status) == 0;
#endif
  }

public:
  Reel() = default;
  Reel(const std::string &to, int w, int h, int fps) : path(to) {
#ifndef _WIN32
    std::signal(SIGPIPE, SIG_IGN);  // a missing encoder is an error to report, not a reason to die on the first frame
#endif
    std::error_code no;
    if (const auto folder = std::filesystem::path(path).parent_path(); !folder.empty()) std::filesystem::create_directories(folder, no);
    picture = popen(std::format("ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {}x{} -r {} -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 17 -color_range tv {}", w, h, fps, quoted(path + ".silent.mp4")).c_str(), "w");
    failed = !picture;
  }
  Reel(Reel &&o) noexcept : path(std::move(o.path)), picture(std::exchange(o.picture, nullptr)), heard(std::move(o.heard)), failed(o.failed) {}
  Reel &operator=(Reel &&o) noexcept {
    finish();
    path = std::move(o.path), picture = std::exchange(o.picture, nullptr), heard = std::move(o.heard), failed = o.failed;
    return *this;
  }
  ~Reel() { finish(); }
  explicit operator bool() const { return picture; }

  void add(const std::vector<uint8_t> &px, const std::vector<float> &sound) {
    if (!picture) return;
    failed |= std::fwrite(px.data(), 1, px.size(), picture) != px.size();
    heard.insert(heard.end(), sound.begin(), sound.end());
  }

  void finish() {
    if (!picture) return;
    const bool filmed = worked(pclose(std::exchange(picture, nullptr))) && !failed;
    std::error_code no;
    if (!filmed || !std::filesystem::exists(path + ".silent.mp4", no)) {
      std::fprintf(stderr, "could not film %s: is ffmpeg installed and on the path?\n", path.c_str());
      return;
    }
    bool muxed = false;
    if (FILE *f = popen(std::format("ffmpeg -v error -y -i {} -f f32le -ar {} -ac 2 -i - -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart {}", quoted(path + ".silent.mp4"), Sounds::RATE, quoted(path)).c_str(), "w")) {
      const bool wrote = std::fwrite(heard.data(), sizeof(float), heard.size(), f) == heard.size();
      muxed = worked(pclose(f)) && wrote && std::filesystem::exists(path, no);
    }
    if (!muxed) {
      std::fprintf(stderr, "the picture is in %s.silent.mp4, but its sound could not be added\n", path.c_str());
      return;  // the silent film stays: it is the capture somebody waited for
    }
    std::filesystem::remove(path + ".silent.mp4", no);
    std::printf("filmed %.1f seconds, %s\n", static_cast<double>(heard.size()) / 2 / Sounds::RATE, path.c_str());
    std::fflush(stdout);
  }
};
