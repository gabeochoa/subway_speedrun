#pragma once
// Where the game writes, on every system.
#include <cstdlib>
#include <filesystem>
namespace paths {
inline std::filesystem::path home() {
  const char *there = std::getenv(
#ifdef _WIN32
      "APPDATA"
#else
      "HOME"
#endif
  );
  return there ? there : ".";
}
inline std::filesystem::path support() {
#ifdef _WIN32
  return home() / "Subway Speedrun";
#elif defined(__APPLE__)
  return home() / "Library/Application Support/Subway Speedrun";
#else
  return home() / ".local/share/subway_speedrun";
#endif
}
inline std::filesystem::path cache() {
#ifdef _WIN32
  return support() / "cache";
#elif defined(__APPLE__)
  return home() / "Library/Caches/Subway Speedrun";
#else
  return home() / ".cache/subway_speedrun";
#endif
}
inline std::filesystem::path pictures() {
#ifdef _WIN32
  const char *user = std::getenv("USERPROFILE");
  return std::filesystem::path(user ? user : ".") / "Pictures/Subway Speedrun";
#else
  return home() / "Pictures/Subway Speedrun";
#endif
}
}  // namespace paths
